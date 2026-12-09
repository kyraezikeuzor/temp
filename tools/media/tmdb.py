"""Look up movie and show posters with The Movie Database. Needs TMDB_API_KEY."""

from __future__ import annotations

import requests

from ..notion.schema import normalize

API = "https://api.themoviedb.org/3"
IMAGE = "https://image.tmdb.org/t/p/w500"


def pick_media(results: list[dict], title: str, year: int | None = None) -> dict | None:
    want = normalize(title)
    matches = []
    for r in results:
        name = r.get("title") or r.get("name") or ""
        if normalize(name) != want:
            continue
        released = (r.get("release_date") or r.get("first_air_date") or "")[:4]
        if year and released != str(year):
            continue
        matches.append(r)
    if len(matches) != 1:
        return None
    best = matches[0]
    released = best.get("release_date") or best.get("first_air_date") or ""
    return {
        "title": best.get("title") or best.get("name"),
        "year": int(released[:4]) if released[:4].isdigit() else None,
        "cover": f"{IMAGE}{best['poster_path']}" if best.get("poster_path") else None,
        "tmdb_id": best.get("id"),
    }


def lookup_media(title: str, kind: str = "movie", year: int | None = None, *, api_key: str,
                 session=requests) -> dict | None:
    path = "/search/tv" if kind.lower() in ("show", "tv", "series") else "/search/movie"
    params = {"query": title}
    headers = {}
    if api_key.count(".") == 2:      # v4 read access token
        headers["Authorization"] = f"Bearer {api_key}"
    else:                            # v3 API key
        params["api_key"] = api_key
    resp = session.get(f"{API}{path}", params=params, headers=headers, timeout=20)
    resp.raise_for_status()
    return pick_media(resp.json().get("results", []), title, year)
