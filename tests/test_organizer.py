"""Phase 3: Organizer fills blanks, never overwrites, and is idempotent."""

from tools.notion.records import WritePlan
from tools.scheduling.jobs import organizer_pass

BOOK = {"title": "Kindred", "author": "Octavia E. Butler", "cover": "https://img/kindred.jpg",
        "genre": "Fiction & Literature", "published": "1979-06-01"}


def run(config, notion, **kw):
    plan = WritePlan(dry_run=False)
    kw.setdefault("book_lookup", lambda title, author: BOOK if title == "Kindred" else None)
    kw.setdefault("media_lookup", lambda title, kind, year: None)
    kw.setdefault("link_check", lambda url: {"url": url, "state": "ok", "status": 200})
    return organizer_pass(config, plan, notion, **kw), plan


def test_fills_blank_fields_and_keeps_kyras_values(config, notion, seed, table):
    seed("books", {"title": "Kindred", "author": "Butler (my copy)", "review": "Loved the ending."})
    report, _ = run(config, notion)
    book = table("books").all()[0]
    assert book.get("cover") == [BOOK["cover"]]
    assert book.get("author") == "Butler (my copy)"
    assert book.get("review") == "Loved the ending."
    assert report["filled"][0]["fields"] == ["cover"]


def test_genre_is_left_for_the_agent(config, notion, seed, table):
    seed("books", {"title": "Kindred"})
    report, _ = run(config, notion)
    assert table("books").all()[0].get("genre") is None
    assert any("Type" in i["why"] for i in report["needs_agent"])


def test_second_run_writes_nothing(config, notion, seed):
    seed("books", {"title": "Kindred"})
    run(config, notion)
    writes = len(notion.writes)
    _, plan = run(config, notion)
    assert len(notion.writes) == writes
    assert plan.writes() == []


def test_ambiguous_books_go_to_agent(config, notion, seed):
    seed("books", {"title": "Unknown Title"})
    report, _ = run(config, notion)
    assert report["needs_agent"][0]["why"] == "no unambiguous match"
    assert notion.writes == []


def test_moved_link_is_repaired_and_dead_link_reported(config, notion, seed, table):
    seed("resources", {"title": "A", "link": "https://old/a", "kind": "Article", "summary": "s"})
    seed("resources", {"title": "B", "link": "https://dead/b", "kind": "Article", "summary": "s"})
    checks = {"https://old/a": {"state": "moved", "new_url": "https://new/a"},
              "https://dead/b": {"state": "broken", "status": 404}}
    report, _ = run(config, notion, link_check=lambda url: {"url": url, **checks[url]})
    links = {r.get("title"): r.get("link") for r in table("resources").all()}
    assert links == {"A": "https://new/a", "B": "https://dead/b"}
    assert any(i["why"] == "link returns 404" for i in report["needs_agent"])


def test_dry_run_changes_nothing(config, notion, seed):
    seed("books", {"title": "Kindred"})
    plan = WritePlan(dry_run=True)
    organizer_pass(config, plan, notion, book_lookup=lambda t, a: BOOK, media_lookup=lambda *a: None,
                 link_check=lambda url: {"state": "ok"})
    assert notion.writes == []
    assert plan.writes()


def test_missing_tmdb_key_is_reported_not_fatal(config, notion, seed):
    seed("media", {"title": "Arrival"})
    plan = WritePlan(dry_run=True)
    report = organizer_pass(config, plan, notion, book_lookup=lambda t, a: None,
                          link_check=lambda url: {"state": "ok"})
    assert any(e.get("code") == "missing_secret" for e in report["errors"])
