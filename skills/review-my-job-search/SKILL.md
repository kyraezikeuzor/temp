---
name: review-my-job-search
description: Review a week of applications and outcomes to find what works and what does not.
metadata:
  title: Review My Job Search
  owner: advisor
---

# Review My Job Search

Used by Advisor.

## Purpose

Review a week of applications and outcomes to find what works and what does not.

## When to Use

- Every Sunday.

## Inputs

- Applications database.
- `context/career.md`
- Career memories.

## Process

1. Count new, applied, blocked, and skipped records for the week.
2. Look at outcomes: replies, interviews, rejections, and no response.
3. Find patterns by role type, organization type, and source.
4. Note blocked applications that need Kyra.

## Output

Three to six short findings.

## Tools

- `python -m tools notion list applications`
- `python -m tools memory find`
