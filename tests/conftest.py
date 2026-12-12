import pytest

from tests.fakes import FakeNotion
from tools.config import ROOT, Config
from tools.notion.connect import open_table, schema_for
from tools.notion.records import WritePlan

DB_ENV = {
    "NOTION_TOKEN": "test-token",
    "NOTION_BOOKS_DB": "db-books",
    "NOTION_MEDIA_DB": "db-media",
    "NOTION_RESOURCES_DB": "db-resources",
    "NOTION_APPLICATIONS_DB": "db-applications",
    "NOTION_ASSIGNMENTS_DB": "db-assignments",
    "NOTION_PROJECTS_DB": "db-projects",
    "NOTION_WRITING_DB": "db-writing",
    "NOTION_REVIEWS_DB": "db-reviews",
}


@pytest.fixture
def config(monkeypatch):
    for key, value in DB_ENV.items():
        monkeypatch.setenv(key, value)
    monkeypatch.delenv("TMDB_API_KEY", raising=False)
    return Config.load(ROOT / "config.example.yaml")


@pytest.fixture
def notion():
    return FakeNotion()


@pytest.fixture
def table(config, notion):
    """table("books", dry_run=False) -> Table on the fake backend."""
    def make(name, dry_run=False):
        return open_table(config, name, WritePlan(dry_run=dry_run), notion)
    return make


@pytest.fixture
def seed(config, notion):
    def make(name, values, icon=None):
        schema = schema_for(config, name)
        return notion.seed(DB_ENV[schema.id_env], schema, values, icon)
    return make
