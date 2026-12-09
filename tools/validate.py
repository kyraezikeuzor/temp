"""Validate every skill, agent, and workflow. Exit code 1 when anything is wrong."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from .adapters import sync
from .config import ROOT
from .scheduling.jobs import JOBS
from .skillbook import AGENT_SECTIONS, SKILL_SECTIONS, load_agents, load_skills, sections

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SECRET_PATTERNS = [
    re.compile(r"secret_[A-Za-z0-9]{40,}"),          # Notion internal integration token
    re.compile(r"ntn_[A-Za-z0-9]{40,}"),             # Notion token
    re.compile(r"\b\d{4,5}~[A-Za-z0-9]{60,}\b"),     # Canvas token
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]


def _kebab(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def validate(root: Path = ROOT) -> list[str]:
    problems: list[str] = []
    skills = load_skills(root)
    slugs = {s.slug for s in skills}
    commands: dict[str, str] = {}

    for s in skills:
        where = f"skills/{s.slug}"
        if not s.meta:
            problems.append(f"{where}: SKILL.md missing or has no frontmatter")
            continue
        if not SLUG.match(s.slug):
            problems.append(f"{where}: directory must be kebab-case")
        if s.meta.get("name") != s.slug:
            problems.append(f"{where}: frontmatter name must equal the directory name")
        desc = s.meta.get("description") or ""
        if not (20 <= len(desc) <= 1024):
            problems.append(f"{where}: description must be 20 to 1024 characters")
        meta = s.meta.get("metadata") or {}
        title = meta.get("title")
        if not title:
            problems.append(f"{where}: metadata.title is required")
        elif _kebab(title) != s.slug:
            problems.append(f"{where}: slug should be the kebab-case form of {title!r}")
        if not meta.get("owner"):
            problems.append(f"{where}: metadata.owner is required (an agent slug or 'shared')")
        needed = SKILL_SECTIONS + (["Credits"] if s.source else [])
        missing = [h for h in needed if h not in sections(s.body)]
        if missing:
            problems.append(f"{where}: missing sections {missing}")
        if s.source:
            if not (s.path / "LICENSE").exists():
                problems.append(f"{where}: adapted skill needs its upstream LICENSE file")
            if not s.meta.get("license"):
                problems.append(f"{where}: adapted skill needs a license field")
        if s.command:
            if not re.match(r"^/[a-z]+$", s.command):
                problems.append(f"{where}: command must look like /word")
            if s.command in commands:
                problems.append(f"{where}: command {s.command} already used by {commands[s.command]}")
            commands[s.command] = s.slug

    agents = load_agents(root)
    for a in agents:
        where = f"agents/{a.slug}.md"
        for key in ("name", "description", "trigger", "skills"):
            if not a.meta.get(key):
                problems.append(f"{where}: frontmatter {key} is required")
        missing = [h for h in AGENT_SECTIONS if h not in sections(a.body)]
        if missing:
            problems.append(f"{where}: missing sections {missing}")
        for slug in a.skills:
            if slug not in slugs:
                problems.append(f"{where}: unknown skill {slug}")
            else:
                owner = next(s for s in skills if s.slug == slug).meta.get("metadata", {}).get("owner")
                if owner not in (a.slug, "shared"):
                    problems.append(f"{where}: skill {slug} is owned by {owner}")

    agent_slugs = {a.slug for a in agents}
    for path in sorted((root / "workflows").glob("*.yaml")):
        where = f"workflows/{path.name}"
        flow = yaml.safe_load(path.read_text()) or {}
        if flow.get("agent") not in agent_slugs:
            problems.append(f"{where}: agent must be one of {sorted(agent_slugs)}")
        if (flow.get("trigger") or {}).get("type") not in ("schedule", "event", "on_demand"):
            problems.append(f"{where}: trigger.type must be schedule, event, or on_demand")
        for step in flow.get("steps") or []:
            if "job" in step and step["job"] not in JOBS:
                problems.append(f"{where}: unknown job {step['job']}")
            if "agent" in step and (step["agent"] not in agent_slugs or not step.get("task")):
                problems.append(f"{where}: agent steps need a known agent and a task")
    for a in agents:
        if not (root / "workflows" / f"{a.slug}.yaml").exists():
            problems.append(f"agents/{a.slug}.md: no workflow file, so it cannot run manually")

    for note in sync(root, check=True):
        problems.append(f"adapters out of date ({note}); run python -m tools sync-adapters")

    for path in root.rglob("*"):
        if ".git" in path.parts or path.is_symlink() or not path.is_file() or path.suffix in (".png", ".pyc"):
            continue
        if path.name in ("config.yaml", ".env") or "/.state/" in str(path):
            continue
        text = path.read_text(errors="ignore")
        if any(p.search(text) for p in SECRET_PATTERNS):
            problems.append(f"{path.relative_to(root)}: looks like it contains a secret")
    return problems
