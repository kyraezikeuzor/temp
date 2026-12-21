"""Deterministic Notion task operations; no AI runner is involved."""

from __future__ import annotations

import argparse
import json
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from .config import Config, ROOT
from .errors import PersonalAIError
from .notion.connect import open_table
from .notion.records import Table, WritePlan
from .notion.schema import normalize

TYPES = ("Academic", "Career", "Nonprofit", "Creative", "Technology", "Business")
STATUSES = ("Inbox", "Active", "Archive")


def task_config(config: Config) -> Config:
    # Installed configurations predate Tasks. Use the example's mapping if
    # absent, without rewriting private config.yaml or any other database.
    if config.get("notion.databases.tasks"):
        return config
    import yaml
    from copy import deepcopy
    data = deepcopy(config.data)
    mapping = yaml.safe_load((ROOT / "config.example.yaml").read_text())["notion"]["databases"]["tasks"]
    data.setdefault("notion", {}).setdefault("databases", {})["tasks"] = mapping
    return Config(data, config.path)


def due_date(value: str) -> str:
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError(value)
        return value
    except ValueError:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD (a date, not a time)") from None


def list_tasks(table: Table, *, today: date, week: bool = False, include_archive: bool = False) -> list[dict]:
    records = []
    for record in table.all():
        if not include_archive and record.get("status") == "Archive":
            continue
        due = record.get("due")
        if week:
            # Include overdue tasks so a weekly review never silently drops them.
            if not due or date.fromisoformat(due[:10]) > today + timedelta(days=7):
                continue
        records.append({"id": record.id, **record.values})
    return sorted(records, key=lambda r: (not bool(r.get("due")), r.get("due") or "", r.get("title") or ""))


def add_task(table: Table, title: str, *, due: str | None = None, kind: str | None = None) -> None:
    title = title.strip()
    if not title:
        raise PersonalAIError("task title cannot be empty")
    values = {"title": title, "status": "Active" if due else "Inbox"}
    if due:
        values["due"] = due
    if kind:
        values["kind"] = kind
    # Existing records, including archived ones, are retained unchanged.
    table.create_if_missing(values)


def change_task(table: Table, task_id: str, changes: dict) -> None:
    record = next((r for r in table.all() if r.id == task_id), None)
    if record is None:
        raise PersonalAIError("task not found in Tasks", page_id=task_id)
    if not changes:
        raise PersonalAIError("specify at least one task update")
    if "title" in changes:
        title = changes["title"].strip()
        if not title:
            raise PersonalAIError("task title cannot be empty")
        duplicate = next((r for r in table.all() if r.id != record.id and
                          normalize(r.get("title")) == normalize(title)), None)
        if duplicate:
            raise PersonalAIError("another task already has that title", page_id=duplicate.id)
        changes = {**changes, "title": title}
    table.set_fields(record, changes, owned={"title", "status", "due", "kind"})


def _write_flags(parser: argparse.ArgumentParser) -> None:
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--live", action="store_true", help="apply the change to Notion")
    flags.add_argument("--dry-run", action="store_true", help="preview only (default)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="temp tasks", description=__doc__)
    parser.add_argument("--config", help="override config.yaml")
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("list", help="list unfinished tasks by due date")
    p.add_argument("--all", action="store_true", help="include archived tasks")
    sub.add_parser("week", help="show overdue tasks and tasks due in the next seven days")
    p = sub.add_parser("add", help="capture a new task, unless a duplicate exists")
    p.add_argument("title")
    p.add_argument("--due", type=due_date)
    p.add_argument("--type", dest="kind", choices=TYPES)
    _write_flags(p)
    p = sub.add_parser("complete", help="mark a specific task Archive")
    p.add_argument("id")
    _write_flags(p)
    p = sub.add_parser("update", help="change an existing task")
    p.add_argument("id")
    p.add_argument("--title")
    p.add_argument("--type", dest="kind", choices=TYPES)
    p.add_argument("--status", choices=STATUSES)
    due = p.add_mutually_exclusive_group()
    due.add_argument("--due", type=due_date)
    due.add_argument("--clear-due", action="store_true")
    _write_flags(p)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = task_config(Config.load(args.config))
        plan = WritePlan(dry_run=not getattr(args, "live", False))
        table = open_table(config, "tasks", plan)
        if args.action in ("list", "week"):
            today = datetime.now(ZoneInfo(config.get("timezone", "America/New_York"))).date()
            rows = list_tasks(table, today=today, week=args.action == "week",
                              include_archive=getattr(args, "all", False))
            print(json.dumps(rows, indent=2, ensure_ascii=False, default=str))
        else:
            if args.action == "add":
                add_task(table, args.title, due=args.due, kind=args.kind)
            elif args.action == "complete":
                change_task(table, args.id, {"status": "Archive"})
            else:
                values = {key: getattr(args, key) for key in ("title", "due", "kind", "status")
                          if getattr(args, key) is not None}
                if args.clear_due:
                    values["due"] = None
                change_task(table, args.id, values)
            print(plan.to_json())
        return 0
    except (PersonalAIError, OSError) as exc:
        print(json.dumps(exc.to_dict() if isinstance(exc, PersonalAIError)
                         else {"code": "network_error", "message": type(exc).__name__}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
