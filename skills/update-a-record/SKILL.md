---
name: update-a-record
description: "Add a lasting outcome, decision, or lesson to the Notion record or context file it belongs to. Use when Kyra says remember this, save this, log this, or shares news like an acceptance, award, or decision."
metadata:
  title: Update a Record
  owner: shared
---

# Update a Record

Shared skill.

## Purpose

Add a lasting outcome, decision, or lesson to the record it belongs to. Context lives on the records Kyra already uses, not in a separate memory store.

## When to Use

- Something important happens: finished work, a milestone, a decision, a lesson, a career step, or academic progress.
- Kyra asks for it.

## Inputs

- What happened, when, and why it matters.

## Process

1. Check that it qualifies. It must help a future agent understand Kyra, advise her, or describe her experience. Routine agent actions do not qualify.
2. Find where it belongs:
   - An application, book, media item, resource, or assignment: that row's History field.
   - A course concept: use Update My Reviews instead.
   - A project, position, or meeting: that project's Notion page.
   - A lasting career strategy, preference, or point about Kyra's writing voice: `context/career.md`, `context/preferences.md`, or `context/writing.md`.
3. Find the row with `python -m tools notion list <db> --where field=value`. If no record fits, say so. Do not create a catch-all record.
4. Write one short dated line:
   - On a row: `python -m tools notion history <db> <page_id> "line" --live`.
   - On a project page: add the line at the end with the Notion connector. Do not rewrite earlier content.
   - In a context file: add one dated line under the right heading. Do not rewrite Kyra's text.
5. If the line corrects an earlier one, say what it corrects. Do not add a near duplicate.
6. In dry-run mode, leave out `--live` and report the plan.

## Output

One dated line on the right record or context file, or a short note that nothing fit.

## Tools

- `python -m tools notion list`
- `python -m tools notion history`
- Notion connector
