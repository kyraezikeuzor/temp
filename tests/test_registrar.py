"""Phase 3: Canvas sync changes only assignment data and never duplicates."""

from tools.canvas.reconcile import sync

ENG, BIO, HIS = ["page-english"], ["page-bio"], ["page-history"]


def assignment(id, name, due="2026-02-01T23:59:00Z", **kw):
    return {"id": id, "name": name, "due_at": due, "description": "<p>Read <b>chapter 2</b></p>",
            "html_url": f"https://canvas/a/{id}", "workflow_state": "published", **kw}


def test_sync_creates_links_and_updates(table, seed):
    seed("assignments", {"title": "Essay 1", "course": ENG, "status": "Active", "kind": "Assignment"})
    courses = [(ENG, [assignment(10, "Essay 1"), assignment(11, "Essay 2")])]
    summary = sync(table("assignments"), courses)
    assert summary["created"] == 1 and summary["updated"] == 1
    records = {r.get("title"): r for r in table("assignments").all()}
    assert len(records) == 2
    essay1 = records["Essay 1"]
    assert essay1.get("canvas_id") == "10"
    assert essay1.get("instructions") == "Read chapter 2"
    assert (essay1.get("status"), essay1.get("kind")) == ("Active", "Assignment")


def test_second_sync_is_unchanged(table, notion):
    courses = [(ENG, [assignment(10, "Essay 1")])]
    sync(table("assignments"), courses)
    writes = len(notion.writes)
    summary = sync(table("assignments"), courses)
    assert summary == {"created": 0, "updated": 0, "cancelled": 0, "unchanged": 1}
    assert len(notion.writes) == writes


def test_changed_due_date_is_updated(table):
    sync(table("assignments"), [(BIO, [assignment(5, "Lab")])])
    summary = sync(table("assignments"), [(BIO, [assignment(5, "Lab", due="2026-03-01T23:59:00Z")])])
    assert summary["updated"] == 1
    assert table("assignments").all()[0].get("due") == "2026-03-01T23:59:00Z"


def test_removed_assignment_is_cancelled_not_deleted(table):
    sync(table("assignments"), [(BIO, [assignment(5, "Lab"), assignment(6, "Quiz")])])
    summary = sync(table("assignments"), [(BIO, [assignment(5, "Lab")])])
    assert summary["cancelled"] == 1
    statuses = {r.get("title"): r.get("canvas_status") for r in table("assignments").all()}
    assert statuses == {"Lab": "Active", "Quiz": "Cancelled"}


def test_already_cancelled_assignment_is_not_added(table):
    sync(table("assignments"), [(BIO, [assignment(7, "Old quiz", workflow_state="deleted")])])
    assert table("assignments").all() == []


def test_two_unlinked_matches_do_not_guess(table, seed):
    seed("assignments", {"title": "Reading", "course": HIS})
    seed("assignments", {"title": "Reading", "course": HIS})
    summary = sync(table("assignments"), [(HIS, [assignment(9, "Reading")])])
    assert len(table("assignments").all()) == 2
    assert all(not r.get("canvas_id") for r in table("assignments").all())
    assert summary["needs_review"][0]["canvas_id"] == "9"


class FakeCanvas:
    def courses(self):
        return [{"id": 1, "name": "English"}, {"id": 2, "name": "Unmapped Seminar"}]

    def assignments(self, course_id):
        return [assignment(100 + int(course_id), f"Task {course_id}")]


def test_registrar_maps_courses_to_pages_and_reports_unmapped(config, notion, table):
    from tools.notion.records import WritePlan
    from tools.scheduling.jobs import registrar_sync
    config.data["canvas"]["course_pages"] = {"1": "page-english"}
    summary = registrar_sync(config, WritePlan(dry_run=False), notion, canvas=FakeCanvas())
    assert summary["created"] == 1
    assert summary["unmapped_courses"] == [{"canvas_course_id": "2", "name": "Unmapped Seminar"}]
    assert table("assignments").all()[0].get("course") == ["page-english"]
