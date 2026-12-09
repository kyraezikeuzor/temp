---
name: fill-in-book-details
description: Fill blank book fields, such as author and Type, from a reliable source.
metadata:
  title: Fill In Book Details
  owner: cleaner
---

# Fill In Book Details

Used by Cleaner.

## Purpose

Fill blank book fields, such as author and Type, from a reliable source.

## When to Use

- A Books record has blank detail fields.

## Inputs

- Books record: page ID, title, and any fields Kyra already entered.

## Process

1. List the blank fields. Never change Status, Format, Started, Finished, Rating, or Review.
2. Use `python -m tools media book` first. Then use the publisher page or a library catalog for missing values.
3. For Type, pick one existing option, such as Fantasy, Literary, or Memoir. Never add a new option. If none clearly fits, skip it.
4. Fill only blank fields with `python -m tools notion fill books <page_id> --json '{...}'`.
5. Replace a value only when it is clearly broken, such as an author field that holds a URL. Pass `--broken <field>` for that field.
6. In dry-run mode, run write commands without `--live` and report the plan.
7. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

Blank fields are filled. Kyra's values stay as they are.

## Tools

- `tools/media/books.py`
- `python -m tools notion fill`
