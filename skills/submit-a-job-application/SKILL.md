---
name: submit-a-job-application
description: Prepare documents, fill the official application form, submit it, and record the result in the Applications database.
metadata:
  title: Submit a Job Application
  owner: applicant
---

# Submit a Job Application

Used by Applicant.

## Purpose

Prepare documents, fill the official application form, submit it, and record the result in the Applications database.

## When to Use

- An Applications record has Decision `Apply` and no Stage.

## Inputs

- Applications record.
- `context/resume.sh`
- `context/applications.md`
- `context/writing.md`

## Process

1. Read the official posting and the Application Instructions field.
2. Run Tailor a Resume and, when needed, Write a Cover Letter.
3. Run Answer Application Questions for every custom question. Save the answers as a JSON file of label to answer.
4. Run `python -m tools apply <page_id> --mode <mode> --resume <pdf> --cover-letter <pdf> --answers <json>`. Use `dry-run` until live submission is turned on. The tool sets Stage to Applying. After a confirmed submission it sets Stage to Submitted, Status to Active, and the Applied date. If it cannot continue, it sets Stage to Blocked.
5. If the tool returns Blocked, stop. The History field has the reason and a screenshot path.
6. Never invent qualifications, dates, employment, work authorization, demographic information, or personal facts.

## Output

Stage Submitted and Status Active with a History entry, or Stage Blocked with a reason.

## Tools

- `python -m tools apply`
- `tools/browser/applicant.py`
