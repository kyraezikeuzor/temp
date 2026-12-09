---
name: record-an-application
description: Save the outcome of an application run in the record's History field and set its Status.
metadata:
  title: Record an Application
  owner: applicant
---

# Record an Application

Used by Applicant.

## Purpose

Save the outcome of an application run in the record's History field and set its Status.

## When to Use

- After every Applicant run.

## Inputs

- Applications record.
- Run result from `python -m tools apply`.

## Process

1. `python -m tools apply` records the result. Use this skill to add facts that the tool cannot see, such as a confirmation email number.
2. Add one line with `python -m tools notion history applications <page_id> "<fact>"`.
3. Set Stage to Submitted (with Status Active) only after a confirmed submission, or set Stage to Blocked. Use `python -m tools notion set applications <page_id> --json '{"stage": "Blocked"}'`.
4. Do not write a separate activity log.
5. In dry-run mode, run write commands without `--live` and report the plan.

## Output

An up-to-date History field and Status.

## Tools

- `python -m tools notion history`
- `python -m tools notion set`
