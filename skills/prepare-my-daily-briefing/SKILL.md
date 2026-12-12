---
name: prepare-my-daily-briefing
description: "Give Kyra a short overview of what needs attention today, from deadlines, assignments, applications, and important email. Use when Kyra asks what is on today, what she should do, what is due, or for a briefing."
metadata:
  title: Prepare My Daily Briefing
  owner: assistant
---

# Prepare My Daily Briefing

Used by Assistant.

## Purpose

Give Kyra a short overview of what needs attention today: deadlines, assignments, applications, and important email.

## When to Use

- Kyra asks for it.
- A runner schedules a briefing.

## Inputs

- Notion dashboards.
- Assignments database.
- Applications database.
- Important email, when an email connector is available.

## Process

1. Read assignments due in the next seven days and anything overdue.
2. Read applications with deadlines in the next fourteen days and every Blocked application.
3. Read important email when a connector is available. Skip it when not.
4. Group the result: Today, This Week, Needs You.
5. Keep it under about fifteen lines. Do not repeat items.

## Output

A short briefing in the current conversation.

## Tools

- `python -m tools notion list`
- Email connector when available
