---
name: find-relevant-memories
description: Find memories that help with the current task, such as past work for an application or lessons for advice.
metadata:
  title: Find Relevant Memories
  owner: shared
---

# Find Relevant Memories

Shared skill.

## Purpose

Find memories that help with the current task, such as past work for an application or lessons for advice.

## When to Use

- Before advice, applications, or writing about Kyra's experience.

## Inputs

- A short query.

## Process

1. Run `python -m tools memory find "<query>"`.
2. Use only memories that clearly apply.

## Output

A short list of relevant memories.

## Tools

- `python -m tools memory find`
