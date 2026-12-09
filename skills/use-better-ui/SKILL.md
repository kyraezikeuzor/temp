---
name: use-better-ui
description: Polish interface surfaces, icons, and motion with exact values for border radius, optical alignment, shadows, icon states, and animation.
license: MIT (see LICENSE)
metadata:
  title: Use Better UI
  owner: shared
  source: https://github.com/jakubkrehel/skills/tree/main/skills/better-ui
---

# Use Better UI

Shared skill. Adapted from `better-ui`, as bundled in jmo-skills.

## Purpose

Apply exact visual polish to surfaces, icons, and motion after the interaction itself works.

## When to Use

- Kyra asks to polish a UI, or to review its visual details.
- A component works but looks unfinished.

## Inputs

- The project's components, styles, and design tokens.

## Process

1. Read `reference/upstream-better-ui.md`. It holds every rule with its exact value. Do not approximate a value.
2. Keep the project's component library, tokens, and density. A consistent project choice is a preference, not a finding.
3. Check the main rules: outer radius equals inner radius plus padding; shadows for depth and borders for structure; press scale `0.96`; no animation on high-frequency actions; motion only under `prefers-reduced-motion: no-preference`; transitions name exact properties; hover styles only on hover-capable pointers.
4. Open the matching reference for recipes: `reference/surfaces.md`, `reference/animations.md`, `reference/enter-exit.md`, `reference/icons.md`, `reference/icon-transitions.md`, `reference/performance.md`.
5. Run the "Before you finish" detection table in the upstream file.
6. Report findings by severity (HIGH, MEDIUM, LOW) in the upstream table format. Mark checks you could not run as `Not verified`.

## Output

Fixes in the code, or a findings table that ends with `Block` or `Approve`.

## Tools

- Code editing
- A browser, when available, to check each state

## Credits

Upstream skill `better-ui` by [Jakub Krehel](https://github.com/jakubkrehel/skills/tree/main/skills/better-ui), commit `d574cc8a576dc24256ad38268b8d03d86724a1b3`, bundled in [jmo-skills](https://github.com/23jmo/jmo-skills) by Johnathan Mo. MIT License, Copyright (c) 2026 Jakub Krehel. The license is in `LICENSE` in this folder. The files in `reference/` are unmodified upstream copies.
