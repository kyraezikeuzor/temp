"""Run workflows by hand or from any scheduler.

A workflow file in workflows/ lists steps. A "job" step runs deterministic code
from jobs.py. An "agent" step hands a prompt to the configured AI runner
(Claude, Codex, or another CLI), with the previous step's report attached.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from ..config import ROOT, Config
from ..errors import ConfigError, PersonalAIError
from ..notion.records import WritePlan
from .jobs import JOBS

CRON_DAYS = {"nightly": "*", "daily": "*", "weekdays": "1-5", "sunday": "0", "saturday": "6"}


def load_workflows(root: Path = ROOT) -> dict[str, dict]:
    flows = {}
    for path in sorted((root / "workflows").glob("*.yaml")):
        data = yaml.safe_load(path.read_text())
        data["_file"] = str(path.relative_to(root))
        flows[path.stem] = data
    return flows


def build_prompt(flow: dict, step: dict, dry_run: bool, report: dict | None, input_path: str | None) -> str:
    agent = step["agent"]
    mode = ("DRY RUN. Do not change Notion, files outside .state/, or any website. Run tool commands "
            "without --live and report the changes you would make."
            if dry_run else
            "LIVE. You may write through the tools in tools/ by adding --live to write commands.")
    lines = [
        f"You are running the {agent.title()} agent of Kyra's Personal AI.",
        f"Read AGENTS.md, then agents/{agent}.md, and follow them exactly. Load every listed skill that applies to this task.",
        f"Mode: {mode}",
        f"Task: {step['task'].strip()}",
    ]
    if input_path:
        lines.append(f"Input: {input_path}")
    if report:
        lines.append("Report from the previous step:\n```json\n" + json.dumps(report, indent=2, default=str)
                     + "\n```")
    lines.append("Finish with a short summary of what changed, what you skipped, and why.")
    return "\n\n".join(lines)


def runner_command(config: Config, runner: str | None, prompt: str) -> list[str]:
    name = runner or config.get("runner.default", "claude")
    template = config.get(f"runner.commands.{name}")
    if not template:
        raise ConfigError(f"no command configured for runner {name!r}", runner=name)
    return [part.replace("{prompt}", prompt) for part in template]


def run_workflow(name: str, config: Config, *, dry_run: bool, runner: str | None = None,
                 print_only: bool = False, input_path: str | None = None, backend=None,
                 _seen: set[str] | None = None) -> list[dict]:
    flows = load_workflows()
    if name not in flows:
        raise ConfigError(f"unknown workflow {name!r}", known=sorted(flows))
    flow = flows[name]
    if flow.get("requires_input") and not input_path:
        raise ConfigError(f"workflow {name!r} needs --input", workflow=name)
    results, report = [], None
    for step in flow.get("steps", []):
        if "job" in step:
            plan = WritePlan(dry_run=dry_run)
            try:
                report = JOBS[step["job"]](config, plan, backend, input_path)
            except PersonalAIError as exc:
                report = {"error": exc.to_dict()}
            report = {**(report or {}), "writes": plan.actions}
            results.append({"step": step["job"], "report": report})
            if "error" in report and step.get("stop_on_error", True):
                break
        elif "agent" in step:
            prompt = build_prompt(flow, step, dry_run, report, input_path)
            command = runner_command(config, runner, prompt)
            if print_only:
                results.append({"step": f"agent:{step['agent']}", "printed": True,
                                "runner_found": bool(shutil.which(command[0])), "prompt": prompt})
                continue
            if not shutil.which(command[0]):
                results.append({"step": f"agent:{step['agent']}", "error": "runner_not_found",
                                "runner": command[0]})
                return results
            if (runner or config.get("runner.default")) == "aside":
                print(f"Temp: starting {step['agent']} in Aside. Live progress follows:",
                      file=sys.stderr, flush=True)
                # Aside sends progress to stderr and final JSON to stdout.
                done = subprocess.run(command, cwd=ROOT, text=True,
                                      stdout=subprocess.PIPE, stderr=None)
            else:
                done = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
            from ..usage import record_run
            record_run(runner or config.get("runner.default", "claude"), step["agent"], done.stdout, done.returncode)
            results.append({"step": f"agent:{step['agent']}", "exit_code": done.returncode,
                            "output": done.stdout[-4000:], "stderr": (done.stderr or "")[-1000:]})
            if done.returncode != 0:
                return results
            if (runner or config.get("runner.default")) == "aside":
                try:
                    outcome = json.loads(done.stdout)
                except json.JSONDecodeError:
                    results[-1]["error"] = "invalid_aside_response"
                    return results
                if not isinstance(outcome, dict) or not outcome.get("outcome"):
                    results[-1]["error"] = "unverified_aside_outcome"
                    return results
    seen = (_seen or set()) | {name}
    for follow in flow.get("then", []):
        if follow not in seen:
            results += run_workflow(follow, config, dry_run=dry_run, runner=runner, print_only=print_only,
                                    backend=backend, _seen=seen)
    return results


def schedule_lines(config: Config) -> list[str]:
    """Return crontab lines for scheduled workflows that have a run time set."""
    tz = config.get("timezone", "America/New_York")
    lines = [f"CRON_TZ={tz}"]
    for name, flow in load_workflows().items():
        trigger = flow.get("trigger", {})
        if trigger.get("type") != "schedule":
            continue
        cadence = config.get(f"schedule.{name}.cadence", trigger.get("cadence"))
        time = config.get(f"schedule.{name}.time")
        if not time:
            lines.append(f"# {name}: {cadence}, no time set in config.yaml yet")
            continue
        hour, minute = time.split(":")
        days = CRON_DAYS.get(cadence, "*")
        lines.append(f"{int(minute)} {int(hour)} * * {days} cd {ROOT} && python -m tools workflow run {name} --live")
    return lines
