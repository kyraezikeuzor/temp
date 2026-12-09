"""Map logical field names to Notion properties and convert values both ways.

Agents use logical names such as "deadline". The config file maps each one to
the real Notion property name and type, so a renamed column needs one config
change and no code change.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from ..errors import ConfigError, ValidationError

SUPPORTED_TYPES = {
    "title", "rich_text", "number", "url", "select", "multi_select",
    "status", "date", "checkbox", "email", "phone_number", "page_cover",
    "files", "relation",
}
RICH_TEXT_CHUNK = 2000


@dataclass(frozen=True)
class Field:
    key: str
    name: str
    type: str
    user_authored: bool = False   # Kyra's own writing or planning: never written by agents
    append_only: bool = False     # History fields: only append_history may change them


@dataclass
class DatabaseSchema:
    name: str
    id_env: str | None
    fields: dict[str, Field]
    dedupe_on: list[list[str]] = field(default_factory=list)

    @classmethod
    def from_config(cls, name: str, data: dict) -> "DatabaseSchema":
        fields: dict[str, Field] = {}
        for key, spec in (data.get("fields") or {}).items():
            if isinstance(spec, str):
                spec = {"name": spec, "type": "rich_text"}
            ftype = spec.get("type", "rich_text")
            if ftype not in SUPPORTED_TYPES:
                raise ConfigError(f"unsupported Notion type {ftype!r}", database=name, field=key)
            fields[key] = Field(
                key=key,
                name=spec.get("name", key),
                type=ftype,
                user_authored=bool(spec.get("user_authored")),
                append_only=bool(spec.get("append_only")),
            )
        titles = [f for f in fields.values() if f.type == "title"]
        if len(titles) != 1:
            raise ConfigError("each database needs exactly one title field", database=name)
        dedupe = data.get("dedupe_on") or [[titles[0].key]]
        # A flat list [a, b] is one group. [[a], [b, c]] is several groups:
        # a record is a duplicate when every field in any one group matches.
        if dedupe and all(isinstance(x, str) for x in dedupe):
            dedupe = [dedupe]
        for group in dedupe:
            for key in group:
                if key not in fields:
                    raise ConfigError(f"dedupe field {key!r} is not mapped", database=name)
        return cls(name=name, id_env=data.get("id_env"), fields=fields, dedupe_on=dedupe)

    @property
    def title_field(self) -> Field:
        return next(f for f in self.fields.values() if f.type == "title")

    def field(self, key: str) -> Field:
        try:
            return self.fields[key]
        except KeyError:
            raise ValidationError(f"unknown field {key!r} for {self.name}", database=self.name) from None


def is_blank(value: Any) -> bool:
    return value is None or value == "" or value == [] or (isinstance(value, str) and not value.strip())


def to_property(f: Field, value: Any) -> dict:
    t = f.type
    if t in ("title", "rich_text"):
        text = "" if value is None else str(value)
        chunks = [text[i:i + RICH_TEXT_CHUNK] for i in range(0, len(text), RICH_TEXT_CHUNK)] or [""]
        return {t: [{"type": "text", "text": {"content": c}} for c in chunks if c or len(chunks) == 1]}
    if t == "number":
        return {"number": None if is_blank(value) else float(value) if "." in str(value) else int(value)}
    if t in ("url", "email", "phone_number"):
        return {t: None if is_blank(value) else str(value)}
    if t in ("select", "status"):
        return {t: None if is_blank(value) else {"name": str(value)}}
    if t == "multi_select":
        items = value if isinstance(value, list) else [v.strip() for v in str(value).split(",") if v.strip()]
        return {"multi_select": [{"name": str(v)} for v in items]}
    if t == "date":
        return {"date": None if is_blank(value) else {"start": str(value)}}
    if t == "checkbox":
        return {"checkbox": bool(value)}
    if t == "files":
        urls = value if isinstance(value, list) else [] if is_blank(value) else [value]
        return {"files": [{"name": u.rsplit("/", 1)[-1][:100] or "file", "type": "external",
                           "external": {"url": u}} for u in urls]}
    if t == "relation":
        ids = value if isinstance(value, list) else [] if is_blank(value) else [value]
        return {"relation": [{"id": i} for i in ids]}
    raise ValidationError(f"cannot convert type {t}")


def from_property(f: Field, page: dict) -> Any:
    if f.type == "page_cover":
        cover = page.get("cover") or {}
        return (cover.get(cover.get("type", "external")) or {}).get("url")
    prop = (page.get("properties") or {}).get(f.name)
    if prop is None:
        return None
    t = prop.get("type", f.type)
    raw = prop.get(t)
    if t in ("title", "rich_text"):
        return "".join(part.get("plain_text") or part.get("text", {}).get("content", "") for part in raw or [])
    if t in ("select", "status"):
        return raw.get("name") if raw else None
    if t == "multi_select":
        return [x.get("name") for x in raw or []]
    if t == "date":
        return raw.get("start") if raw else None
    if t == "files":
        urls = [(item.get(item.get("type", "external")) or {}).get("url") for item in raw or []]
        return [u for u in urls if u]
    if t == "relation":
        return [item["id"] for item in raw or []]
    return raw


def normalize(value: Any) -> str:
    """Normalize a value for duplicate detection."""
    if value is None:
        return ""
    if isinstance(value, list):
        return ",".join(sorted(normalize(v) for v in value))
    text = str(value).strip().lower()
    if text.startswith(("http://", "https://")):
        text = re.sub(r"^https?://(www\.)?", "", text)
        text = re.sub(r"[?#].*$", "", text).rstrip("/")
        return text
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()
