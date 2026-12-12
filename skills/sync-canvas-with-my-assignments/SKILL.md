---
name: sync-canvas-with-my-assignments
description: "Keep the Notion Assignments database matched with Canvas without duplicates or changes to her planning fields. Use when Kyra asks to sync Canvas, update her assignments, or check what is due on Canvas."
metadata:
  title: Sync Canvas With My Assignments
  owner: registrar
---

# Sync Canvas With My Assignments

Used by Registrar.

## Purpose

Keep the Notion Assignments database matched with Canvas without duplicates or changes to Kyra's planning fields.

## When to Use

- Every morning before a briefing.

## Inputs

- Canvas assignments.
- Assignments database.

## Process

1. Run `python -m tools workflow run registrar`. Add `--live` to write.
2. The tool matches records by Canvas ID, then by course and name for syllabus imports.
3. It adds missing assignments, updates due dates and instructions, and marks removed ones Cancelled.
4. It never writes Status, Planned, Priority, or other planning fields.
5. It does not read grades, announcements, discussions, or notifications.
6. Review the report. Report records that need Kyra.

## Output

Created, updated, cancelled, and unchanged counts.

## Tools

- `tools/canvas/`
- `python -m tools workflow run registrar`
