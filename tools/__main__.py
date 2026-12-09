"""Command line entry point: python -m tools <command> ...

Every command that writes runs as a dry run unless you pass --live
(or set dry_run_by_default: false in config.yaml and leave out --dry-run).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import ROOT, Config
from .errors import Blocked, PersonalAIError


def _print(data) -> None:
    print(json.dumps(data, indent=2, default=str, ensure_ascii=False))


def _dry_run(args, config: Config) -> bool:
    if getattr(args, "live", False):
        return False
    if getattr(args, "dry_run", False):
        return True
    return config.dry_run_default()


def _write_flags(p) -> None:
    p.add_argument("--live", action="store_true", help="really write")
    p.add_argument("--dry-run", action="store_true", help="only show the planned writes")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m tools")
    parser.add_argument("--config", help="path to config.yaml")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate", help="check skills, agents, workflows, adapters, and secrets")
    p = sub.add_parser("sync-adapters", help="regenerate .claude/ and .agents/ adapters")
    p.add_argument("--check", action="store_true")

    notion = sub.add_parser("notion").add_subparsers(dest="action", required=True)
    notion.add_parser("check", help="compare config with the real Notion columns")
    p = notion.add_parser("list")
    p.add_argument("database")
    p.add_argument("--where", action="append", default=[], help="field=value")
    p = notion.add_parser("add", help="create a record unless a duplicate exists")
    p.add_argument("database")
    p.add_argument("--json", required=True, help="logical field values")
    p.add_argument("--icon")
    _write_flags(p)
    p = notion.add_parser("fill", help="fill blank fields only")
    p.add_argument("database")
    p.add_argument("page_id")
    p.add_argument("--json", required=True)
    p.add_argument("--broken", action="append", default=[], help="field proven broken; may be replaced")
    _write_flags(p)
    p = notion.add_parser("set", help="change an application's Decision, Stage, or Status")
    p.add_argument("database")
    p.add_argument("page_id")
    p.add_argument("--json", required=True)
    _write_flags(p)
    p = notion.add_parser("history", help="append one dated line to a History field")
    p.add_argument("database")
    p.add_argument("page_id")
    p.add_argument("line")
    _write_flags(p)

    memory = sub.add_parser("memory").add_subparsers(dest="action", required=True)
    p = memory.add_parser("save")
    p.add_argument("--json", required=True, help='{"name", "type", "summary", "why", "group", "date", "icon"}')
    _write_flags(p)
    p = memory.add_parser("find")
    p.add_argument("query")

    media = sub.add_parser("media").add_subparsers(dest="action", required=True)
    p = media.add_parser("book")
    p.add_argument("title")
    p.add_argument("--author")
    for kind in ("movie", "show"):
        p = media.add_parser(kind)
        p.add_argument("title")
        p.add_argument("--year", type=int)

    p = sub.add_parser("apply", help="fill (and in test or live mode, submit) one application")
    p.add_argument("page_id")
    p.add_argument("--mode", choices=["dry-run", "test", "live"], default="dry-run")
    p.add_argument("--url", help="override the record's official link, e.g. a test page")
    p.add_argument("--resume", help="path to the tailored resume PDF")
    p.add_argument("--cover-letter", help="path to the cover letter PDF")
    p.add_argument("--answers", help="JSON file of question label -> truthful answer")

    wf = sub.add_parser("workflow").add_subparsers(dest="action", required=True)
    wf.add_parser("list")
    wf.add_parser("schedule", help="print crontab lines for workflows that have a time")
    p = wf.add_parser("run")
    p.add_argument("name")
    p.add_argument("--runner", help="claude, codex, or another configured runner")
    p.add_argument("--print-only", action="store_true", help="print agent prompts instead of running them")
    p.add_argument("--input", help="file for event workflows, such as a transcript")
    _write_flags(p)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return _dispatch(args)
    except Blocked as exc:
        _print(exc.to_dict())
        return 3
    except PersonalAIError as exc:
        _print(exc.to_dict())
        return 2
    except OSError as exc:  # network failures from requests are OSError subclasses
        _print({"code": "network_error", "message": type(exc).__name__})
        return 2


def _dispatch(args) -> int:
    if args.command == "validate":
        from .validate import validate
        problems = validate()
        for p in problems:
            print(f"✗ {p}")
        print("All checks passed." if not problems else f"{len(problems)} problem(s).")
        return 1 if problems else 0
    if args.command == "sync-adapters":
        from .adapters import sync
        notes = sync(check=args.check)
        for n in notes:
            print(n)
        print("Adapters are current." if not notes else ("Out of date." if args.check else "Updated."))
        return 1 if (notes and args.check) else 0

    config = Config.load(args.config)
    from .notion.connect import check_schema, open_table
    from .notion.records import WritePlan

    if args.command == "notion":
        if args.action == "check":
            report = check_schema(config)
            _print(report)
            return 0 if all(r["ok"] for r in report) else 1
        plan = WritePlan(dry_run=_dry_run(args, config))
        table = open_table(config, args.database, plan)
        if args.action == "list":
            where = dict(w.split("=", 1) for w in args.where)
            _print([{"id": r.id, **r.values} for r in (table.find(**where) if where else table.all())])
            return 0
        if args.action == "add":
            table.create_if_missing(json.loads(args.json), icon=args.icon)
        else:
            record = next((r for r in table.all() if r.id == args.page_id), None)
            if record is None:
                raise PersonalAIError("page not found in that database", page_id=args.page_id)
            if args.action == "fill":
                table.fill_blanks(record, json.loads(args.json), broken=args.broken)
            elif args.action == "set":
                values = json.loads(args.json)
                owned = {"decision", "stage", "status"}
                if args.database != "applications" or set(values) - owned:
                    raise PersonalAIError("notion set only changes an application's Decision, Stage, or Status")
                table.set_fields(record, values, owned=owned)
            elif args.action == "history":
                table.append_history(record, args.line)
        print(plan.to_json())
        return 0

    if args.command == "memory":
        from .notion.memories import find_relevant, save_memory
        plan = WritePlan(dry_run=_dry_run(args, config) if args.action == "save" else True)
        table = open_table(config, "memories", plan)
        if args.action == "find":
            _print([{"id": r.id, **r.values} for r in find_relevant(table, args.query)])
            return 0
        data = json.loads(args.json)
        outcome, record = save_memory(table, name=data["name"], type=data["type"], summary=data["summary"],
                                      why=data.get("why", ""), group=data.get("group", ""),
                                      when=data.get("date"), icon=data.get("icon"))
        _print({"outcome": outcome, "page_id": record.id, "plan": json.loads(plan.to_json())})
        return 0

    if args.command == "media":
        if args.action == "book":
            from .media.books import lookup_book
            _print(lookup_book(args.title, args.author))
        else:
            from .media.tmdb import lookup_media
            _print(lookup_media(args.title, args.action, args.year, api_key=config.secret_at("media.tmdb_key_env")))
        return 0

    if args.command == "apply":
        return _apply(args, config)

    if args.command == "workflow":
        from .scheduling.runner import load_workflows, run_workflow, schedule_lines
        if args.action == "list":
            for name, flow in load_workflows().items():
                t = flow.get("trigger", {})
                print(f"{name:12} {t.get('type'):10} {t.get('cadence') or t.get('event') or t.get('command') or ''}")
            return 0
        if args.action == "schedule":
            print("\n".join(schedule_lines(config)))
            return 0
        results = run_workflow(args.name, config, dry_run=_dry_run(args, config), runner=args.runner,
                               print_only=args.print_only, input_path=args.input)
        _print(results)
        return 0
    return 1


def _apply(args, config: Config) -> int:
    from playwright.sync_api import sync_playwright

    from .browser.answers import parse_answers
    from .browser.applicant import ApplicationRunner, launch_browser
    from .browser.record import blocked_from_error, mark_applying, record_result
    from .notion.connect import open_table
    from .notion.records import WritePlan

    # Notion writes follow the browser mode: a dry-run browser run never writes Notion.
    plan = WritePlan(dry_run=args.mode == "dry-run")
    table = open_table(config, "applications", plan)
    record = next((r for r in table.all() if r.id == args.page_id), None)
    if record is None:
        raise PersonalAIError("application not found", page_id=args.page_id)
    url = args.url or record.get("link")
    documents = {"resume": args.resume, "cover_letter": args.cover_letter}
    runner = ApplicationRunner(
        answers=parse_answers(ROOT / "context" / "applications.md"),
        documents={k: v for k, v in documents.items() if v},
        extra_answers=json.loads(Path(args.answers).read_text()) if args.answers else None,
        mode=args.mode,
        live_enabled=bool(config.get("applicant.live_submission_enabled")),
        demographic_policy=config.get("applicant.demographic_questions"),
        state_dir=ROOT / config.get("applicant.state_dir", ".state/applications"),
        screenshots_dir=ROOT / config.get("applicant.screenshots_dir", ".state/screenshots"),
    )
    mark_applying(table, record)
    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page()
        try:
            state = runner.run(page, record.id, url)
        except Blocked as exc:
            from .browser.applicant import ApplicationState
            state = ApplicationState.load(runner.state_dir, record.id, url)
            if state.step != "blocked":
                blocked_from_error(state, exc)
        finally:
            browser.close()
    status = record_result(table, record, state, documents)
    _print({"stage": status, "step": state.step, "blocked": state.blocked,
            "filled": state.filled, "screenshots": state.screenshots, "plan": json.loads(plan.to_json())})
    return 3 if state.step == "blocked" else 0


if __name__ == "__main__":
    sys.exit(main())
