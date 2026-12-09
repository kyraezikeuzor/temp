"""Idempotent record operations on one Notion database.

Rules enforced here, so every agent gets them for free:
- Writes go to a WritePlan. In dry-run mode nothing else happens.
- create_if_missing never creates a duplicate.
- fill_blanks only writes empty fields, or fields named as clearly broken.
- Fields marked user_authored are never written.
- Fields marked append_only change only through append_history.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Iterable

from ..errors import ValidationError
from .schema import DatabaseSchema, from_property, is_blank, normalize, to_property


@dataclass
class Record:
    id: str
    values: dict[str, Any]
    icon: str | None = None

    def get(self, key: str) -> Any:
        return self.values.get(key)


@dataclass
class WritePlan:
    dry_run: bool
    actions: list[dict] = field(default_factory=list)

    def add(self, action: str, database: str, **info) -> None:
        self.actions.append({"action": action, "database": database, **info})

    def writes(self) -> list[dict]:
        return [a for a in self.actions if a["action"] in ("create", "update", "append_history")]

    def to_json(self) -> str:
        return json.dumps({"dry_run": self.dry_run, "actions": self.actions}, indent=2, default=str)


class Table:
    def __init__(self, backend, schema: DatabaseSchema, database_id: str, plan: WritePlan):
        self.backend = backend
        self.schema = schema
        self.database_id = database_id
        self.plan = plan
        self._cache: list[Record] | None = None

    # Reading -----------------------------------------------------------------

    def _to_record(self, page: dict) -> Record:
        values = {k: from_property(f, page) for k, f in self.schema.fields.items()}
        icon = (page.get("icon") or {}).get("emoji")
        return Record(id=page["id"], values=values, icon=icon)

    def all(self, refresh: bool = False) -> list[Record]:
        if self._cache is None or refresh:
            self._cache = [self._to_record(p) for p in self.backend.query(self.database_id)]
        return list(self._cache)

    def find(self, **criteria) -> list[Record]:
        return [r for r in self.all()
                if all(normalize(r.get(k)) == normalize(v) for k, v in criteria.items())]

    def find_duplicate(self, values: dict) -> Record | None:
        for group in self.schema.dedupe_on:
            wanted = [normalize(values.get(k)) for k in group]
            if any(not w for w in wanted):
                continue
            for record in self.all():
                if [normalize(record.get(k)) for k in group] == wanted:
                    return record
        return None

    # Writing -----------------------------------------------------------------

    def _properties(self, values: dict, *, allow_append_only: bool = False) -> tuple[dict, str | None]:
        props: dict = {}
        cover = None
        for key, value in values.items():
            f = self.schema.field(key)
            if f.user_authored:
                raise ValidationError(f"{self.schema.name}.{key} belongs to Kyra and is never written",
                                      field=key)
            if f.append_only and not allow_append_only:
                raise ValidationError(f"{self.schema.name}.{key} is append-only", field=key)
            if f.type == "page_cover":
                cover = value
            else:
                props[f.name] = to_property(f, value)
        return props, cover

    def _remember(self, record: Record) -> None:
        if self._cache is not None:
            self._cache = [r for r in self._cache if r.id != record.id] + [record]

    def create_if_missing(self, values: dict, icon: str | None = None) -> tuple[Record, bool]:
        """Return (record, created). Re-running with the same values creates nothing."""
        existing = self.find_duplicate(values)
        if existing:
            self.plan.add("skip_duplicate", self.schema.name, page_id=existing.id,
                          title=existing.get(self.schema.title_field.key))
            return existing, False
        props, cover = self._properties(values)
        title = values.get(self.schema.title_field.key)
        if self.plan.dry_run:
            record = Record(id=f"dry-run:{normalize(title)}", values=dict(values), icon=icon)
        else:
            page = self.backend.create_page(self.database_id, props, icon=icon, cover_url=cover)
            record = self._to_record(page)
        self.plan.add("create", self.schema.name, page_id=record.id, title=title,
                      fields=sorted(values), icon=icon)
        self._remember(record)
        return record, True

    def fill_blanks(self, record: Record, values: dict, broken: Iterable[str] = ()) -> dict:
        """Write only blank fields, plus fields the caller proved are broken.

        Returns the fields that were (or would be) written.
        """
        broken = set(broken)
        changes = {}
        for key, value in values.items():
            if is_blank(value):
                continue
            current = record.get(key)
            if is_blank(current) or (key in broken and normalize(current) != normalize(value)):
                changes[key] = value
        return self._write(record, changes, reason="fill_blanks")

    def set_fields(self, record: Record, values: dict, owned: Iterable[str]) -> dict:
        """Overwrite fields that an agent owns, such as Canvas due dates.

        owned must list every key. Unchanged values produce no write.
        """
        owned = set(owned)
        stray = set(values) - owned
        if stray:
            raise ValidationError("set_fields may only change owned fields", fields=sorted(stray))
        changes = {k: v for k, v in values.items() if normalize(record.get(k)) != normalize(v)}
        return self._write(record, changes, reason="set_fields")

    def set_icon(self, record: Record, icon: str) -> bool:
        if record.icon:
            return False
        if not self.plan.dry_run:
            self.backend.update_page(record.id, {}, icon=icon)
        record.icon = icon
        self.plan.add("update", self.schema.name, page_id=record.id, fields=["icon"], icon=icon)
        return True

    def _write(self, record: Record, changes: dict, reason: str) -> dict:
        if not changes:
            return {}
        props, cover = self._properties(changes)
        if not self.plan.dry_run:
            self.backend.update_page(record.id, props, cover_url=cover)
        record.values.update(changes)
        self.plan.add("update", self.schema.name, page_id=record.id, reason=reason,
                      title=record.get(self.schema.title_field.key), changes=changes)
        return changes

    def append_history(self, record: Record, line: str, key: str = "history",
                       when: date | None = None) -> bool:
        """Append one dated line to an append-only History field. Exact repeats are skipped."""
        f = self.schema.field(key)
        if not f.append_only:
            raise ValidationError(f"{self.schema.name}.{key} is not an append-only field")
        stamp = (when or date.today()).isoformat()
        entry = f"{stamp}: {line.strip()}"
        current = record.get(key) or ""
        if line.strip() and any(l.split(": ", 1)[-1] == line.strip() for l in current.splitlines()):
            self.plan.add("skip_history", self.schema.name, page_id=record.id, line=line)
            return False
        updated = f"{current}\n{entry}".strip()
        props, _ = self._properties({key: updated}, allow_append_only=True)
        if not self.plan.dry_run:
            self.backend.update_page(record.id, props)
        record.values[key] = updated
        self.plan.add("append_history", self.schema.name, page_id=record.id, line=entry)
        return True
