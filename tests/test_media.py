from tools.media.books import pick_book
from tools.media.tmdb import pick_media


def test_book_match_needs_one_author():
    results = [{"trackName": "Beloved", "artistName": "Toni Morrison", "artworkUrl100": "https://x/100x100bb.jpg"},
               {"trackName": "Beloved: A Novel", "artistName": "Toni Morrison"}]
    found = pick_book(results, "Beloved")
    assert found["author"] == "Toni Morrison"
    assert found["cover"].endswith("600x600bb.jpg")


def test_book_with_same_title_by_two_authors_is_ambiguous():
    results = [{"trackName": "Atlas", "artistName": "A. One"}, {"trackName": "Atlas", "artistName": "B. Two"}]
    assert pick_book(results, "Atlas") is None
    assert pick_book(results, "Atlas", "B. Two")["author"] == "B. Two"


def test_media_year_resolves_remakes():
    results = [{"title": "Dune", "release_date": "1984-12-14", "poster_path": "/a.jpg", "id": 1},
               {"title": "Dune", "release_date": "2021-10-22", "poster_path": "/b.jpg", "id": 2}]
    assert pick_media(results, "Dune") is None
    assert pick_media(results, "Dune", 2021)["cover"].endswith("/b.jpg")
