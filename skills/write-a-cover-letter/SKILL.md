---
name: write-a-cover-letter
description: "Write a short, specific cover letter in Kyra's voice using only true experience. Use when Kyra asks for a cover letter or a statement of interest for a role."
metadata:
  title: Write a Cover Letter
  owner: applicant
---

# Write a Cover Letter

Used by Applicant.

## Purpose

Write a short, specific cover letter in Kyra's voice that uses only true experience.

## When to Use

- The posting asks for or accepts a cover letter.

## Inputs

- Official posting.
- Kyra's resume: https://www.kyraezikeuzor.com/resume.pdf
- `context/writing.md`
- Related records from Find Related Records.

## Process

1. Read the posting and pick two or three real experiences that fit it.
2. Write at most one page in Kyra's voice from `context/writing.md`.
3. Name the organization and role correctly. Do not invent a connection or a motive.
4. Save the PDF under `.state/documents/<page_id>/`.

## Output

A cover letter PDF and its path.

## Tools

- `context/writing.md`
- `python -m tools notion list`
