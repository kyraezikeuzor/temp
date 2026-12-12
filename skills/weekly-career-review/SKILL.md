---
name: weekly-career-review
description: "Review a week of applications and outcomes, suggest a few next steps, and update Recruiter guidance when a pattern lasts. Use when Kyra asks how her job or internship search is going, or on the Sunday review."
metadata:
  title: Weekly Career Review
  owner: recruiter
---

# Weekly Career Review

Used by Recruiter on Sundays.

## Purpose

Review a week of applications and outcomes, recommend a few next steps, and update the Recruiter guidance in `context/career.md` when a pattern lasts.

## When to Use

- Every Sunday.
- Kyra asks how her search is going.

## Inputs

- Applications database, with History.
- `context/career.md`

## Process

1. Count new, applied, blocked, and skipped records for the week.
2. Look at outcomes: replies, interviews, rejections, and no response. Find patterns by role type, organization type, and source.
3. List blocked applications that need Kyra.
4. Recommend at most three actions for the coming week, each with one sentence of reason. Prefer actions that change results, such as a project that fills a common gap. Do not send outreach. Draft it only if Kyra asks.
5. Change the Recruiter Guidance section of `context/career.md` only when a pattern has held for several weeks or Kyra made a decision. Make one small change with the date and reason. Keep Kyra's own text.
6. Record a lasting career lesson or decision with Update a Record.

## Output

A short review in the conversation: findings, blocked items, and up to three actions. At most one dated guidance change.

## Tools

- `python -m tools notion list applications`
- `context/career.md`
