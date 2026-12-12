---
name: check-notion-and-drive
description: "Compare Notion databases with Google Drive folders and report what no longer matches one to one. Use when Kyra asks whether Notion and Drive match, asks to audit her folders, or on the Sunday Organizer run."
metadata:
  title: Check Notion and Drive
  owner: organizer
---

# Check Notion and Drive

Used by Organizer.

## Purpose

Compare Kyra's Notion databases with her Google Drive folders and report anything that no longer matches one to one.

## When to Use

- The Sunday Organizer run.
- Kyra asks whether Notion and Drive still match.

## Inputs

- Notion: the top-level pages Personal, Columbia, Work, and Archive, and the databases under them.
- Google Drive: the matching folders in My Drive and the Columbia folder.

## Process

1. List the databases under each top-level Notion page with the Notion connector.
2. List the folders under each matching Drive folder with the Google Drive connector.
3. Match them by name. These databases have no Drive folder on purpose: Assignments, Reviews, and Books.
4. For Work and Projects, check that each row's Link points to an existing Drive folder.
5. Report each mismatch in one line: a database with no folder, a folder with no database, or a row whose folder link is missing or broken.
6. Read only. Do not create, move, rename, or delete anything. Kyra decides each fix.

## Output

A short list of mismatches, or one line saying everything matches.

## Tools

- Notion connector
- Google Drive connector
