---
name: fill-in-resource-details
description: Fill blank Resources fields, such as a title, type, or one-sentence summary, from the resource's own page.
metadata:
  title: Fill In Resource Details
  owner: cleaner
---

# Fill In Resource Details

Used by Cleaner.

## Purpose

Fill blank Resources fields, such as a title, type, or one-sentence summary, from the resource's own page.

## When to Use

- A Resources record has a blank title, type, or summary.

## Inputs

- Resources record: page ID, link, and existing fields.

## Process

1. Open the link. If it does not load, use Fix a Broken Link first.
2. Write a neutral summary of one or two sentences about what the resource is. Do not give an opinion.
3. Pick the type from the existing select options in the database. Do not add a new option.
4. Fill only blank fields with `python -m tools notion fill resources <page_id> --json '{...}'`.
5. Never change Status, Favorite, or other text that Kyra wrote. The summary goes in Description only when Description is blank.
6. In dry-run mode, run write commands without `--live` and report the plan.
7. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

Blank fields are filled from the resource itself.

## Tools

- `python -m tools notion fill`
- A web browser or fetch tool
