"""Phase 3: Canvas sync changes only assignment data and never duplicates."""

from tools.canvas.reconcile import sync


def assignment(id, name, due="2026-02-01T23:59:00Z", **kw):
    return {"id": id, "name": name, "due_at": due, "description": "<p>Read <b>chapter 2</b></p>",
            "html_url": f"https://canvas/a/{id}", "workflow_state": "published", **kw}


def test_sync_creates_links_and_updates(table, seed):
    seed("assignments", {"title": "Essay 1", "course": "English", "status": "In progress",
                         "priority": "High", "planned": "2026-01-20"})
    courses = [("English", [assignment(10, "Essay 1"), assignment(11, "Essay 2")])]
    summary = sync(table("assignments"), courses)
    assert summary["created"] == 1 and summary["updated"] == 1
    records = {r.get("title"): r for r in table("assignments").all()}
    assert len(records) == 2
    essay1 = records["Essay 1"]
    assert essay1.get("canvas_id") == "10"
    assert essay1.get("instructions") == "Read chapter 2"
    assert (essay1.get("status"), essay1.get("priority"), essay1.get("planned")) == \
        ("In progress", "High", "2026-01-20")


def test_second_sync_is_unchanged(table, notion):
    courses = [("English", [assignment(10, "Essay 1")])]
    sync(table("assignments"), courses)
    writes = len(notion.writes)
    summary = sync(table("assignments"), courses)
    assert summary == {"created": 0, "updated": 0, "cancelled": 0, "unchanged": 1}
    assert len(notion.writes) == writes


def test_changed_due_date_is_updated(table):
    sync(table("assignments"), [("Bio", [assignment(5, "Lab")])])
    summary = sync(table("assignments"), [("Bio", [assignment(5, "Lab", due="2026-03-01T23:59:00Z")])])
    assert summary["updated"] == 1
    assert table("assignments").all()[0].get("due") == "2026-03-01T23:59:00Z"


def test_removed_assignment_is_cancelled_not_deleted(table):
    sync(table("assignments"), [("Bio", [assignment(5, "Lab"), assignment(6, "Quiz")])])
    summary = sync(table("assignments"), [("Bio", [assignment(5, "Lab")])])
    assert summary["cancelled"] == 1
    statuses = {r.get("title"): r.get("canvas_status") for r in table("assignments").all()}
    assert statuses == {"Lab": "Active", "Quiz": "Cancelled"}


def test_already_cancelled_assignment_is_not_added(table):
    sync(table("assignments"), [("Bio", [assignment(7, "Old quiz", workflow_state="deleted")])])
    assert table("assignments").all() == []


def test_two_unlinked_matches_do_not_guess(table, seed):
    seed("assignments", {"title": "Reading", "course": "History"})
    seed("assignments", {"title": "Reading", "course": "History"})
    summary = sync(table("assignments"), [("History", [assignment(9, "Reading")])])
    assert len(table("assignments").all()) == 2
    assert all(not r.get("canvas_id") for r in table("assignments").all())
    assert summary["needs_review"][0]["canvas_id"] == "9"
