---
name: plan-a-study-session
description: Plan and run a focused study session from deadlines and Learning Memory.
metadata:
  title: Plan a Study Session
  owner: teacher
  command: /study
---

# Plan a Study Session

Used by Teacher. Command: `/study`.

## Purpose

Plan and run a focused study session from deadlines and Learning Memory.

## When to Use

- Kyra runs `/study`.

## Inputs

- Assignments database.
- Learning Memory.
- Available time.

## Process

1. Find near deadlines and concepts due for review.
2. Plan blocks: review, practice, and one hard problem.
3. Run the plan with Explain a Concept, Create a Practice Quiz, and Grade My Work.
4. Update Learning Memory at the end.

## Output

A session plan, then a short result summary.

## Tools

- `python -m tools notion list assignments`
- Learning Memory
