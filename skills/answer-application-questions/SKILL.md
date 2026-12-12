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
2. Claude delegates each narrative answer to Codex. First read the employer's writing instructions. If original unaided writing is required, use an eligible answer supplied by Kyra or block. In a private scratch directory give Codex the exact prompt, word limit, relevant verified facts, and a few of Kyra's own approved writing samples. Exclude contact information and secrets. Use the signed-in Codex CLI: `codex exec --ephemeral --skip-git-repo-check --sandbox read-only -o statement.txt - < brief.txt`. Request only the answer, with a direct opening that captures the question, concrete details, and no exclamation points or em dashes. If Codex is unavailable, report the handoff failure.
3. Claude checks every claim, the word limit, and the employer's instructions. Send corrections back to Codex. Preserve the final wording through submission.
4. If a question needs a fact that no source gives, leave it out. The browser tool then marks the application Blocked with that field.
5. Leave voluntary demographic questions to the configured policy.
6. Save factual answers as strings. Mark every narrative answer, including single-line fields, as `{"<exact label>": {"statement": "<final text>"}}`. Before submission Applicant checks the final text of every custom free-text answer, including legacy plain strings. Store repeatable factual text under its exact field label in private runner context when needed. Verified facts and selection fields do not need a writing score. Keep briefs and answers outside Git.

## Output

A JSON answers file.

## Tools

- Context files
- `python -m tools notion list`
