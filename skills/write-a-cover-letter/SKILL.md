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

## Content Selection

Do not convert the user's resume into prose.

Select the two or three experiences most relevant to the
question. Do not attempt to demonstrate every relevant skill.

Do not include unsolicited disclaimers about qualifications
the user lacks.

Use technical details when they help explain the work,
not simply because they appear in the user's resume.

## Reasoning

Before drafting, determine:

1. What is the question actually asking?
2. What would Kyra genuinely find interesting about this role?
3. Which experiences naturally connect to that interest?
4. What information would Kyra leave out?

Answer the question directly instead of constructing a
comprehensive argument for the user's candidacy.

## Final Review

Reject and rewrite drafts that:

- Read like a resume converted into a paragraph.
- Artificially connect every experience to a job requirement.
- Insert generic lessons after accomplishments.
- Volunteer weaknesses the employer did not ask about.
- Use technical terminology merely to demonstrate expertise.
- Could plausibly have been written for any other CS student.

## Output

A cover letter PDF and its path.

## Tools

- `context/writing.md`
- `python -m tools notion list`
