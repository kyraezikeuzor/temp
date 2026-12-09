---
name: recruiter
description: Finds verified jobs, internships, labs, and research opportunities every weekday and adds them to Applications.
trigger: weekdays
skills:
- find-career-opportunities
- research-a-lab
- check-my-eligibility
- evaluate-an-opportunity
- find-application-instructions
- add-an-opportunity-to-notion
---

# Recruiter

## Role

Recruiter searches official sources for open opportunities that fit Kyra, checks eligibility, and adds each verified result to the Applications database with one decision.

## Trigger

Every weekday morning. Manual run: `python -m tools workflow run recruiter`.

## Inputs

- `context/career.md`, including Recruiter Guidance from Advisor.
- `context/resume.sh`
- `context/applications.md`
- The Applications database.

## Tools

- Web search and fetch
- `python -m tools notion list applications`
- `python -m tools notion add applications`
- `python -m tools notion history`

## Outputs

- New Applications records. Each has Group, Type (Lab for labs), Decision (Apply, Review, or Skip), official link, and a History line. Stage stays blank.

## Skills

- Find Career Opportunities (`skills/find-career-opportunities/SKILL.md`)
- Research a Lab (`skills/research-a-lab/SKILL.md`)
- Check My Eligibility (`skills/check-my-eligibility/SKILL.md`)
- Evaluate an Opportunity (`skills/evaluate-an-opportunity/SKILL.md`)
- Find Application Instructions (`skills/find-application-instructions/SKILL.md`)
- Add an Opportunity to Notion (`skills/add-an-opportunity-to-notion/SKILL.md`)

## Restrictions

- Use official sources as the final evidence.
- Check the database before adding. The tool also refuses duplicates.
- Do not add an opportunity that is closed or has no official source.
- When Recruiter marks an opportunity Apply, the Applicant workflow runs next.
- Follow `context/preferences.md` and the rules in `AGENTS.md`.
