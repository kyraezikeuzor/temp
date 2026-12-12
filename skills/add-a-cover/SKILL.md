---
name: add-a-cover
description: "Find and set the cover for a book, or the poster for a movie or show, when the record has none. Use when Kyra adds a book or show without a cover, asks to fix missing covers, or Organizer reports one."
metadata:
  title: Add a Cover
  owner: organizer
---

# Add a Cover

Used by Organizer.

## Purpose

Find the correct cover for a book, or poster for a movie or show, and set it when the record's cover is blank.

## When to Use

- A Books or Media record has no cover.
- The `organizer_pass` report lists a cover under needs_agent.

## Inputs

- The record: database, page ID, title, and author (books) or type and year (media).

## Process

1. Read the record. If it already has a cover, stop.
2. Look it up:
   - Book: `python -m tools media book "<title>" --author "<author>"`. If that is empty, use the publisher's page or Apple Books. Use an image only when title and author both match.
   - Movie or show: `python -m tools media movie "<title>" --year <year>` or `python -m tools media show ...`. If several titles match and the year is blank, do not choose one. Report the item. Use The Movie Database images only as its terms permit.
3. Set it with `python -m tools notion fill <books|media> <page_id> --json '{"cover": "<image url>"}'`.
4. In dry-run mode, run write commands without `--live` and report the plan.
5. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

The cover is set, or the run summary gives the skip reason.

## Tools

- `tools/media/books.py`
- `tools/media/tmdb.py`
- `python -m tools notion fill`
