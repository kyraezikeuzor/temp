---
name: tailor-a-resume
description: "Make a version of Kyra's resume that puts her most relevant true experience first for one opportunity. Use when Kyra asks to tailor, update, or adapt her resume for a role."
metadata:
  title: Tailor a Resume
  owner: applicant
---

# Tailor a Resume

Used by Applicant.

## Purpose

Make a version of Kyra's resume that puts the most relevant true experience first for one opportunity.

## When to Use

- Before an application is submitted.

## Inputs

- Kyra's resume: https://www.kyraezikeuzor.com/resume.pdf
- Official posting.

## Process

1. Find the posting's main requirements.
2. Download the resume from https://www.kyraezikeuzor.com/resume.pdf. If it already fits the posting, use it as is.
3. Otherwise, reorder and trim real entries so the most relevant ones come first.
4. Use the posting's terms only where they describe Kyra's real work.
5. Do not add a skill, title, date, or result that is not in the resume.
6. Save the PDF under `.state/documents/<page_id>/` and note the path.

## Output

A tailored resume PDF and its path.

## Tools

- `curl`
