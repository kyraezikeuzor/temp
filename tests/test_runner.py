import pytest

from tools.errors import ConfigError
from tools.scheduling.runner import load_workflows, run_workflow, schedule_lines


def test_every_scheduled_workflow_can_run_manually():
    for name, flow in load_workflows().items():
        assert flow["manual"].startswith(f"python -m tools workflow run {name}")


def test_recruiter_chains_to_applicant(config, notion, seed):
    seed("applications", {"role": "Intern", "group": "Acme", "status": "Inbox"})
    seed("applications", {"role": "Analyst", "group": "Acme", "status": "Inbox", "stage": "Submitted"})
    seed("applications", {"role": "Fellow", "group": "Acme", "status": "Inbox", "decision": "Skip"})
    seed("applications", {"role": "Engineer", "group": "Acme", "status": "Archive"})
    results = run_workflow("recruiter", config, dry_run=True, print_only=True, backend=notion)
    steps = [r["step"] for r in results]
    assert steps == ["agent:recruiter", "apply_queue", "agent:applicant"]
    assert [q["role"] for q in results[1]["report"]["queue"]] == ["Intern"]
    assert "DRY RUN" in results[2]["prompt"]


def test_organizer_workflow_dry_run_writes_nothing(config, notion, seed, monkeypatch):
    import tools.media.books as books
    monkeypatch.setattr(books, "lookup_book", lambda title, author=None: None)
    seed("books", {"title": "Kindred"})
    results = run_workflow("organizer", config, dry_run=True, print_only=True, backend=notion)
    assert notion.writes == []
    assert results[0]["step"] == "organizer_pass"


def test_notetaker_needs_input(config):
    with pytest.raises(ConfigError):
        run_workflow("notetaker", config, dry_run=True, print_only=True)


def test_schedule_has_no_hardcoded_times(config):
    lines = schedule_lines(config)
    assert lines[0] == "CRON_TZ=America/New_York"
    assert all(line.startswith("#") for line in lines[1:])


def test_schedule_uses_configured_time(config):
    config.data["schedule"]["recruiter"]["time"] = "07:15"
    line = next(l for l in schedule_lines(config) if "recruiter" in l and not l.startswith("#"))
    assert line.startswith("15 7 * * 1-5 ")
