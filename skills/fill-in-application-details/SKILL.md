---
name: fill-in-application-details
description: Fill blank Applications fields, such as Group, location, deadline, eligibility, and instructions, from the official posting.
metadata:
  title: Fill In Application Details
  owner: cleaner
---

# Fill In Application Details

Used by Cleaner.

## Purpose

Fill blank Applications fields, such as Group, location, deadline, eligibility, and instructions, from the official posting.

## When to Use

- An Applications record has blank fields.
- Cleaner reports blank application fields.

## Inputs

- Applications record: page ID, official link, existing fields.

## Process

1. Open the official link. Use the employer, university, or lab page as the evidence.
2. Fill only blank fields with `python -m tools notion fill applications <page_id> --json '{...}'`.
3. Never change Decision, Stage, Status, Description, or History in this skill.
4. If the official link is missing or no longer works, report the record. Do not use a job board as the final source.
5. In dry-run mode, run write commands without `--live` and report the plan.
6. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

Blank fields are filled with values from the official source.

## Tools

- `python -m tools notion fill`
- A web browser or fetch tool
