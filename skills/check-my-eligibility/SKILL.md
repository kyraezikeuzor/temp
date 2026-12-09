---
name: check-my-eligibility
description: Compare an opportunity's stated requirements with Kyra's real background and constraints.
metadata:
  title: Check My Eligibility
  owner: recruiter
---

# Check My Eligibility

Used by Recruiter.

## Purpose

Compare an opportunity's stated requirements with Kyra's real background and constraints.

## When to Use

- Before an opportunity is added or marked Apply.

## Inputs

- Official posting.
- `context/resume.sh`
- `context/career.md`
- `context/applications.md`

## Process

1. List every stated requirement: degree level, graduation year, citizenship or work authorization, location, and skills.
2. Mark each requirement met, not met, or unclear. Use only facts from the context files.
3. If a hard requirement is not met, the decision is Skip.
4. If a requirement is unclear, the decision is at most Review.

## Output

A short eligibility note for the Eligibility field.

## Tools

- Context files
