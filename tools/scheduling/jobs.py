"""Deterministic workflow steps. Each job takes (config, plan, backend, inputs)
and returns a small JSON-safe report that the agent step receives next."""

from __future__ import annotations

from datetime import date

from ..config import Config
from ..errors import MissingSecret, PersonalAIError
from ..notion.connect import open_table
from ..notion.records import WritePlan
from ..notion.schema import is_blank


def _safe_lookup(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs), None
    except PersonalAIError as exc:
        return None, exc.to_dict()
    except Exception as exc:  # network problems must not stop the whole pass
        return None, {"code": "lookup_failed", "message": type(exc).__name__}


def organizer_pass(config: Config, plan: WritePlan, backend=None, inputs=None,
                 book_lookup=None, media_lookup=None, link_check=None) -> dict:
    """Fill blank covers and details when a lookup is unambiguous, repair moved
    links, and report everything else for the Organizer agent to handle."""
    from ..browser.links import check_link
    from ..media.books import lookup_book
    from ..media.tmdb import lookup_media

    book_lookup = book_lookup or lookup_book
    link_check = link_check or check_link
    report: dict = {"filled": [], "needs_agent": [], "errors": []}

    # Only the cover and author come from the lookup. Genre names from Apple do not
    # match Kyra's Type options, so the agent picks Type from the existing options.
    books = open_table(config, "books", plan, backend)
    book_fields = [k for k in ("cover", "author") if k in books.schema.fields]
    for r in books.all():
        if not any(is_blank(r.get(k)) for k in book_fields):
            continue
        found, err = _safe_lookup(book_lookup, r.get("title"), r.get("author") or None)
        if err:
            report["errors"].append({"database": "books", "page_id": r.id, **err})
            continue
        if not found:
            report["needs_agent"].append({"database": "books", "page_id": r.id, "title": r.get("title"),
                                          "why": "no unambiguous match"})
            continue
        changed = books.fill_blanks(r, {k: found.get(k) for k in book_fields})
        if changed:
            report["filled"].append({"database": "books", "page_id": r.id, "fields": sorted(changed)})
    if "genre" in books.schema.fields:
        for r in books.all():
            if is_blank(r.get("genre")):
                report["needs_agent"].append({"database": "books", "page_id": r.id, "title": r.get("title"),
                                              "why": "blank Type; choose an existing option"})

    media = open_table(config, "media", plan, backend)
    if media_lookup is None:
        try:
            key = config.secret_at("media.tmdb_key_env")
            media_lookup = lambda title, kind, year: lookup_media(title, kind or "movie", year, api_key=key)
        except MissingSecret as exc:
            report["errors"].append({"database": "media", **exc.to_dict()})
    if media_lookup:
        for r in media.all():
            if not is_blank(r.get("cover")):
                continue
            found, err = _safe_lookup(media_lookup, r.get("title"), r.get("kind"), r.get("year"))
            if err or not found:
                report["needs_agent" if not err else "errors"].append(
                    {"database": "media", "page_id": r.id, "title": r.get("title"),
                     **(err or {"why": "no unambiguous match"})})
                continue
            values = {k: found[k] for k in ("cover", "year") if k in media.schema.fields and found.get(k)}
            if not values:
                continue
            changed = media.fill_blanks(r, values)
            if changed:
                report["filled"].append({"database": "media", "page_id": r.id, "fields": sorted(changed)})

    resources = open_table(config, "resources", plan, backend)
    for r in resources.all():
        link = r.get("link")
        if is_blank(link):
            report["needs_agent"].append({"database": "resources", "page_id": r.id, "title": r.get("title"),
                                          "why": "missing link"})
            continue
        result = link_check(link)
        if result["state"] == "moved":
            resources.fill_blanks(r, {"link": result["new_url"]}, broken=["link"])
            report["filled"].append({"database": "resources", "page_id": r.id, "fields": ["link"]})
        elif result["state"] == "broken":
            report["needs_agent"].append({"database": "resources", "page_id": r.id, "title": r.get("title"),
                                          "why": f"link returns {result['status']}"})
        if is_blank(r.get("summary")) or is_blank(r.get("kind")):
            report["needs_agent"].append({"database": "resources", "page_id": r.id, "title": r.get("title"),
                                          "why": "blank details"})

    applications = open_table(config, "applications", plan, backend)
    today = date.today().isoformat()
    for r in applications.all():
        blanks = [k for k in ("group", "kind", "location", "deadline", "eligibility", "instructions")
                  if k in applications.schema.fields and is_blank(r.get(k))]
        if blanks:
            report["needs_agent"].append({"database": "applications", "page_id": r.id,
                                          "title": r.get("role"), "why": "blank fields", "fields": blanks})
        deadline = r.get("deadline")
        if deadline and deadline[:10] < today and r.get("decision") in ("Apply", "Review") \
                and is_blank(r.get("stage")):
            report["needs_agent"].append({"database": "applications", "page_id": r.id, "title": r.get("role"),
                                          "why": "deadline has passed; check the official page"})
    return report


def registrar_sync(config: Config, plan: WritePlan, backend=None, inputs=None, canvas=None) -> dict:
    from ..canvas.client import CanvasAPI
    from ..canvas.reconcile import sync

    canvas = canvas or CanvasAPI(config.secret_at("canvas.base_url_env"), config.secret_at("canvas.token_env"))
    pages = {str(k): v for k, v in (config.get("canvas.course_pages") or {}).items()}
    wanted = {str(c) for c in (config.get("canvas.course_ids") or [])}
    courses, unmapped = [], []
    for course in canvas.courses():
        cid = str(course["id"])
        if wanted and cid not in wanted:
            continue
        if cid not in pages:  # Course is a relation, so it needs a Courses page ID
            unmapped.append({"canvas_course_id": cid, "name": course.get("name")})
            continue
        courses.append(([pages[cid]], canvas.assignments(cid)))
    table = open_table(config, "assignments", plan, backend)
    summary = sync(table, courses)
    if unmapped:
        summary["unmapped_courses"] = unmapped
    return summary


def apply_queue(config: Config, plan: WritePlan, backend=None, inputs=None) -> dict:
    """List opportunities in the Inbox with no Stage yet. Rows Recruiter marked Skip are left out."""
    table = open_table(config, "applications", plan, backend)
    queue = [{"page_id": r.id, "role": r.get("role"), "group": r.get("group"),
              "link": r.get("link"), "deadline": r.get("deadline")}
             for r in table.all() if r.get("status") == "Inbox" and is_blank(r.get("stage")) and r.get("decision") != "Skip"]
    return {"queue": queue, "live_submission_enabled": bool(config.get("applicant.live_submission_enabled"))}


JOBS = {
    "organizer_pass": organizer_pass,
    "registrar_sync": registrar_sync,
    "apply_queue": apply_queue,
}
