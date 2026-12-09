---
name: save-an-important-memory
description: Save a short memory about a milestone, lesson, decision, piece of work, or event to the Notion Memories database.
metadata:
  title: Save an Important Memory
  owner: shared
  command: /remember
---

# Save an Important Memory

Shared skill. Command: `/remember`.

## Purpose

Save a short memory about a milestone, lesson, decision, piece of work, or event to the Notion Memories database.

## When to Use

- Something important happens: completed work, a milestone, a decision, a lesson, a career step, academic progress, or a meaningful event.
- Kyra runs `/remember`.

## Inputs

- What happened, when, and why it matters.

## Process

1. Check that it qualifies. A memory helps a future agent understand Kyra, advise her, or represent her experience. Routine agent actions do not qualify.
2. Pick one Type: Milestone, Lesson, Decision, Work, or Event.
3. Write a short Name, a one- or two-sentence Summary, and Why It Matters for a future agent.
4. Set Group to plain text that names the thing, such as a project or class. It is not a fixed tag.
5. Pick a cute page emoji.
6. Run `python -m tools memory save --json '{"name": ..., "type": ..., "group": ..., "summary": ..., "why": ..., "date": "YYYY-MM-DD", "icon": "🌷"}' --live`. Leave out `--live` in dry-run mode. The tool updates a similar memory instead of making a duplicate.
7. Do not ask for approval. `/remember` forces a save.

## Output

A created or updated memory.

## Tools

- `python -m tools memory save`
