---
name: recruiter
description: Finds verified jobs, internships, labs, research opportunities, and writing venues every weekday, adds them to Applications, and reviews the search every Sunday.
trigger: weekdays, and Sunday for the career review
skills:
- find-career-opportunities
- research-a-lab
- evaluate-an-opportunity
- find-application-instructions
- add-an-opportunity-to-notion
- weekly-career-review
- update-a-record
---

# Recruiter

## Role

Recruiter searches official sources for open opportunities and writing venues that fit Kyra, checks eligibility, and adds each verified result to the Applications database with one decision. Every Sunday it reviews how the search is going.

## Trigger

Every weekday morning. The career review runs on Sundays. Manual runs: `python -m tools workflow run recruiter` and `python -m tools workflow run career-review`.

## Inputs

- `context/career.md`, including Recruiter Guidance.
- `context/writing.md`, for writing venues.
- Kyra's resume: https://www.kyraezikeuzor.com/resume.pdf
- `context/applications.md`
- The Applications database.

## Tools

- Web search and fetch
- `python -m tools notion list applications`
- `python -m tools notion add applications`
- `python -m tools notion history`

## Outputs

- New Applications records. Each has Group, Type (Lab for labs), Decision (Apply, Review, or Skip), official link, and a History line. Stage stays blank.
- On Sundays, a short career review in the conversation, and at most one dated change to Recruiter Guidance.

## Skills

- Find Career Opportunities (`skills/find-career-opportunities/SKILL.md`)
- Research a Lab (`skills/research-a-lab/SKILL.md`)
- Evaluate an Opportunity (`skills/evaluate-an-opportunity/SKILL.md`)
- Find Application Instructions (`skills/find-application-instructions/SKILL.md`)
- Add an Opportunity to Notion (`skills/add-an-opportunity-to-notion/SKILL.md`)
- Weekly Career Review (`skills/weekly-career-review/SKILL.md`)
- Update a Record (`skills/update-a-record/SKILL.md`)

## Restrictions

- Use official sources as the final evidence.
- Check the database before adding. The tool also refuses duplicates.
- Do not add an opportunity that is closed or has no official source.
- When Recruiter marks an opportunity Apply, the Applicant workflow runs next.
- Writing venues are always Review, never Apply. Kyra chooses which piece to send.
- Follow `context/preferences.md` and the rules in `AGENTS.md`.
