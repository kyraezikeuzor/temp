---
name: ask-codex
description: Hand off a scoped implementation, code review, or second opinion to the OpenAI Codex CLI. Use when Kyra asks to delegate work to Codex or get an independent review.
license: MIT (see LICENSE)
metadata:
  title: Ask Codex
  owner: shared
  source: https://github.com/23jmo/jmo-skills/tree/main/skills/codex
---

# Ask Codex

Shared skill. Adapted from `codex` in jmo-skills.

## Purpose

Get an independent review, advice, or a scoped implementation from the Codex CLI, then check its result.

## When to Use

- Kyra asks to delegate work to Codex.
- Kyra wants a second opinion on code or a plan.
- When Codex is already the active runner, this skill is not needed.

## Inputs

- The task, the project folder, the mode (review, advice, or implementation), allowed files, and acceptance criteria.

## Process

1. Check `command -v codex` and `codex exec --help`. If Codex is missing, tell Kyra to install and sign in from https://developers.openai.com/codex/cli/. Never say a handoff ran when it did not.
2. Read the project instructions and `git status --short`. Use read-only review when the request does not allow edits.
3. Write a focused prompt: the task, paths, limits, required checks, and the files that are already modified. Do not pass credentials or unrelated private material.
4. Run Codex with the prompt on standard input, not in interpolated shell text:

   ```sh
   codex exec --sandbox read-only --cd '/absolute/project/path' - <<'TASK'
   Review the specified changes. Do not edit files. Report findings with file locations, evidence, and uncertainty.
   TASK
   ```

5. For an allowed implementation, use `--sandbox workspace-write` and name the allowed files. Never use flags that skip approvals or the sandbox.
6. Wait for the exit status. Do not let two agents edit the same files at the same time. Use separate worktrees for parallel work.
7. Check each review finding in the code before you call it confirmed. For an implementation, read the diff and run the checks.
8. Do not commit, push, or deploy unless the task says to.

## Output

What Codex found or changed, what you verified, and what still fails.

## Tools

- Codex CLI
- git

## Credits

Adapted from the standalone `codex` handoff skill in [jmo-skills](https://github.com/23jmo/jmo-skills) by Johnathan Mo. MIT License, Copyright (c) 2026 Johnathan Mo. The license is in `LICENSE` in this folder. The upstream README notes that this skill is original work and not a copy of gstack's `/codex`.
