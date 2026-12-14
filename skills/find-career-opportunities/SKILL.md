---
name: find-career-opportunities
description: "Search official sources for open roles, labs, and programs, and for literary magazines and contests that fit Kyra's writing. Use when Kyra asks to find internships, jobs, research positions, programs, or places to submit her writing."
metadata:
  title: Find Career Opportunities
  owner: recruiter
---

# Find Career Opportunities

Used by Recruiter.

## Purpose

Search official employer, university, lab, nonprofit, and research sources for open roles that fit Kyra's career context. Also search literary magazines and writing contests that fit her writing.

## When to Use

- Every weekday morning.
- Kyra asks for new opportunities.

## Inputs

- `context/career.md`
- Kyra's resume: https://www.kyraezikeuzor.com/resume.pdf
- Recruiter Guidance in `context/career.md`.
- `context/writing.md`, for writing venues.
- Existing Applications records.

## Process

1. Read the career context. Note role types, fields, locations, and constraints.
2. Search official sources first: careers pages, university job boards, lab pages, and program pages. Use job boards only to find leads.
3. For writing, search magazine and contest pages for open calls that fit the genres and themes in `context/writing.md`. Add them with Type Publication or Contest.
4. For each lead, open the official posting. Skip the lead if no official source exists.
5. Run Evaluate an Opportunity.
6. Run Add an Opportunity to Notion for each verified result.
7. Stop after about ten strong results. Quality is more important than volume.

## Output

New verified records in Applications, each with one decision: Apply, Review, or Skip.

## Tools

- Web search
- `python -m tools notion list applications`
