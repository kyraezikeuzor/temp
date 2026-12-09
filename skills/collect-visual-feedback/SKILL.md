---
name: collect-visual-feedback
description: Set up the Agentation visual feedback toolbar in a Next.js project so feedback attached to page elements reaches the coding agent.
license: PolyForm Shield 1.0.0 (see LICENSE). Not MIT.
metadata:
  title: Collect Visual Feedback
  owner: shared
  source: https://github.com/benjitaylor/agentation/tree/main/skills/agentation
---

# Collect Visual Feedback

Shared skill. Adapted from `agentation`, as bundled in jmo-skills.

**License notice:** This skill and `upstream-agentation.md` are derived from Agentation by Benji Taylor and are distributed under the PolyForm Shield License 1.0.0 in `LICENSE`. They are not covered by any MIT license in this repository. Do not remove this notice.

## Purpose

Let Kyra leave visual feedback on page elements and confirm that the feedback reaches the agent.

## When to Use

- Kyra wants to point at UI elements and give feedback to the agent.
- A Next.js project needs the Agentation toolbar.

## Inputs

- A Next.js project with React 18 or newer.
- The connection mode: live through an MCP server, or manual copy and paste.

## Process

1. Read the project instructions and find the package manager. Look for an existing `agentation` package and `<Agentation>` mount. Do not add a second mount.
2. Install `agentation` with the project's package manager when it is missing.
3. Choose the mode from the request. Live mode uses the same server URL as the agent (default `http://localhost:4747`). Manual mode leaves out `endpoint`. Ask one short question if the mode is unclear.
4. Render the component only in development. App Router: in the root layout body after children. Pages Router: after `Component` in `pages/_app`. Keep existing options.
5. For live mode, add the MCP server with the `server` subcommand, for example `claude mcp add agentation -- npx -y agentation-mcp server`. Use the same port in the server command and the component.
6. Verify the full path: run `npx agentation-mcp doctor`, create one clearly named test annotation, and read that exact annotation back through the agent tools.
7. If any part cannot be verified, say which part and give Kyra the last check. Do not say live sync works without proof.

The full upstream steps are in `upstream-agentation.md`.

## Output

A working toolbar, and either verified live feedback or a clear statement of what remains unverified.

## Tools

- Package manager
- Agentation MCP server

## Credits

Upstream skill `agentation` by [Benji Taylor](https://github.com/benjitaylor/agentation/tree/main/skills/agentation), commit `0e3236eb1a0f5577852ab7bb5121f5dd46d42f1d`, bundled in [jmo-skills](https://github.com/23jmo/jmo-skills) by Johnathan Mo. PolyForm Shield License 1.0.0, Copyright (c) 2026 Benji Taylor. The license is in `LICENSE` in this folder.
