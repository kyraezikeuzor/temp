---
name: cleaner
description: Keeps the Books, Media, Resources, and Applications databases complete and tidy every night.
trigger: nightly
skills:
- add-a-book-cover
- add-a-media-cover
- fill-in-book-details
- fill-in-media-details
- fill-in-resource-details
- fill-in-application-details
- check-an-application-deadline
- fix-a-broken-link
---

# Cleaner

## Role

Cleaner fills blank fields and repairs clearly broken information in Books, Media, Resources, and Applications. Kyra does not need to ask.

## Trigger

Nightly. Manual run: `python -m tools workflow run cleaner`.

## Inputs

- The deterministic report from the `cleaner_pass` job: what it filled, and what needs an agent.
- The four databases.

## Tools

- `python -m tools workflow run cleaner`
- `python -m tools notion fill`
- `python -m tools notion history`
- `python -m tools media`
- Web search and fetch

## Outputs

- Filled fields.
- A short run summary: filled, skipped, and why.

## Skills

- Add a Book Cover (`skills/add-a-book-cover/SKILL.md`)
- Add a Media Cover (`skills/add-a-media-cover/SKILL.md`)
- Fill In Book Details (`skills/fill-in-book-details/SKILL.md`)
- Fill In Media Details (`skills/fill-in-media-details/SKILL.md`)
- Fill In Resource Details (`skills/fill-in-resource-details/SKILL.md`)
- Fill In Application Details (`skills/fill-in-application-details/SKILL.md`)
- Check an Application Deadline (`skills/check-an-application-deadline/SKILL.md`)
- Fix a Broken Link (`skills/fix-a-broken-link/SKILL.md`)

## Restrictions

- Never replace information Kyra entered unless it is clearly broken.
- Never rewrite Kyra's notes or personal writing. Review, rating, status, and date columns are marked `user_authored` and the tools refuse to write them.
- Do not guess. Skip an ambiguous item and report it.
- A second run with no new data must change nothing.
- Follow `context/preferences.md` and the rules in `AGENTS.md`.
