---
name: fill-in-missing-details
description: "Fill blank fields in Books, Media, Resources, and Applications from a reliable source, and confirm application deadlines. Use when Kyra asks to fill in, clean up, or complete records, or to check a deadline."
metadata:
  title: Fill In Missing Details
  owner: organizer
---

# Fill In Missing Details

Used by Organizer.

## Purpose

Fill blank fields in Books, Media, Resources, and Applications from a reliable source, and confirm application deadlines on the official page.

## When to Use

- A record has blank detail fields.
- An application's deadline is blank, looks wrong, or has passed while Decision is Apply or Review and Stage is blank.

## Inputs

- The record: database, page ID, link or title, and the fields Kyra already entered.

## Process

1. List the blank fields. Never write a field marked `user_authored`, such as Status, Rating, Review, Format, Favorite, Started, Finished, Decision, or Share.
2. Use the right source for each database:
   - Books: `python -m tools media book`, then the publisher page or a library catalog.
   - Media: `python -m tools media movie` or `python -m tools media show`.
   - Resources: the resource's own page. Write a neutral summary of one or two sentences, with no opinion. If the link does not load, use Fix a Broken Link first.
   - Applications: the official employer, university, or lab page. Never use a job board as the final source. If the official link is missing or dead, report the record.
3. For a select field, such as Type, pick an existing option. Never add a new option. If none clearly fits, skip it.
4. Fill only blank fields with `python -m tools notion fill <db> <page_id> --json '{...}'`.
5. Replace a value only when it is clearly broken, such as an author field that holds a URL. Pass `--broken <field>`.
6. Deadlines: if the official page shows a different date, pass `--broken deadline` and add a History line, `Deadline corrected from <old> to <new> per official page`. If the opportunity is closed, add a History line that says so. Leave Decision, Stage, and Status alone.
7. In dry-run mode, run write commands without `--live` and report the plan.
8. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

Blank fields are filled. Kyra's values stay as they are. Every deadline correction has a History line.

## Tools

- `tools/media/books.py`
- `tools/media/tmdb.py`
- `python -m tools notion fill`
- `python -m tools notion history`
- A web browser or fetch tool
