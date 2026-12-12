# Personal AI

A private assistant system that does recurring work in the background. It runs through Claude, Codex, or another AI runner. Every runner uses the same agents, skills, and Notion data.

## What It Does

| Agent | When | What it does |
| --- | --- | --- |
| Cleaner | Nightly | Fills blank fields in Books, Media, Resources, and Applications. Never changes what you wrote. |
| Recruiter | Weekday mornings | Finds open jobs, internships, and labs from official sources. Adds them to Applications as Apply, Review, or Skip. |
| Applicant | After Recruiter marks Apply | Tailors documents, fills the form, submits, and writes the result in History. Stops as Blocked when it cannot answer truthfully. |
| Registrar | Every morning | Keeps Assignments matched with Canvas. |
| Advisor | Sunday | A short weekly career review. |
| Librarian | Sunday | Picks one book to focus on and a few new releases. |
| Mentor | Around Curious Cardinals sessions | Agendas before, notes and next steps after. |
| Notetaker | When a transcript appears | Notes, decisions, and action items on the right Notion page. |
| Assistant | `/brief` | What needs attention today. |
| Teacher | `/study`, `/learn`, `/notes` | Study help that remembers what you know. |

Other commands: `/read` works through your Reading List. `/remember` adds something important to the record it belongs to.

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
2. Share each database with the integration: Books, Media, Resources, Applications, Assignments, and later Learning Memory.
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

### 4. Connect Canvas (for Registrar)

Create a Canvas access token under Account, Settings. Put the school's Canvas address in `CANVAS_BASE_URL` and the token in `CANVAS_TOKEN`.

Course in Assignments links to your Courses database. In `config.yaml`, map each Canvas course ID to its Courses page ID under `canvas.course_pages`. Registrar skips and reports any course without a mapping.

### 5. Covers (optional)

Book covers need no key. For movie and show posters, get a key from The Movie Database and put it in `TMDB_API_KEY`.

### 6. Fill in your context

Edit the files in `context/`. Every `TODO` is something agents will not guess. Put your existing `resume.sh` in `context/`.

`context/applications.md` holds your repeat application answers. Applicant blocks an application instead of guessing a missing answer.

### 7. Try a dry run

```bash
python -m tools workflow run cleaner
```

This shows what Cleaner would change. When it looks right, add `--live`.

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

- **Claude** reads `CLAUDE.md`, skills in `.claude/skills/`, agents in `.claude/agents/`, and commands in `.claude/commands/`.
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
- Mentee pages stay private and hold only what mentoring needs.
- No live meeting recording.
- No messages are sent unless a workflow says so.

## Credits

Six development skills are adapted from [jmo-skills](https://github.com/23jmo/jmo-skills). See `THIRD_PARTY_NOTICES.md`. `collect-visual-feedback` uses the PolyForm Shield 1.0.0 license, not MIT.

## Not Built Yet

These are open on purpose: the final repository name, the scheduler and run times, live meeting recording, Apple Notes output, the Curious Cardinals connection, and personal life folders.
