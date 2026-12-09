---
name: update-my-learning-memory
description: Record weak concepts, mistakes, mastery, helpful explanation styles, and the next review date.
metadata:
  title: Update My Learning Memory
  owner: teacher
---

# Update My Learning Memory

Used by Teacher.

## Purpose

Record weak concepts, mistakes, mastery, helpful explanation styles, and the next review date.

## When to Use

- After practice, grading, or an explanation.

## Inputs

- Concept, course, and the result.

## Process

1. Find the concept's record. Create one if none exists, with `python -m tools notion add learning_memory --json '{...}'`.
2. Set State to Weak, Learning, or Mastered from the evidence.
3. Add a dated History line with the result.
4. Set Next Review: two days for Weak, one week for Learning, one month for Mastered.
5. In dry-run mode, run write commands without `--live` and report the plan.

## Output

An updated Learning Memory record.

## Tools

- `python -m tools notion add`
- `python -m tools notion history`
