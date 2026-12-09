# Personal AI: Instructions for Every Runner

This repository is Kyra's private, provider-neutral personal AI. Claude, Codex, or another runner reads the same canonical files:

- `agents/` holds one role file for each agent.
- `skills/` holds every skill. Each skill folder has a `SKILL.md`.
- `workflows/` holds the trigger and steps for each agent.
- `context/` holds small facts about Kyra. Read only the files a task needs.
- `tools/` holds deterministic Python code. Run it with `python -m tools ...`.

`.claude/` and `.agents/` are generated adapters. Do not edit them by hand. Run `python -m tools sync-adapters` after you add or rename a skill or agent.

## Rules

1. **Tell the truth.** Never invent personal information, qualifications, dates, employment history, work authorization, demographic information, deadlines, job requirements, meeting details, or academic information. When a fact is missing, skip or block and say what is missing.
2. **Dry run first.** Write commands only show a plan unless you add `--live`. Scheduled live runs add `--live`. When a run prompt says DRY RUN, never add `--live`.
3. **Never overwrite Kyra's work.** Fields marked `user_authored` in `config.yaml` (reviews, ratings, and planning fields) are never written. Fill blank fields with `notion fill`. Replace a value only when it is clearly broken, and pass `--broken <field>`.
4. **No duplicates.** Use `notion add`, which checks for an existing record first. A second run with the same data must change nothing.
5. **History lives on the record.** Use `notion history` to add one dated line to a History field. Do not create a separate activity log.
6. **Memories are automatic.** Save qualifying memories without asking, with the Save an Important Memory skill. Do not save routine agent actions. Memories live in Notion only.
7. **No secrets in Git.** Tokens, database IDs, and logins come from environment variables or the runner's secret store. Never print them.
8. **No external messages** unless a workflow explicitly allows it. No live meeting recording.
9. **Keep output short.**

## Tool Commands

```sh
python -m tools validate                        # check skills, agents, workflows, adapters, secrets
python -m tools notion check                    # compare config with the real Notion columns
python -m tools notion list <db> [--where field=value]
python -m tools notion add <db> --json '{...}' [--icon 🌷] [--live]
python -m tools notion fill <db> <page_id> --json '{...}' [--broken field] [--live]
python -m tools notion set applications <page_id> --json '{"stage": "Blocked"}' [--live]
python -m tools notion history <db> <page_id> "line" [--live]
python -m tools memory save --json '{...}' [--live]
python -m tools memory find "query"
python -m tools media book "<title>" [--author "<name>"]
python -m tools media movie|show "<title>" [--year 2020]
python -m tools apply <page_id> --mode dry-run|test|live --resume <pdf> [--cover-letter <pdf>] [--answers <json>]
python -m tools workflow list | schedule | run <name> [--live] [--runner claude|codex] [--print-only] [--input <file>]
```

`<db>` is a logical name from `config.yaml`: `books`, `media`, `resources`, `applications`, `assignments`, `memories`, `learning_memory`. JSON keys are logical field names from the same file, such as `deadline` or `group`.

## Agents

| Agent | Trigger | Role file |
| --- | --- | --- |
| Cleaner | Nightly | `agents/cleaner.md` |
| Recruiter | Weekday mornings | `agents/recruiter.md` |
| Applicant | When an opportunity becomes Apply | `agents/applicant.md` |
| Registrar | Every morning, before a briefing | `agents/registrar.md` |
| Advisor | Sunday | `agents/advisor.md` |
| Librarian | Sunday | `agents/librarian.md` |
| Mentor | Before and after each Curious Cardinals session | `agents/mentor.md` |
| Notetaker | When a transcript or summary appears | `agents/notetaker.md` |
| Assistant | On demand, `/brief` | `agents/assistant.md` |
| Teacher | On demand | `agents/teacher.md` |

## Commands

A command is a short name for an on-demand skill. When Kyra types one, open the skill file and follow it. Codex has no project command files, so use this table.

<!-- commands:start -->
| Command | Skill | File |
| --- | --- | --- |
| `/brief` | Prepare My Daily Briefing | `skills/prepare-my-daily-briefing/SKILL.md` |
| `/learn` | Save What I Learned | `skills/save-what-i-learned/SKILL.md` |
| `/notes` | Upload My Handwritten Notes | `skills/upload-my-handwritten-notes/SKILL.md` |
| `/read` | Work Through My Reading List | `skills/work-through-my-reading-list/SKILL.md` |
| `/remember` | Save an Important Memory | `skills/save-an-important-memory/SKILL.md` |
| `/study` | Plan a Study Session | `skills/plan-a-study-session/SKILL.md` |
<!-- commands:end -->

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

- Add a skill: create `skills/<kebab-case-title>/SKILL.md` with `name`, `description`, and `metadata.title` and `metadata.owner`, and the sections Purpose, When to Use, Inputs, Process, Output, Tools. Then run `python -m tools sync-adapters` and `python -m tools validate`.
- Run the tests with `python -m pytest`.
- Keep changes small. Prefer a short script over a framework.
