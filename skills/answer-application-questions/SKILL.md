---
name: answer-application-questions
description: "Write truthful answers to an application's custom questions from her context files and past records. Use when Kyra asks for help answering application, essay, or short-answer questions."
metadata:
  title: Answer Application Questions
  owner: applicant
---

# Answer Application Questions

Used by Applicant.

## Purpose

Write truthful answers to custom application questions from context files and related records.

## When to Use

- A form has custom questions.

## Inputs

- The questions as they appear on the form.
- Context files.
- Related records from Find Related Records.

## Process

1. Read the exact question and understand the company, position, and constraints.
2. Retrieve verified facts from career context, resume, and related records; choose the most relevant experiences.
3. Actively load `skills/write-like-me/SKILL.md`, `context/writing.md`, and relevant approved private samples when accessible. This skill selects what to say; Write Like Me determines how to say it.
4. Draft, compare with approved samples, and revise unnatural phrasing or unnecessary content. If private voice context is unavailable, report that limitation.
5. Verify every claim, length limit, and application instruction. Preserve approved final wording. If original unaided writing is required, use Kyra-supplied eligible text or block.
6. Leave unsupported facts out or block when required. Apply the configured demographic policy. Keep briefs and answers outside Git. Save factual answers as strings and narrative answers as `{"<exact label>": {"statement": "<final text>"}}`.

## Output

A JSON answers file.

## Tools

- Context files
- `python -m tools notion list`
