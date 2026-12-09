---
name: add-an-opportunity-to-notion
description: Add a verified opportunity to the Applications database without creating a duplicate.
metadata:
  title: Add an Opportunity to Notion
  owner: recruiter
---

# Add an Opportunity to Notion

Used by Recruiter.

## Purpose

Add a verified opportunity to the Applications database without creating a duplicate.

## When to Use

- After an opportunity is verified and evaluated.

## Inputs

- Role, organization, Type (Job, Internship, Lab, Research, Fellowship), official link, location, deadline, eligibility, instructions, decision.

## Process

1. Run `python -m tools notion list applications --where organization="<org>"` to see existing records.
2. Add the record with `python -m tools notion add applications --json '{...}'`. The tool skips a record with the same official link, or the same organization and role.
3. Set `status` to the decision: Apply, Review, or Skip.
4. Add a History line: `python -m tools notion history applications <page_id> "Added by Recruiter: <reason>"`.
5. In dry-run mode, run write commands without `--live` and report the plan.

## Output

One new record, or a note that it already exists.

## Tools

- `python -m tools notion add`
- `python -m tools notion history`
