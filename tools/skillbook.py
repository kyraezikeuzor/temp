"""Read canonical skills and agents. Used by the adapter sync and the validator."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .config import ROOT

SKILL_SECTIONS = ["Purpose", "When to Use", "Inputs", "Process", "Output", "Tools"]
AGENT_SECTIONS = ["Role", "Trigger", "Inputs", "Tools", "Outputs", "Skills", "Restrictions"]


def split_frontmatter(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return {}, text
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def sections(body: str) -> list[str]:
    return [h.strip() for h in re.findall(r"^## (.+)$", body, re.M)]


@dataclass
class Skill:
    slug: str
    path: Path
    meta: dict
    body: str

    @property
    def title(self) -> str:
        return (self.meta.get("metadata") or {}).get("title", self.slug)

    @property
    def command(self) -> str | None:
        return (self.meta.get("metadata") or {}).get("command")

    @property
    def source(self) -> str | None:
        return (self.meta.get("metadata") or {}).get("source")


@dataclass
class Agent:
    slug: str
    path: Path
    meta: dict
    body: str
    skills: list[str] = field(default_factory=list)


def load_skills(root: Path = ROOT) -> list[Skill]:
    out = []
    for d in sorted((root / "skills").iterdir()):
        if d.is_dir() and (d / "SKILL.md").exists():
            meta, body = split_frontmatter((d / "SKILL.md").read_text())
            out.append(Skill(d.name, d, meta, body))
        elif d.is_dir():
            out.append(Skill(d.name, d, {}, ""))
    return out


def load_agents(root: Path = ROOT) -> list[Agent]:
    out = []
    for p in sorted((root / "agents").glob("*.md")):
        meta, body = split_frontmatter(p.read_text())
        out.append(Agent(p.stem, p, meta, body, list(meta.get("skills") or [])))
    return out
