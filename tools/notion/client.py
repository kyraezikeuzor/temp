"""Minimal Notion REST client. Any object with the same four methods can stand in
for it, which is how the tests run without a network."""

from __future__ import annotations

import time
from typing import Any

import requests

from ..errors import ServiceError

API = "https://api.notion.com/v1"
VERSION = "2022-06-28"


class NotionAPI:
    def __init__(self, token: str, session: requests.Session | None = None):
        self.session = session or requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {token}",
            "Notion-Version": VERSION,
            "Content-Type": "application/json",
        })

    def _call(self, method: str, path: str, body: dict | None = None) -> dict:
        for attempt in range(4):
            resp = self.session.request(method, f"{API}{path}", json=body, timeout=30)
            if resp.status_code == 429 or resp.status_code >= 500:
                time.sleep(float(resp.headers.get("Retry-After", 2 ** attempt)))
                continue
            if resp.status_code >= 400:
                # Log the Notion error code only. The body can echo page content.
                try:
                    code = resp.json().get("code", "unknown")
                except ValueError:
                    code = "unknown"
                raise ServiceError("Notion request failed", status=resp.status_code, notion_code=code, path=path)
            return resp.json()
        raise ServiceError("Notion kept rate limiting or failing", path=path)

    def retrieve_database(self, database_id: str) -> dict:
        return self._call("GET", f"/databases/{database_id}")

    def query(self, database_id: str, filter: dict | None = None) -> list[dict]:
        pages: list[dict] = []
        body: dict[str, Any] = {"page_size": 100}
        if filter:
            body["filter"] = filter
        while True:
            data = self._call("POST", f"/databases/{database_id}/query", body)
            pages.extend(data.get("results", []))
            if not data.get("has_more"):
                return pages
            body["start_cursor"] = data["next_cursor"]

    def create_page(self, database_id: str, properties: dict, icon: str | None = None,
                    cover_url: str | None = None) -> dict:
        body: dict[str, Any] = {"parent": {"database_id": database_id}, "properties": properties}
        if icon:
            body["icon"] = {"type": "emoji", "emoji": icon}
        if cover_url:
            body["cover"] = {"type": "external", "external": {"url": cover_url}}
        return self._call("POST", "/pages", body)

    def update_page(self, page_id: str, properties: dict, icon: str | None = None,
                    cover_url: str | None = None) -> dict:
        body: dict[str, Any] = {"properties": properties}
        if icon:
            body["icon"] = {"type": "emoji", "emoji": icon}
        if cover_url:
            body["cover"] = {"type": "external", "external": {"url": cover_url}}
        return self._call("PATCH", f"/pages/{page_id}", body)
