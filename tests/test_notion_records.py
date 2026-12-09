"""Phase 2: idempotent writes, dedupe, dry run, and protected fields."""

import pytest

from tools.errors import ValidationError


def test_create_if_missing_is_idempotent(table, notion):
    apps = table("applications")
    values = {"role": "Research Intern", "organization": "Example Lab", "link": "https://example.org/jobs/1",
              "status": "Review", "kind": "Lab"}
    _, created = apps.create_if_missing(values)
    _, created_again = table("applications").create_if_missing(values)
    assert created and not created_again
    assert [w[0] for w in notion.writes] == ["create"]


def test_duplicate_by_link_ignores_scheme_and_slash(table, seed):
    seed("applications", {"role": "Intern", "organization": "A", "link": "https://www.example.org/jobs/1/"})
    apps = table("applications")
    dup = apps.find_duplicate({"role": "Different name", "link": "http://example.org/jobs/1"})
    assert dup is not None


def test_duplicate_by_organization_and_role(table, seed):
    seed("applications", {"role": "Data Intern", "organization": "Acme"})
    assert table("applications").find_duplicate({"role": "data intern", "organization": "ACME"})
    assert table("applications").find_duplicate({"role": "data intern", "organization": "Other"}) is None


def test_blank_dedupe_values_never_match(table, seed):
    seed("assignments", {"title": "Essay 1", "course": "English"})
    assert table("assignments").find_duplicate({"title": "Essay 2", "course": "English", "canvas_id": ""}) is None


def test_dry_run_never_calls_backend(table, notion, seed):
    pid = seed("books", {"title": "Dune"})
    books = table("books", dry_run=True)
    record = next(r for r in books.all() if r.id == pid)
    books.fill_blanks(record, {"author": "Frank Herbert"})
    books.create_if_missing({"title": "Emma"})
    assert notion.writes == []
    assert [a["action"] for a in books.plan.actions] == ["update", "create"]


def test_fill_blanks_keeps_existing_values(table, seed, notion):
    pid = seed("books", {"title": "Dune", "author": "F. Herbert"})
    books = table("books")
    record = books.all()[0]
    changed = books.fill_blanks(record, {"author": "Frank Herbert", "genre": "Science Fiction"})
    assert changed == {"genre": "Science Fiction"}
    assert books.all(refresh=True)[0].get("author") == "F. Herbert"


def test_fill_blanks_replaces_only_named_broken_field(table, seed):
    seed("resources", {"title": "Guide", "link": "https://old.example.org/guide"})
    resources = table("resources")
    record = resources.all()[0]
    resources.fill_blanks(record, {"link": "https://new.example.org/guide"}, broken=["link"])
    assert resources.all(refresh=True)[0].get("link") == "https://new.example.org/guide"


def test_user_authored_fields_are_refused(table, seed):
    seed("books", {"title": "Dune"})
    books = table("books")
    with pytest.raises(ValidationError):
        books.fill_blanks(books.all()[0], {"notes": "agent text"})


def test_set_fields_rejects_unowned_fields(table, seed):
    seed("assignments", {"title": "Lab 1", "course": "Bio"})
    assignments = table("assignments")
    with pytest.raises(ValidationError):
        assignments.set_fields(assignments.all()[0], {"due": "2026-01-01", "title": "x"}, owned=["due"])


def test_append_history_skips_repeats(table, seed, notion):
    seed("applications", {"role": "Intern", "organization": "Acme"})
    apps = table("applications")
    record = apps.all()[0]
    assert apps.append_history(record, "Added by Recruiter")
    assert not apps.append_history(record, "Added by Recruiter")
    assert apps.all(refresh=True)[0].get("history").count("Added by Recruiter") == 1


def test_history_is_append_only(table, seed):
    seed("applications", {"role": "Intern", "organization": "Acme"})
    apps = table("applications")
    with pytest.raises(ValidationError):
        apps.fill_blanks(apps.all()[0], {"history": "overwrite"})


def test_files_and_relation_round_trip():
    from tools.notion.schema import Field, from_property, normalize, to_property
    cover = Field("cover", "Cover", "files")
    page = {"properties": {"Cover": to_property(cover, "https://img.example/a.jpg")}}
    assert from_property(cover, page) == ["https://img.example/a.jpg"]
    course = Field("course", "Course", "relation")
    page = {"properties": {"Course": to_property(course, ["b", "a"])}}
    assert from_property(course, page) == ["b", "a"]
    assert normalize(["b", "a"]) == normalize(["a", "b"])
    assert to_property(cover, None) == {"files": []}
