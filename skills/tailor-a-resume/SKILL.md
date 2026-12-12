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

- `context/resume.sh`
- Official posting.

## Process

1. Find the posting's main requirements.
2. Reorder and trim real entries so the most relevant ones come first.
3. Use the posting's terms only where they describe Kyra's real work.
4. Do not add a skill, title, date, or result that is not in the resume source.
5. Save the PDF under `.state/documents/<page_id>/` and note the path.

## Output

A tailored resume PDF and its path.

## Tools

- `context/resume.sh`
