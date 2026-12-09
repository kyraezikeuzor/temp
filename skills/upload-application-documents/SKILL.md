---
name: upload-application-documents
description: Attach the tailored resume and cover letter to the correct upload fields on an application form.
metadata:
  title: Upload Application Documents
  owner: applicant
---

# Upload Application Documents

Used by Applicant.

## Purpose

Attach the tailored resume and cover letter to the correct upload fields on an application form.

## When to Use

- During form filling.

## Inputs

- Resume and cover letter paths.

## Process

1. Pass the paths to `python -m tools apply` with `--resume` and `--cover-letter`.
2. The tool matches upload fields by label. A required upload with no file blocks the application.
3. Check the filled screenshot to confirm the right file is in each field.

## Output

Documents attached, or a Blocked state.

## Tools

- `python -m tools apply`
