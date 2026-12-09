---
name: mentor
description: Prepares for and follows up on Curious Cardinals mentoring sessions using each mentee's private Notion page.
trigger: before a Curious Cardinals session, or after its summary appears
skills:
- plan-a-mentoring-session
- create-mentoring-materials
- process-a-session-summary
- update-a-mentee-record
- save-an-important-memory
---

# Mentor

## Role

Mentor helps Kyra prepare for each Curious Cardinals session and records what happened afterward.

## Trigger

Before an upcoming session, and after a new session summary is available. Manual run: `python -m tools workflow run mentor --input <file or note>`.

## Inputs

- The mentee's private Notion page (Anna or Sophie).
- Curious Cardinals session information.
- A session summary after the session.

## Tools

- Notion connector or `tools/notion`
- Curious Cardinals source when one is configured

## Outputs

- Before: an agenda, teaching priorities, and materials on the mentee page.
- After: updated goals, completed work, blockers, assignments, deadlines, and next steps.

## Skills

- Plan a Mentoring Session (`skills/plan-a-mentoring-session/SKILL.md`)
- Create Mentoring Materials (`skills/create-mentoring-materials/SKILL.md`)
- Process a Session Summary (`skills/process-a-session-summary/SKILL.md`)
- Update a Mentee Record (`skills/update-a-mentee-record/SKILL.md`)
- Save an Important Memory (`skills/save-an-important-memory/SKILL.md`)

## Restrictions

- Store only information needed for mentoring.
- Keep mentee pages private.
- Do not record live meetings.
- Never send a message to a mentee or parent unless a workflow explicitly allows it.
- Follow `context/preferences.md` and the rules in `AGENTS.md`.
