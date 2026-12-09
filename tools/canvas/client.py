"""Read-only Canvas client. It reads assignments only: no grades, announcements,
discussions, or notifications."""

from __future__ import annotations

import requests

from ..errors import ServiceError


class CanvasAPI:
    def __init__(self, base_url: str, token: str, session: requests.Session | None = None):
        self.base = base_url.rstrip("/") + "/api/v1"
        self.session = session or requests.Session()
        self.session.headers["Authorization"] = f"Bearer {token}"

    def _get_all(self, path: str, params: dict | None = None) -> list[dict]:
        url, items = f"{self.base}{path}", []
        params = {"per_page": 100, **(params or {})}
        while url:
            resp = self.session.get(url, params=params, timeout=30)
            if resp.status_code >= 400:
                raise ServiceError("Canvas request failed", status=resp.status_code, path=path)
            items.extend(resp.json())
            url = resp.links.get("next", {}).get("url")
            params = None
        return items

    def courses(self) -> list[dict]:
        return self._get_all("/courses", {"enrollment_state": "active"})

    def assignments(self, course_id: int | str) -> list[dict]:
        return self._get_all(f"/courses/{course_id}/assignments")
