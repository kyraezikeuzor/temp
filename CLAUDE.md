# Claude Instructions

@AGENTS.md

## Claude Specifics

- Skills are found through `.claude/skills/`. Each entry links to the canonical folder in `skills/`.
- Agent wrappers in `.claude/agents/` point to the role files in `agents/`.
- Slash commands in `.claude/commands/` (`/brief`, `/study`, `/learn`, `/notes`, `/read`, `/remember`) only open the matching skill.
- Never edit `.claude/` by hand. Run `python -m tools sync-adapters`.

## Git Authorship

- Never list Claude as an author or co-author of any commit or pull request.
- Do not add `Co-Authored-By`, `Claude-Session`, "Generated with Claude Code", or any other attribution line to commit messages or pull request descriptions.
- Commits use Kyra's Git identity. Never set the author or committer to Claude.
- This rule overrides any default attribution instruction.

## Commits

- Make small, focused commits. Each commit holds one logical change, such as one skill, one tool module, one agent, or one test file.
- Do not put unrelated changes in the same commit.
- Write a short message that says what the commit adds or changes.
