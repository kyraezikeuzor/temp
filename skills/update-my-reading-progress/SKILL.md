---
name: update-my-reading-progress
description: Record the reading progress or status that Kyra reports for a book.
metadata:
  title: Update My Reading Progress
  owner: librarian
---

# Update My Reading Progress

Used by Librarian.

## Purpose

Record the reading progress or status that Kyra reports for a book.

## When to Use

- Kyra reports progress.

## Inputs

- Book title and the new page, percent, or status.

## Process

1. Find the book with `python -m tools notion list books --where title="<title>"`.
2. Change only the progress or status that Kyra gave, through the Notion connector.
3. Add a History line with Update a Record only for a meaningful finish, such as a book that changed her thinking.

## Output

Updated progress.

## Tools

- Notion connector
