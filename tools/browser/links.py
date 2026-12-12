"""Check links for the Organizer. A link is "clearly broken" only on 404 or 410.
A permanent redirect gives a safe repair target."""

from __future__ import annotations

import requests


def check_link(url: str, session=requests) -> dict:
    try:
        resp = session.head(url, allow_redirects=False, timeout=15)
        if resp.status_code in (405, 403):
            resp = session.get(url, allow_redirects=False, timeout=15, stream=True)
    except requests.RequestException as exc:
        return {"url": url, "state": "unreachable", "detail": type(exc).__name__}
    code = resp.status_code
    if code in (301, 308) and resp.headers.get("Location", "").startswith("http"):
        return {"url": url, "state": "moved", "new_url": resp.headers["Location"], "status": code}
    if code in (404, 410):
        return {"url": url, "state": "broken", "status": code}
    return {"url": url, "state": "ok" if code < 400 else "uncertain", "status": code}
