---
name: check-an-application-deadline
description: Confirm an application's deadline on the official page and correct it only when the official page clearly differs.
metadata:
  title: Check an Application Deadline
  owner: cleaner
---

# Check an Application Deadline

Used by Cleaner.

## Purpose

Confirm an application's deadline on the official page and correct it only when the official page clearly differs.

## When to Use

- A deadline has passed while Decision is Apply or Review and Stage is blank.
- A deadline is blank or looks wrong.

## Inputs

- Applications record: page ID, official link, deadline, status.

## Process

1. Open the official page and find the deadline.
2. If the deadline is blank, fill it with `python -m tools notion fill applications <page_id> --json '{"deadline": "YYYY-MM-DD"}'`.
3. If the official page shows a different date, pass `--broken deadline`, then add a History line with `python -m tools notion history applications <page_id> "Deadline corrected from <old> to <new> per official page"`.
4. If the opportunity is closed, add a History line that says so. Leave Decision, Stage, and Status for Kyra or Recruiter.
5. In dry-run mode, run write commands without `--live` and report the plan.
6. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

A confirmed deadline, and a History line for every correction.

## Tools

- `python -m tools notion fill`
- `python -m tools notion history`
