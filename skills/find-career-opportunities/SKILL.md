---
name: find-career-opportunities
description: Search official employer, university, lab, nonprofit, and research sources for open roles that fit Kyra's career context.
metadata:
  title: Find Career Opportunities
  owner: recruiter
---

# Find Career Opportunities

Used by Recruiter.

## Purpose

Search official employer, university, lab, nonprofit, and research sources for open roles that fit Kyra's career context.

## When to Use

- Every weekday morning.
- Kyra asks for new opportunities.

## Inputs

- `context/career.md`
- `context/resume.sh`
- Recruiter guidance from Advisor in `context/career.md`.
- Existing Applications records.

## Process

1. Read the career context. Note role types, fields, locations, and constraints.
2. Search official sources first: careers pages, university job boards, lab pages, and program pages. Use job boards only to find leads.
3. For each lead, open the official posting. Skip the lead if no official source exists.
4. Run Check My Eligibility and Evaluate an Opportunity.
5. Run Add an Opportunity to Notion for each verified result.
6. Stop after about ten strong results. Quality is more important than volume.

## Output

New verified records in Applications, each with one decision: Apply, Review, or Skip.

## Tools

- Web search
- `python -m tools notion list applications`
