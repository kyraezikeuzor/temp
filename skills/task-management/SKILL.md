---
name: task-management
description: "Capture, update, prioritize, and complete actionable commitments in Notion Tasks. Use when Kyra asks to add a task, states a concrete commitment, reports completion or a changed plan, asks what needs attention, or plans her week."
metadata:
  title: Task Management
  owner: shared
---

# Task Management

## Purpose

Maintain one authoritative task list in Notion to reduce mental load across all AI runners.

## When to Use

- Capture clearly stated commitments and explicit task requests.
- Update an existing task when a deadline, plan, or completion changes.
- Review what needs attention today or this week.
- Do not create tasks from brainstorming, speculative plans, vague goals, or everyday chores.

## Inputs

- Current conversation or explicit user request.
- Notion Tasks, related Projects, and existing Assignments or Applications when relevant.
- Confirmed dates only; never invent a deadline.

## Process

1. Read only relevant Notion records. Match existing tasks, including archived rows, before creating; avoid duplicating items from Assignments or Applications.
2. Write a concise verb-led title with a concrete outcome. Use Inbox for commitments awaiting planning, Active for committed work, Archive only for confirmed completion/cancellation. Set Due to a real date-only deadline or agreed target. Type is Academic, Career, Nonprofit, Creative, Technology, or Business; set Project only for a verified existing project. State is calculated, never writable.
3. Keep useful context or links on the task page if the connector supports it. Avoid copying unnecessary/private conversation details. Update the existing task instead of duplicating it. Ask if a match is ambiguous.
4. Preview CLI writes first; use live operations only when authorized by Kyra and the enclosing workflow's execution policy. Read-only agents stay read-only. Never perform the task or send external messages merely because it was captured.
5. For a weekly review, read overdue and upcoming Tasks, Assignments, and relevant Projects/Applications. Suggest a manageable set of outcomes. Only assign or change deadlines with Kyra's agreement.

## Output

Briefly report the actual task changes or list the highest-priority tasks. If access is unavailable, say so. Do not claim a task was saved unless Notion confirms the write.

## Tools

- `temp tasks list` or `temp tasks list --all`
- `temp tasks week`
- `temp tasks add "<title>" [--type <Type>] [--due YYYY-MM-DD] [--live]`
- `temp tasks update <id> [--due YYYY-MM-DD] [--status Active] [--live]`
- `temp tasks complete <id> [--live]`
- Connected Notion tools, if available, for richer page context and project relations.

Use deterministic operations for simple CRUD, not an AI-run workflow. The private environment variable NOTION_TASKS_DB identifies the database. Its ID, token, and task contents must never be committed.
