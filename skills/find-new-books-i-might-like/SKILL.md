---
name: find-new-books-i-might-like
description: Find a few new releases that clearly connect to the books Kyra reads and rates well.
metadata:
  title: Find New Books I Might Like
  owner: librarian
---

# Find New Books I Might Like

Used by Librarian.

## Purpose

Find a few new releases that clearly connect to the books Kyra reads and rates well.

## When to Use

- Every Sunday.

## Inputs

- Books database.

## Process

1. Find authors and topics that Kyra finished or rated well.
2. Search for new and upcoming releases from those authors and topics.
3. Suggest at most three. Skip books already in the database.
4. Do not add them to Notion unless Kyra asks.

## Output

Up to three suggestions with one line each.

## Tools

- Web search
- `python -m tools media book`
