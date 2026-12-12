---
name: add-an-opportunity-to-notion
description: "Add a verified opportunity to the Applications database without making a duplicate. Use when Kyra says to save, add, or track a job, internship, lab, program, scholarship, contest, or writing call."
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

- Role (`role`), Group (`group`: the employer, university, lab, or program), Type (`kind`: Employment, Lab, Program, Scholarship, Grant, Contest, or Publication), official link (`link`), `location`, `deadline`, `eligibility`, `instructions`, and `decision`.

## Process

1. Run `python -m tools notion list applications --where group="<group>"` to see existing records.
2. Add the record with `python -m tools notion add applications --json '{...}'`. The tool skips a record with the same official link, or the same Group and role.
3. Set `decision` to Apply, Review, or Skip. Leave `stage` and `status` blank. Applicant sets them.
4. Add a History line: `python -m tools notion history applications <page_id> "Added by Recruiter: <reason>"`.
5. In dry-run mode, run write commands without `--live` and report the plan.

## Output

One new record, or a note that it already exists.

## Tools

- `python -m tools notion add`
- `python -m tools notion history`
