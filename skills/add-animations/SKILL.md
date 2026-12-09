---
name: add-animations
description: Build a purposeful interface animation from scratch, deciding in order whether it should animate, its purpose, tool, properties, curve, duration, interruption, and exit.
license: MIT (see LICENSE)
metadata:
  title: Add Animations
  owner: shared
  source: https://github.com/emilkowalski/skills/tree/main/skills/animate
---

# Add Animations

Shared skill. Adapted from `animate`, as bundled in jmo-skills.

## Purpose

Turn a request for motion into an implementation that feels right, or decide that no animation is the right answer.

## When to Use

- Kyra asks to animate something, add motion, or build a transition.

## Inputs

- The component and how often people use it.
- The project's existing motion tokens and libraries.

## Process

1. Read `reference/upstream-animate.md`. Follow its build sequence in order, and use only the values in its tables.
2. Decide if it should animate. An action used a hundred times a day, or started from the keyboard, gets no animation.
3. Name the purpose: feedback, spatial consistency, state indication, preventing a jarring change, explanation, or delight. If no purpose fits, do not build it.
4. Pick the cheapest tool that works: CSS transition, `@starting-style`, CSS animation, the Web Animations API, then a motion library.
5. Animate `transform` and `opacity` where possible. Use the curve and duration from the tables.
6. Ship reduced-motion and hover gating with the animation.
7. Use a recipe from `reference/RECIPES.md` when the component matches one.
8. Make the decision. Give one line of reason. Do not offer a menu of options.

## Output

Animation code, or a short reason not to animate and a non-motion alternative.

## Tools

- Code editing

## Credits

Upstream skill `animate` by [Emil Kowalski](https://github.com/emilkowalski/skills/tree/main/skills/animate), commit `e8a175de22ae1e49370fc144c1f3bb9aeedf988d`, bundled in [jmo-skills](https://github.com/23jmo/jmo-skills) by Johnathan Mo. MIT License, Copyright (c) 2026 Emil Kowalski. The license is in `LICENSE` in this folder. The files in `reference/` are unmodified upstream copies.
