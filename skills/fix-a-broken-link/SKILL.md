---
name: fix-a-broken-link
description: "Repair a link that returns 404 or 410 by finding the same resource at its new address. Use when Kyra says a saved link is broken, dead, or not loading."
metadata:
  title: Fix a Broken Link
  owner: organizer
---

# Fix a Broken Link

Used by Organizer.

## Purpose

Repair a link that returns 404 or 410 by finding the same resource at its new address.

## When to Use

- Organizer reports a link that returns 404 or 410.

## Inputs

- Record: database, page ID, title, broken link.

## Process

1. Confirm the link is broken. A timeout or a 403 is not proof.
2. Search the same site for the title. Then search the web. An archived copy is the last option.
3. Replace the link only when the new page is clearly the same resource. Use `python -m tools notion fill <database> <page_id> --json '{"link": "<new>"}' --broken link`.
4. Put the old and new link in the run summary.
5. In dry-run mode, run write commands without `--live` and report the plan.
6. Do not invent a fact. When the evidence is unclear, skip the item and say why.

## Output

A working link, or a report that the resource is gone.

## Tools

- `tools/browser/links.py`
- `python -m tools notion fill`
