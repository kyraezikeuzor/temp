"""Match Canvas assignments to Notion records and plan the smallest set of changes.

Registrar owns only these Notion fields: title (on create), course (on create),
due, instructions, canvas_id, canvas_link, canvas_status. Everything else,
including Kyra's planning fields, is left alone.
"""

from __future__ import annotations

import html
import re

from ..notion.records import Record, Table
from ..notion.schema import is_blank, normalize

OWNED_ON_UPDATE = ("due", "instructions", "canvas_id", "canvas_link", "canvas_status")
INSTRUCTIONS_LIMIT = 1800


def plain_text(description: str | None) -> str:
    text = re.sub(r"<(br|/p|/li)\s*/?>", "\n", description or "", flags=re.I)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    text = re.sub(r"\n\s*\n+", "\n", text).strip()
    return text[:INSTRUCTIONS_LIMIT]


def canvas_values(assignment: dict, course) -> dict:
    """course is the Notion value for the Course column: a name, or a list of page IDs."""
    cancelled = assignment.get("workflow_state") in ("deleted", "unpublished") or \
        bool(re.search(r"\b(cancel+ed|removed)\b", assignment.get("name", ""), re.I))
    return {
        "title": assignment["name"].strip(),
        "course": course,
        "due": (assignment.get("due_at") or None),
        "instructions": plain_text(assignment.get("description")),
        "canvas_id": str(assignment["id"]),
        "canvas_link": assignment.get("html_url"),
        "canvas_status": "Cancelled" if cancelled else "Active",
    }


def match(table: Table, values: dict) -> Record | None:
    by_id = [r for r in table.all() if r.get("canvas_id") == values["canvas_id"]]
    if by_id:
        return by_id[0]
    # Syllabus imports have no Canvas ID. Match on course and normalized name,
    # but only when exactly one unlinked record fits.
    candidates = [r for r in table.all() if is_blank(r.get("canvas_id"))
                  and normalize(r.get("course")) == normalize(values["course"])
                  and normalize(r.get("title")) == normalize(values["title"])]
    return candidates[0] if len(candidates) == 1 else None


def sync(table: Table, courses: list[tuple[str, list[dict]]]) -> dict:
    """courses is [(course, [canvas assignment, ...]), ...]. course is the Course column value."""
    summary = {"created": 0, "updated": 0, "cancelled": 0, "unchanged": 0}
    review: list[dict] = []
    seen_ids: set[str] = set()
    for course_name, assignments in courses:
        for assignment in assignments:
            values = canvas_values(assignment, course_name)
            seen_ids.add(values["canvas_id"])
            record = match(table, values)
            if record is None:
                if values["canvas_status"] == "Cancelled":
                    continue  # never add something that is already cancelled
                _, created = table.create_if_missing({k: v for k, v in values.items() if not is_blank(v)})
                if created:
                    summary["created"] += 1
                else:  # several unlinked records fit, so do not guess which one it is
                    review.append({"course": course_name, "title": values["title"],
                                   "canvas_id": values["canvas_id"], "why": "more than one Notion record matches"})
                continue
            update = {k: values[k] for k in OWNED_ON_UPDATE if not is_blank(values[k])}
            changes = table.set_fields(record, update, owned=OWNED_ON_UPDATE)
            if changes.get("canvas_status") == "Cancelled":
                summary["cancelled"] += 1
            elif changes:
                summary["updated"] += 1
            else:
                summary["unchanged"] += 1
    # A linked record whose assignment vanished from a synced course was removed in Canvas.
    synced_courses = {normalize(name) for name, _ in courses}
    for record in table.all():
        cid = record.get("canvas_id")
        if cid and cid not in seen_ids and normalize(record.get("course")) in synced_courses \
                and record.get("canvas_status") != "Cancelled":
            table.set_fields(record, {"canvas_status": "Cancelled"}, owned=OWNED_ON_UPDATE)
            summary["cancelled"] += 1
    if review:
        summary["needs_review"] = review
    return summary
