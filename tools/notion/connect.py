"""Build Table objects from config."""

from __future__ import annotations

from ..config import Config
from ..errors import ConfigError
from .client import NotionAPI
from .records import Table, WritePlan
from .schema import DatabaseSchema


def schema_for(config: Config, name: str) -> DatabaseSchema:
    data = config.get(f"notion.databases.{name}")
    if not data:
        raise ConfigError(f"database {name!r} is not configured", database=name)
    return DatabaseSchema.from_config(name, data)


def open_table(config: Config, name: str, plan: WritePlan, backend=None) -> Table:
    schema = schema_for(config, name)
    if backend is None:
        backend = NotionAPI(config.secret_at("notion.token_env"))
    database_id = config.secret(schema.id_env)
    return Table(backend, schema, database_id, plan)


def check_schema(config: Config, backend=None) -> list[dict]:
    """Compare each configured database with the real Notion columns."""
    backend = backend or NotionAPI(config.secret_at("notion.token_env"))
    report = []
    for name in (config.get("notion.databases") or {}):
        schema = schema_for(config, name)
        entry = {"database": name, "ok": True, "problems": []}
        try:
            db = backend.retrieve_database(config.secret(schema.id_env))
        except Exception as exc:  # report every database, then stop
            details = getattr(exc, "details", {}) or {}
            problem = getattr(exc, "message", str(exc))
            if details.get("notion_code") == "object_not_found":
                problem = "not found: share this database with the Notion integration"
            elif details.get("notion_code"):
                problem = f"{problem} ({details['notion_code']})"
            entry.update(ok=False, problems=[problem])
            report.append(entry)
            continue
        columns = {k: v.get("type") for k, v in db.get("properties", {}).items()}
        for f in schema.fields.values():
            if f.type == "page_cover":
                continue
            if f.name not in columns:
                entry["problems"].append(f"missing column {f.name!r}")
            elif columns[f.name] != f.type:
                entry["problems"].append(f"column {f.name!r} is {columns[f.name]}, config says {f.type}")
        entry["ok"] = not entry["problems"]
        report.append(entry)
    return report
