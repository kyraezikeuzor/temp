---
name: update-an-existing-memory
description: Correct or extend a memory that already exists instead of creating a new one.
metadata:
  title: Update an Existing Memory
  owner: shared
---

# Update an Existing Memory

Shared skill.

## Purpose

Correct or extend a memory that already exists instead of creating a new one.

## When to Use

- New facts change an existing memory.

## Inputs

- The memory name, and the new facts.

## Process

1. Find it with `python -m tools memory find`.
2. Run `python -m tools memory save` with the same Name. The tool updates Summary, Why It Matters, and Type.
3. Keep it short.

## Output

An updated memory.

## Tools

- `python -m tools memory save`
