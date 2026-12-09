---
name: add-a-media-cover
description: Find the correct poster for a movie or show in the Media database and set it when the cover is blank.
metadata:
  title: Add a Media Cover
  owner: cleaner
---

# Add a Media Cover

Used by Cleaner.

## Purpose

Find the correct poster for a movie or show in the Media database and set it when the cover is blank.

## When to Use

- A Media record has no cover.

## Inputs

- Media record: page ID, title, type (Movie or Show), year if known.

## Process

1. Read the record. If it already has a cover, stop.
2. Run `python -m tools media movie "<title>" --year <year>` or `python -m tools media show ...`.
3. If several titles match and the year is blank, do not choose one. Report the item.
4. Set the cover with `python -m tools notion fill media <page_id> --json '{"cover": "<poster url>"}'`.
5. Use The Movie Database images only as its terms permit. Keep the TMDB key in `TMDB_API_KEY`.
6. In dry-run mode, run write commands without `--live` and report the plan.

## Output

The poster is set, or the run summary gives the skip reason.

## Tools

- `tools/media/tmdb.py`
- `python -m tools notion fill`
