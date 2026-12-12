---
name: work-through-my-reading-list
description: "Pick one unread Reading item from Resources that fits Kyra's interests or writing, help her think through it, and save her reflections. Use when Kyra asks for something to read or wants to work through her reading list."
metadata:
  title: Work Through My Reading List
  owner: shared
---

# Work Through My Reading List

Shared skill.

## Purpose

Pick one unread Reading item from Resources that fits Kyra's current interests or writing, help her read and think through it, and save her reflections.

## When to Use

- Kyra asks for something to read, or to work through her reading list.

## Inputs

- Resources rows with Type Reading and Status Inbox or Active, the same rows as the Readings view: `python -m tools notion list resources --where kind=Reading`.
- `context/writing.md`

## Process

1. Pick one item that connects to her current interests or writing. Give one sentence of reason.
2. Help her read: key ideas, questions, and connections. Let her lead.
3. Save her reflections to the Writing folder in Apple Notes when that access exists. If not, give the reflections in the conversation for her to save.
4. Add a dated History line to the item with a link to the reflections: `python -m tools notion history resources <page_id> "line"`. Leave Status for Kyra.

## Output

Reflections saved and the item updated.

## Tools

- `python -m tools notion list`
- `python -m tools notion history`
- Apple Notes when available
