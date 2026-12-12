---
name: answer-application-questions
description: Write truthful answers to custom application questions from context files and memories.
metadata:
  title: Answer Application Questions
  owner: applicant
---

# Answer Application Questions

Used by Applicant.

## Purpose

Write truthful answers to custom application questions from context files and memories.

## When to Use

- A form has custom questions.

## Inputs

- The questions as they appear on the form.
- Context files.
- Relevant memories.

## Process

1. Use `context/applications.md` for repeat questions such as graduation year or work authorization.
2. For each question that needs original writing, run Write Like Me (`skills/write-like-me/SKILL.md`). If it needs a fact or opinion that no record gives, collect a short interview question for Kyra instead of an answer.
3. If a question needs a fact that no source gives, leave it out. The browser tool then marks the application Blocked with that field.
4. Leave voluntary demographic questions to the configured policy.
5. Save answers as JSON: `{"<exact label>": "<answer>"}`.

## Output

A JSON answers file.

## Tools

- Context files
- `python -m tools memory find`
