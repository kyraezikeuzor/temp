"""Phase 1: structure, adapters, metadata, and secrets."""

import os

from tools.adapters import sync
from tools.config import ROOT
from tools.skillbook import load_agents, load_skills
from tools.validate import validate


def test_validator_passes():
    assert validate() == []


def test_adapters_are_current():
    assert sync(check=True) == []


def test_claude_and_codex_see_the_same_canonical_skills():
    for skill in load_skills():
        canonical = (ROOT / "skills" / skill.slug / "SKILL.md").resolve()
        for base in (".claude/skills", ".agents/skills"):
            link = ROOT / base / skill.slug
            assert link.is_symlink(), f"{link} must be a link, not a copy"
            assert (link / "SKILL.md").resolve() == canonical


def test_every_agent_has_a_workflow_and_wrapper():
    for agent in load_agents():
        assert (ROOT / "workflows" / f"{agent.slug}.yaml").exists()
        wrapper = (ROOT / ".claude/agents" / f"{agent.slug}.md").read_text()
        assert f"agents/{agent.slug}.md" in wrapper


def test_spec_skill_count_and_commands():
    skills = load_skills()
    assert len(skills) == 57
    commands = {s.command for s in skills if s.command}
    assert commands == {"/brief", "/study", "/learn", "/notes", "/read", "/remember"}


def test_adapted_skills_keep_licenses():
    agentation = (ROOT / "skills/collect-visual-feedback/LICENSE").read_text()
    assert "PolyForm Shield License 1.0.0" in agentation
    for slug in ("plan-my-project", "explain-technical-ideas", "ask-codex", "use-better-ui", "add-animations"):
        assert "MIT License" in (ROOT / "skills" / slug / "LICENSE").read_text()


def test_no_real_config_or_env_is_tracked():
    ignored = (ROOT / ".gitignore").read_text()
    assert "config.yaml" in ignored and ".env" in ignored


def test_no_memories_folder():
    assert not (ROOT / "memories").exists()
