# Personal AI

A private assistant system that does recurring work in the background. It runs through Claude, Codex, or another AI runner. Every runner uses the same agents, skills, and Notion data.

## What It Does

| Agent | When | What it does |
| --- | --- | --- |
| Organizer | Nightly | Fills blank fields in Books, Media, Resources, and Applications, and checks on Sundays that Notion and Drive still match. Never changes what you wrote. |
| Recruiter | Weekday mornings, and Sunday | Finds open jobs, internships, labs, and writing venues from official sources. Adds them to Applications as Apply, Review, or Skip. On Sundays, writes a short career review. |
| Applicant | After Recruiter marks Apply | Tailors documents, fills the form, submits, and writes the result in History. Stops as Blocked when it cannot answer truthfully. |
| Connector | Daily, and after Applicant submits | Finds and verifies one to three people per submitted application, adds them to Contacts, and drafts outreach and follow-ups for you to send yourself. |
| Registrar | Every morning | Keeps Assignments matched with Canvas. |
| Notetaker | When a transcript appears, and before Curious Cardinals sessions | Notes and action items on the right Work or Projects page. Agendas and materials before each mentoring session. |
| Assistant | On demand | What needs attention today. |
| Teacher | On demand | Study help that remembers what you know. |

Ask in plain language. The runner picks the agent or skill from what you say.

## Setup

You do these steps once. Nothing writes to Notion or submits an application until you turn it on.

### 1. Install

```bash
python -m pip install -r requirements.txt
```

### 2. Make your config

```bash
cp config.example.yaml config.yaml
```

```bash
cp .env.example .env
```

`config.yaml` and `.env` stay on your computer. Git ignores them.

### 3. Connect Notion

Your Books, Media, Resources, Applications, and Assignments columns are already mapped in `config.example.yaml`. Applications and Assignments already have the extra columns the agents need.

1. Create a Notion integration at notion.so/my-integrations.
2. Share each database with the integration: Books, Media, Resources, Applications, Assignments, Tasks, Projects, Writing, and Reviews.
3. Copy each database ID into `.env`. The ID is the 32-character part of the database link.
4. Check it:

```bash
python -m tools notion check
```

How Applications works:

| Column | Who sets it | Values |
| --- | --- | --- |
| Decision | Recruiter | Apply, Review, Skip |
| Stage | Applicant | Applying, Blocked, Submitted, then your own Assessment, Interviewing, and so on |
| Status | Applicant, then you | Submitted with Active means you applied and are waiting for a decision |
| Group | Recruiter | The employer, university, lab, or program |
| Contacts | Connector | One verified person per line: name, role, and a clickable profile link |

### 4. Connect Canvas (for Registrar)

Create a Canvas access token under Account, Settings. Put the school's Canvas address in `CANVAS_BASE_URL` and the token in `CANVAS_TOKEN`.

Course in Assignments links to your Courses database. In `config.yaml`, map each Canvas course ID to its Courses page ID under `canvas.course_pages`. Registrar skips and reports any course without a mapping.

### 5. Covers (optional)

Book covers need no key. For movie and show posters, get a key from The Movie Database and put it in `TMDB_API_KEY`.

### 6. Fill in your context

Edit the files in `context/`. Every `TODO` is something agents will not guess. Agents read your resume from https://www.kyraezikeuzor.com/resume.pdf, so keep the copy on your site current.

`context/applications.md` holds your repeat application answers. Applicant blocks an application instead of guessing a missing answer.

### 7. Try a dry run

```bash
python -m tools workflow run organizer
```

This shows what Organizer would change. When it looks right, add `--live`.

### 8. Choose run times

Pick a runner and times, then set `runner.default` and each `schedule.<agent>.time` in `config.yaml`. This prints lines for a crontab:

```bash
python -m tools workflow schedule
```

You can also run any workflow by hand: `python -m tools workflow run <agent>`.

## Turning On Live Applications

Applicant fills forms but does not submit until you finish these steps:

1. Run the tests and confirm they pass: `python -m pytest`.
2. Decide how to handle voluntary demographic questions. Set `applicant.demographic_questions` in `config.yaml` to `decline_to_answer` or `use_context_file`.
3. Run a few applications with `--mode dry-run` and look at the screenshots in `.state/screenshots/`.
4. Set `applicant.live_submission_enabled: true`.

A Blocked application keeps a screenshot and the reason in its History field: a CAPTCHA, an assessment, a login code, or a missing fact.

## Using Claude or Codex

- **Claude** reads `CLAUDE.md`, skills in `.claude/skills/`, and agents in `.claude/agents/`.
- **Codex** reads `AGENTS.md` and skills in `.agents/skills/`.

Both point to the same files in `skills/` and `agents/`. After you add or rename a skill, run:

```bash
python -m tools sync-adapters
```

## Checks

```bash
python -m tools validate
```

```bash
python -m pytest
```

The browser tests need Chromium. If the installed Playwright cannot find its browser, set `PERSONAL_AI_CHROMIUM` to a Chromium path.

## Privacy

- Keep this repository private.
- Secrets live in `.env` or your runner's secret store, never in Git.
- Mentee notes live only in the Curious Cardinals log and hold only what mentoring needs.
- No live meeting recording.
- No messages are sent unless a workflow says so.

## Not Built Yet

These are open on purpose: the final repository name, the scheduler and run times, live meeting recording, Apple Notes output, the Curious Cardinals connection, and personal life folders.

## Usage snapshots

Run `temp usage` to see local usage records for Codex and Claude. Record a balance shown in a provider's own usage interface with `temp usage set claude --remaining 40 --unit percent --bucket weekly`. Add `--reset` with an ISO timestamp including timezone when known. Each reading has an observation time and is a snapshot, not a live provider balance. Temp also records numeric usage fields returned by Codex and Claude agent runners. It does not save prompts or answers in the usage database. Runtime data lives in `.state/usage.sqlite3`, which is ignored by Git. Subscription balances unavailable through supported interfaces display as unknown.

`temp usage --refresh` reads the newest structured Codex rate-limit event from local Codex session logs. It shows five-hour and weekly remaining percentages with reset times. These readings may lag the provider dashboard and do not include activity that has not reached local logs. Claude balances still require a supported provider interface or a manually entered observation.

## Task management

Notion Tasks is the shared task list for every runner. The canonical
`skills/task-management/SKILL.md` describes conversational capture, updates,
and weekly reviews. There is no separate AI task store.

Share your existing Tasks database with your Notion integration and set
`NOTION_TASKS_DB` in your untracked local `.env`. Older local configurations
can use the example mapping automatically without overwriting config.yaml.

```sh
temp tasks list
temp tasks week
temp tasks add "Finish project review" --type Technology --due 2026-12-27
temp tasks add "Finish project review" --type Technology --due 2026-12-27 --live
temp tasks update <page_id> --due 2026-12-28 --live
temp tasks complete <page_id> --live
```

These commands use the Notion API directly, without an AI model. Add, update,
and complete preview by default even if other workflows use live writes.
`--live` applies the requested change. A matching existing task (including
an archived one) is not duplicated. Dates are deadlines, not scheduled times.
