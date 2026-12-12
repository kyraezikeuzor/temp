---
name: plan-a-study-session
description: Plan and run a focused study session from deadlines and Reviews.
metadata:
  title: Plan a Study Session
  owner: teacher
  command: /study
---

# Plan a Study Session

Used by Teacher. Command: `/study`.

## Purpose

Plan and run a focused study session from deadlines and Reviews.

## When to Use

- Kyra runs `/study`.

## Inputs

- Assignments database.
- Reviews.
- Available time.

## Process

1. Find near deadlines and concepts due for review.
2. Plan blocks: review, practice, and one hard problem.
3. Run the plan with Explain a Concept, Create a Practice Quiz, and Grade My Work.
4. Update Reviews at the end.

## Output

A session plan, then a short result summary.

## Tools

- `python -m tools notion list assignments`
- Reviews
