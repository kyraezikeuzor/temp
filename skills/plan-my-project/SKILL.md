---
name: plan-my-project
description: Interview Kyra in depth about a project, then write a detailed implementation spec to .plans/ in the project folder.
license: MIT (see LICENSE)
metadata:
  title: Plan My Project
  owner: shared
  source: https://github.com/23jmo/jmo-skills/tree/main/skills/interview
---

# Plan My Project

Shared skill. Adapted from `interview` in jmo-skills.

## Purpose

Turn a project idea into a complete implementation spec by asking Kyra detailed questions first.

## When to Use

- Kyra starts a new project or a large feature.
- A request is too open to build without decisions about scope, design, or tradeoffs.

## Inputs

- Kyra's project description.
- The current project folder.

## Process

1. Read the project folder and its instructions, so you do not ask what the code already answers.
2. Interview Kyra in detail with the runner's question tool when it has one. Ask about technical implementation, UI and UX, concerns, and tradeoffs. Do not ask obvious questions.
3. Continue the interview until the spec has no open decisions.
4. Write the spec to `<project folder>/.plans/<topic>-spec.md`. Use a short kebab-case topic. Create `.plans/` if it does not exist.
5. Give the absolute path of the spec in the reply. Do not save specs in a hidden home folder.

## Output

A spec file in `.plans/` and its path.

## Tools

- Question tool (Claude: AskUserQuestion; other runners: ask in the conversation)
- File writing

## Credits

Adapted from the `interview` skill in [jmo-skills](https://github.com/23jmo/jmo-skills) by Johnathan Mo. MIT License, Copyright (c) 2026 Johnathan Mo. The license is in `LICENSE` in this folder.
