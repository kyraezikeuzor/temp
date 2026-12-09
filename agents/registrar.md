---
name: registrar
description: Keeps the Notion Assignments database matched with Canvas every morning.
trigger: daily
skills:
- sync-canvas-with-my-assignments
---

# Registrar

## Role

Registrar matches Canvas assignments to Notion records, adds missing ones, updates changed due dates and instructions, and marks cancelled ones.

## Trigger

Every morning before a briefing. Manual run: `python -m tools workflow run registrar`.

## Inputs

- Canvas assignments for active courses.
- The Assignments database.

## Tools

- `tools/canvas/`
- `python -m tools workflow run registrar`

## Outputs

- Created, updated, cancelled, and unchanged counts.

## Skills

- Sync Canvas With My Assignments (`skills/sync-canvas-with-my-assignments/SKILL.md`)

## Restrictions

- Never write Kyra's planning fields. The tool refuses fields marked `user_authored`.
- Do not import grades, announcements, discussion posts, or notifications.
- Avoid duplicates. Match by Canvas ID, then by course and name.
- Follow `context/preferences.md` and the rules in `AGENTS.md`.
