---
name: choose-my-next-book
description: Notice stalled books and recommend one book to focus on, without reading pressure.
metadata:
  title: Choose My Next Book
  owner: librarian
---

# Choose My Next Book

Used by Librarian.

## Purpose

Notice stalled books and recommend one book to focus on, without reading pressure.

## When to Use

- Every Sunday.
- Kyra asks what to read next.

## Inputs

- Books database.
- Recent book memories.

## Process

1. Find books in progress that have not moved in about three weeks.
2. Recommend one book. Give one sentence of reason.
3. Do not list every stalled book. Do not set goals or targets.

## Output

One recommendation and one sentence of reason.

## Tools

- `python -m tools notion list books`
