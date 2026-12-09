---
name: fill-in-book-details
description: Fill blank book fields such as author, genre, page count, and publication date from a reliable source.
metadata:
  title: Fill In Book Details
  owner: cleaner
---

# Fill In Book Details

Used by Cleaner.

## Purpose

Fill blank book fields such as author, genre, page count, and publication date from a reliable source.

## When to Use

- A Books record has blank detail fields.

## Inputs

- Books record: page ID, title, and any fields Kyra already entered.

## Process

1. List the blank fields. Never change Notes, Status, or Progress.
2. Use `python -m tools media book` first. Then use the publisher page or a library catalog for missing values.
3. Fill only blank fields with `python -m tools notion fill books <page_id> --json '{...}'`.
4. Replace a value only when it is clearly broken, such as an author field that holds a URL. Pass `--broken <field>` for that field.
5. In dry-run mode, run write commands without `--live` and report the plan.
6. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

Blank fields are filled. Kyra's values stay as they are.

## Tools

- `tools/media/books.py`
- `python -m tools notion fill`
