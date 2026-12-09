"""In-memory stand-in for the Notion API. It stores pages in Notion's own JSON shape."""

from __future__ import annotations

import copy
import itertools

from tools.notion.schema import DatabaseSchema, to_property


class FakeNotion:
    def __init__(self):
        self.pages: dict[str, dict] = {}
        self.writes: list[tuple] = []
        self._ids = itertools.count(1)

    def seed(self, database_id: str, schema: DatabaseSchema, values: dict, icon: str | None = None) -> str:
        props, cover = {}, None
        for key, value in values.items():
            f = schema.fields[key]
            if f.type == "page_cover":
                cover = value
            else:
                props[f.name] = to_property(f, value)
        page = self._make(database_id, props, icon, cover)
        return page["id"]

    def _make(self, database_id, properties, icon, cover_url):
        pid = f"page-{next(self._ids)}"
        page = {"id": pid, "parent": {"database_id": database_id}, "properties": copy.deepcopy(properties),
                "icon": {"type": "emoji", "emoji": icon} if icon else None,
                "cover": {"type": "external", "external": {"url": cover_url}} if cover_url else None}
        self.pages[pid] = page
        return page

    def query(self, database_id, filter=None):
        return [copy.deepcopy(p) for p in self.pages.values() if p["parent"]["database_id"] == database_id]

    def create_page(self, database_id, properties, icon=None, cover_url=None):
        self.writes.append(("create", database_id))
        return copy.deepcopy(self._make(database_id, properties, icon, cover_url))

    def update_page(self, page_id, properties, icon=None, cover_url=None):
        self.writes.append(("update", page_id, sorted(properties)))
        page = self.pages[page_id]
        page["properties"].update(copy.deepcopy(properties))
        if icon:
            page["icon"] = {"type": "emoji", "emoji": icon}
        if cover_url:
            page["cover"] = {"type": "external", "external": {"url": cover_url}}
        return copy.deepcopy(page)

    def retrieve_database(self, database_id):
        return {"id": database_id, "properties": {}}
