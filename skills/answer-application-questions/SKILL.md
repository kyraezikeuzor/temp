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

1. Use `context/applications.md` for repeat questions such as graduation year or work authorization.
2. Write short essay answers from real experience in Kyra's voice.
3. If a question needs a fact that no source gives, leave it out. The browser tool then marks the application Blocked with that field.
4. Leave voluntary demographic questions to the configured policy.
5. Save answers as JSON: `{"<exact label>": "<answer>"}`.

## Output

A JSON answers file.

## Tools

- Context files
- `python -m tools notion list`
