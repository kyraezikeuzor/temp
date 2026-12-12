---
name: update-my-reviews
description: "Record weak concepts, mistakes, mastery, what helps, and the next review date in Reviews. Use after any practice, grading, or explanation, or when Kyra says she is weak on or has mastered a topic."
metadata:
  title: Update My Reviews
  owner: teacher
---

# Update My Reviews

Used by Teacher.

## Purpose

Record weak concepts, mistakes, mastery, helpful explanation styles, and the next review date in the Reviews database.

## When to Use

- After practice, grading, or an explanation.

## Inputs

- Concept, course, and the result.

## Process

1. Find the course's page ID in the Courses database.
2. Find the concept's row in Reviews. Create one if none exists, with `python -m tools notion add reviews --json '{"concept": ..., "course": ["<course page id>"]}'`.
3. Set State to Weak, Learning, or Mastered from the evidence.
4. If the concept came from an assignment, lecture, or note, set Source to its link.
5. Add a dated History line with the result.
6. Set Next Review: two days for Weak, one week for Learning, one month for Mastered.
7. In dry-run mode, run write commands without `--live` and report the plan.

## Output

An updated Reviews row.

## Tools

- `python -m tools notion list`
- `python -m tools notion add`
- `python -m tools notion fill`
- `python -m tools notion history`
