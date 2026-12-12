---
name: find-related-records
description: "Read the Notion records and context files related to the current task, such as past applications to the same group. Use before giving advice, filling an application, or writing about Kyra's experience."
metadata:
  title: Find Related Records
  owner: shared
---

# Find Related Records

Shared skill.

## Purpose

Read the Notion records and context files that relate to the current task, such as past applications to the same group or a project's page.

## When to Use

- Before advice, applications, or writing about Kyra's experience.

## Inputs

- The task, and the group, project, or course it is about.

## Process

1. Check the context files the task needs: `context/career.md`, `context/applications.md`, `context/writing.md`, or `context/academic.md`.
2. List related rows, such as `python -m tools notion list applications --where group=<group>`. Read their History fields.
3. For a project or position, read its Notion page with the Notion connector.
4. Use only what clearly applies. Do not guess at gaps.

## Output

A short list of related facts, each with the record it came from.

## Tools

- `python -m tools notion list`
- Notion connector
