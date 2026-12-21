"""Task management tests using the existing in-memory Notion backend."""
import argparse
import contextlib
import io
import unittest
from datetime import date
from unittest.mock import patch

from tests.fakes import FakeNotion
from tools.config import Config
from tools.notion.connect import schema_for
from tools.notion.records import Table, WritePlan
from tools.tasks import add_task, change_task, due_date, list_tasks, main, task_config


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.config = task_config(Config({"dry_run_by_default": False}))
        self.schema = schema_for(self.config, "tasks")
        self.backend = FakeNotion()

    def table(self, dry_run=False):
        return Table(self.backend, self.schema, "tasks", WritePlan(dry_run=dry_run))

    def test_add_and_dedupe_even_archived(self):
        table = self.table()
        add_task(table, "Review report", due="2026-12-21", kind="Technology")
        row = table.all()[0]
        self.assertEqual(row.get("status"), "Active")
        change_task(table, row.id, {"status": "Archive"})
        add_task(table, "review REPORT")
        self.assertEqual(len(table.all()), 1)
        self.assertEqual(table.all()[0].get("status"), "Archive")

    def test_inbox_and_updates(self):
        table = self.table()
        add_task(table, "Send proposal")
        row = table.all()[0]
        self.assertEqual(row.get("status"), "Inbox")
        self.assertIsNone(row.get("due"))
        change_task(table, row.id, {"due": "2026-12-24", "status": "Active"})
        self.assertEqual(row.get("due"), "2026-12-24")
        change_task(table, row.id, {"due": None})
        self.assertIsNone(self.table().all()[0].get("due"))

    def test_week_includes_overdue_and_excludes_archive_and_undated(self):
        table = self.table()
        for title, due in [("Overdue", "2026-12-19"), ("Next week", "2026-12-27"),
                           ("Later", "2026-12-28"), ("Undated", None), ("Finished", "2026-12-20")]:
            add_task(table, title, due=due)
        finished = next(r for r in table.all() if r.get("title") == "Finished")
        change_task(table, finished.id, {"status": "Archive"})
        self.assertEqual([r["title"] for r in list_tasks(table, today=date(2026,12,20), week=True)],
                         ["Overdue", "Next week"])

    def test_cli_defaults_to_preview_when_config_defaults_live(self):
        with patch("tools.tasks.Config.load", return_value=self.config), patch(
            "tools.tasks.open_table",
            side_effect=lambda config, name, plan: Table(self.backend, self.schema, "tasks", plan),
        ), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["add", "A task"]), 0)
            self.assertEqual(self.backend.writes, [])
            self.assertEqual(main(["add", "A task", "--live"]), 0)
            self.assertEqual(len(self.backend.writes), 1)
            row = self.table().all()[0]
            self.assertEqual(main(["complete", row.id]), 0)
            self.assertEqual(self.table().all()[0].get("status"), "Inbox")
            self.assertEqual(main(["complete", row.id, "--live"]), 0)
            self.assertEqual(self.table().all()[0].get("status"), "Archive")

    def test_invalid_date_and_duplicate_rename(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            due_date("next week")
        table = self.table()
        add_task(table, "First")
        add_task(table, "Second")
        row = next(r for r in table.all() if r.get("title") == "Second")
        from tools.errors import PersonalAIError
        with self.assertRaises(PersonalAIError):
            change_task(table, row.id, {"title": "FIRST"})


if __name__ == "__main__":
    unittest.main()
