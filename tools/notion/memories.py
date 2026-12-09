"""Memories database: save, find, and update short durable memories.

A memory helps a future agent understand Kyra, advise her, or represent her
experience accurately. Routine agent actions are not memories.
"""

from __future__ import annotations

import re
from datetime import date

from ..errors import ValidationError
from .records import Record, Table
from .schema import normalize

TYPES = ("Milestone", "Lesson", "Decision", "Work", "Event")
DEFAULT_ICONS = {"Milestone": "🌟", "Lesson": "🌱", "Decision": "🧭", "Work": "🧩", "Event": "🎈"}
MAX_SUMMARY = 600
SIMILARITY = 0.5


def _tokens(text: str | None) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(w) > 2}


def similarity(a: str | None, b: str | None) -> float:
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def find_similar(table: Table, name: str, group: str | None, summary: str | None) -> Record | None:
    for record in table.all():
        if normalize(record.get("name")) == normalize(name):
            return record
    for record in table.all():
        same_group = group and normalize(record.get("group")) == normalize(group)
        text_a = f"{record.get('name')} {record.get('summary')}"
        text_b = f"{name} {summary}"
        if same_group and similarity(text_a, text_b) >= SIMILARITY:
            return record
    return None


def find_relevant(table: Table, query: str, limit: int = 5) -> list[Record]:
    scored = []
    for record in table.all():
        text = " ".join(str(record.get(k) or "") for k in ("name", "group", "summary", "why"))
        score = similarity(query, text) + (0.5 if normalize(query) in normalize(text) else 0)
        if score > 0:
            scored.append((score, record))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [r for _, r in scored[:limit]]


def save_memory(table: Table, *, name: str, type: str, summary: str, why: str,
                group: str = "", when: str | None = None, icon: str | None = None) -> tuple[str, Record]:
    """Create a memory, or update the similar one that already exists.

    Returns ("created" | "updated" | "unchanged", record).
    """
    if type not in TYPES:
        raise ValidationError(f"memory type must be one of {', '.join(TYPES)}", type=type)
    if not name.strip() or not summary.strip():
        raise ValidationError("a memory needs a name and a summary")
    if len(summary) > MAX_SUMMARY:
        raise ValidationError("keep the summary short", length=len(summary), limit=MAX_SUMMARY)
    values = {
        "name": name.strip(),
        "date": when or date.today().isoformat(),
        "type": type,
        "group": group.strip(),
        "summary": summary.strip(),
        "why": why.strip(),
    }
    existing = find_similar(table, values["name"], values["group"], values["summary"])
    if existing:
        changes = table.set_fields(
            existing,
            {k: v for k, v in values.items() if k in ("summary", "why", "type") and v},
            owned=("summary", "why", "type"),
        )
        table.fill_blanks(existing, values)
        table.set_icon(existing, icon or DEFAULT_ICONS[type])
        return ("updated" if changes else "unchanged"), existing
    record, _ = table.create_if_missing(values, icon=icon or DEFAULT_ICONS[type])
    return "created", record
