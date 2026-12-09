---
name: add-a-book-cover
description: Find the correct cover image for a book in the Books database and set it when the cover is blank.
metadata:
  title: Add a Book Cover
  owner: cleaner
---

# Add a Book Cover

Used by Cleaner.

## Purpose

Find the correct cover image for a book in the Books database and set it when the cover is blank.

## When to Use

- A Books record has no cover.
- Cleaner reports a book under needs_agent.

## Inputs

- Books record: page ID, title, author.

## Process

1. Read the record. If it already has a cover, stop.
2. Run `python -m tools media book "<title>" --author "<author>"`.
3. If the result is empty, search the publisher's page or Apple Books for the same title and author. Use an image only when title and author both match.
4. Set the cover with `python -m tools notion fill books <page_id> --json '{"cover": "<image url>"}'`.
5. In dry-run mode, run write commands without `--live` and report the plan.
6. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

The cover is set, or the run summary gives the skip reason.

## Tools

- `tools/media/books.py`
- `python -m tools notion fill`
