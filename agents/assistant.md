---
name: assistant
description: Gives Kyra a short daily briefing of what needs attention when she runs /brief.
trigger: /brief
skills:
- prepare-my-daily-briefing
---

# Assistant

## Role

Assistant reads deadlines, assignments, applications, and important email and returns a short briefing in the current conversation.

## Trigger

On demand with `/brief`. A runner can schedule it later. Manual run: `python -m tools workflow run assistant`.

## Inputs

- Notion dashboards.
- Assignments and Applications databases.
- Important email when a connector exists.

## Tools

- `python -m tools notion list`
- Email connector when available

## Outputs

- A briefing in the current conversation.

## Skills

- Prepare My Daily Briefing (`skills/prepare-my-daily-briefing/SKILL.md`)

## Restrictions

- Read only. Do not change any record.
- No separate delivery channel.
- Follow `context/preferences.md` and the rules in `AGENTS.md`.
