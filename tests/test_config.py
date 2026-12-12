import pytest

from tools.config import Config
from tools.errors import ConfigError, MissingSecret


def test_secret_comes_from_environment(monkeypatch):
    monkeypatch.setenv("SOME_TOKEN", "abc")
    assert Config.secret("SOME_TOKEN") == "abc"


def test_missing_secret_is_structured(monkeypatch):
    monkeypatch.delenv("SOME_TOKEN", raising=False)
    with pytest.raises(MissingSecret) as err:
        Config.secret("SOME_TOKEN")
    assert err.value.to_dict()["code"] == "missing_secret"


def test_example_config_is_dry_run_and_live_submission_off(config):
    assert config.dry_run_default() is True
    assert config.get("applicant.live_submission_enabled") is False
    assert config.get("applicant.demographic_questions") is None
    assert config.get("timezone") == "America/New_York"


def test_require_raises(config):
    with pytest.raises(ConfigError):
        config.require("canvas.course_ids")


def test_share_is_never_writable_by_agents(config):
    databases = config.get("notion.databases")
    shared = [name for name, db in databases.items() if "share" in db["fields"]]
    assert shared, "expected at least one database with a Share column"
    for name in shared:
        assert databases[name]["fields"]["share"].get("user_authored") is True, name
