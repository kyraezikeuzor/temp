---
name: fill-in-media-details
description: Fill blank movie and show fields such as year, creator, and type from The Movie Database or an official page.
metadata:
  title: Fill In Media Details
  owner: cleaner
---

# Fill In Media Details

Used by Cleaner.

## Purpose

Fill blank movie and show fields such as year, creator, and type from The Movie Database or an official page.

## When to Use

- A Media record has blank detail fields.

## Inputs

- Media record: page ID, title, and existing fields.

## Process

1. List the blank fields. Never change Notes.
2. Look up the title with `python -m tools media movie` or `python -m tools media show`.
3. Fill only blank fields with `python -m tools notion fill media <page_id> --json '{...}'`.
4. In dry-run mode, run write commands without `--live` and report the plan.
5. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

Blank fields are filled. Kyra's values stay as they are.

## Tools

- `tools/media/tmdb.py`
- `python -m tools notion fill`
