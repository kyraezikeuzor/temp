---
name: write-a-cover-letter
description: Write a short, specific cover letter in Kyra's voice that uses only true experience.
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
- `context/resume.sh`
- `context/writing.md`
- Relevant memories from Find Relevant Memories.

## Process

1. Read the posting and pick two or three real experiences that fit it.
2. Write at most one page with Write Like Me (`skills/write-like-me/SKILL.md`).
3. Name the organization and role correctly. Do not invent a connection or a motive.
4. Save the PDF under `.state/documents/<page_id>/`.

## Output

A cover letter PDF and its path.

## Tools

- `context/writing.md`
- `python -m tools memory find`
