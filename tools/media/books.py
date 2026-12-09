"""Look up book details with Apple's public book search (no key needed)."""

from __future__ import annotations

import requests

from ..notion.schema import normalize

SEARCH = "https://itunes.apple.com/search"


def _main_title(title: str) -> str:
    return normalize(title.split(":")[0].split(" (")[0])


def pick_book(results: list[dict], title: str, author: str | None = None) -> dict | None:
    """Return the single result that matches title (and author, when given)."""
    want_title = _main_title(title)
    want_author = normalize(author) if author else None
    matches = []
    for r in results:
        if _main_title(r.get("trackName", "")) != want_title:
            continue
        if want_author and want_author not in normalize(r.get("artistName", "")):
            continue
        matches.append(r)
    authors = {normalize(m.get("artistName")) for m in matches}
    if not matches or len(authors) != 1:
        return None  # nothing found, or several different books share the title
    best = matches[0]
    art = best.get("artworkUrl100") or ""
    return {
        "title": best.get("trackName"),
        "author": best.get("artistName"),
        "cover": art.replace("100x100bb", "600x600bb") if art else None,
        "published": (best.get("releaseDate") or "")[:10] or None,
        "genre": (best.get("genres") or [None])[0],
        "source": best.get("trackViewUrl"),
    }


def lookup_book(title: str, author: str | None = None, session=requests) -> dict | None:
    term = f"{title} {author or ''}".strip()
    resp = session.get(SEARCH, params={"term": term, "media": "ebook", "entity": "ebook", "limit": 15},
                       timeout=20)
    resp.raise_for_status()
    return pick_book(resp.json().get("results", []), title, author)
