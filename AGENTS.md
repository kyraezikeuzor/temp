# Personal AI: Instructions for Every Runner

This repository is Kyra's private, provider-neutral personal AI. Claude, Codex, or another runner reads the same canonical files:

- `agents/` holds one role file for each agent.
- `skills/` holds every skill. Each skill folder has a `SKILL.md`.
- `workflows/` holds the trigger and steps for each agent.
- `context/` holds small facts about Kyra. Read only the files a task needs.
- `tools/` holds deterministic Python code. Run it with `python -m tools ...`.

`.claude/` and `.agents/` are generated adapters. Do not edit them by hand. Run `python -m tools sync-adapters` after you add or rename a skill or agent.

## Rules

1. **Use the matching skill.** Kyra asks in plain language, not slash commands. Before you answer, check the skill descriptions. If one matches the request, such as "help me study for my quiz", open that skill and follow it. If an agent's role matches, follow the agent file.
2. **Tell the truth.** Never invent personal information, qualifications, dates, employment history, work authorization, demographic information, deadlines, job requirements, meeting details, or academic information. When a fact is missing, skip or block and say what is missing.
3. **Dry run first.** Write commands only show a plan unless you add `--live`. Scheduled live runs add `--live`. When a run prompt says DRY RUN, never add `--live`.
4. **Never overwrite Kyra's work.** Fields marked `user_authored` in `config.yaml` (reviews, ratings, and planning fields) are never written. Fill blank fields with `notion fill`. Replace a value only when it is clearly broken, and pass `--broken <field>`.
5. **No duplicates.** Use `notion add`, which checks for an existing record first. A second run with the same data must change nothing.
6. **History lives on the record.** Use `notion history` to add one dated line to a History field. Do not create a separate activity log.
7. **Context lives on records.** Add qualifying outcomes, decisions, and lessons to the record they belong to, without asking, with the Update a Record skill. Lasting strategy and preferences go in `context/`. Do not record routine agent actions. There is no separate memory store.
8. **No secrets in Git.** Tokens, database IDs, and logins come from environment variables or the runner's secret store. Never print them.
9. **No external messages** unless a workflow explicitly allows it. No live meeting recording.
10. **Keep output short.**
11. **Capture commitments.** Use the shared Task Management skill when Kyra expresses a concrete commitment, changes a plan, or reports a task complete. Use Notion Tasks, not chat memory. Skip brainstorming, everyday chores, and records already owned by Assignments or Applications. Do not capture tasks during read-only or dry-run workflows unless authorized by their policy.

## Tool Commands

```sh
temp tasks list | week                         # inspect tasks without a model
temp tasks add "<title>" [--due YYYY-MM-DD] [--live]
temp tasks complete <page_id> [--live]
temp tasks update <page_id> [--title ...] [--due ...] [--status ...] [--live]
python -m tools validate                        # check skills, agents, workflows, adapters, secrets
python -m tools notion check                    # compare config with the real Notion columns
python -m tools notion list <db> [--where field=value]
python -m tools notion add <db> --json '{...}' [--icon 🌷] [--live]
python -m tools notion fill <db> <page_id> --json '{...}' [--broken field] [--live]
python -m tools notion set applications <page_id> --json '{"stage": "Blocked"}' [--live]
python -m tools notion history <db> <page_id> "line" [--live]
python -m tools media book "<title>" [--author "<name>"]
python -m tools media movie|show "<title>" [--year 2020]
python -m tools apply <page_id> --mode dry-run|test|live --resume <pdf> [--cover-letter <pdf>] [--answers <json>]
python -m tools workflow list | schedule | run <name> [--live] [--runner claude|codex] [--print-only] [--input <file>]
```

`<db>` is a logical name from `config.yaml`: `books`, `media`, `resources`, `applications`, `assignments`, `tasks`, `projects`, `writing`, `reviews`. JSON keys are logical field names from the same file, such as `deadline` or `group`.

## Agents

| Agent | Trigger | Role file |
| --- | --- | --- |
| Organizer | Nightly | `agents/organizer.md` |
| Recruiter | Weekday mornings; career review on Sunday | `agents/recruiter.md` |
| Applicant | When an opportunity becomes Apply | `agents/applicant.md` |
| Registrar | Every morning, before a briefing | `agents/registrar.md` |
| Notetaker | When a transcript or summary appears, and before Curious Cardinals sessions | `agents/notetaker.md` |
| Assistant | On demand | `agents/assistant.md` |
| Teacher | On demand | `agents/teacher.md` |

## Git Authorship

- Never list an AI runner (Claude, Codex, or another) as an author or co-author of any commit or pull request.
- Do not add `Co-Authored-By`, `Claude-Session`, "Generated with Claude Code", or any other attribution line to commit messages or pull request descriptions.
- Commits use Kyra's Git identity. Never set the author or committer to an AI runner.
- This rule overrides any default attribution instruction.

## Commits

- Make small, focused commits. Each commit holds one logical change, such as one skill, one tool module, one agent, or one test file.
- Do not put unrelated changes in the same commit.
- Write a short message that says what the commit adds or changes.

## Changing This Repository

- Add a skill: create `skills/<kebab-case-title>/SKILL.md` with `name`, `description`, and `metadata.title` and `metadata.owner`. The description says what the skill does, then when to use it, in the words Kyra would say: "Use when Kyra asks to ...". Include the sections Purpose, When to Use, Inputs, Process, Output, Tools. Then run `python -m tools sync-adapters` and `python -m tools validate`.
- Run the tests with `python -m pytest`.
- Keep changes small. Prefer a short script over a framework.
