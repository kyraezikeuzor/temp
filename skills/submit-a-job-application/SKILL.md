---
name: submit-a-job-application
description: "Prepare documents, fill the official form, submit it, and record the result in Applications. Use when Kyra asks to apply to or submit an application for an opportunity marked Apply."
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
3. Run Answer Application Questions for every custom question. Preserve the structured statement entries in the answers JSON. Set APPLICANT_EMAIL from Kyra’s private runner settings. Configure PANGRAM_API_KEY there too. Each submitted statement needs a Pangram human fraction of at least 0.95. If a check fails, report the field and reason.
4. Run every application in the Applicant's own persistent browser profile (`applicant.profile_dir`). Use that one runner from start through submission. Do not switch to another browser partway. If a site asks Kyra to sign in, she signs in once in that profile's window, and later runs reuse the session.
5. Run `python -m tools apply <page_id> --mode <mode> --resume <pdf> --cover-letter <pdf> --answers <json>`. Before it fills anything, the tool checks that it can read the résumé as a PDF and upload it. If either fails, it blocks with `preflight_failed`. The tool matches upload fields by label, and a required upload with no file blocks the application. Check the filled screenshot to confirm the right file is in each field. Use `dry-run` until live submission is turned on. Before it submits, it checks that this run put the intended PDF on the employer's résumé control and that the upload finished without an error. A résumé attached earlier under the same file name does not count. If the check fails, it blocks with `resume_not_verified`. It clicks only a button that is plainly the final submission, such as Submit application. If the next action is Continue, Next, or Review, it blocks with `unsupported_step` before clicking, because multi-step forms are not supported yet. It submits once. The tool sets Stage to Applying. After a confirmed submission it sets Stage to Submitted, Status to Active, and the Applied date. If it cannot continue, it sets Stage to Blocked.
6. If the tool returns Blocked, stop. The History field has the reason and a screenshot path.
7. The tool records the result. Add facts it cannot see, such as a confirmation number, with `python -m tools notion history applications <page_id> "<fact>"`. Do not write a separate activity log.
8. In dry-run mode, run write commands without `--live` and report the plan.
9. Never invent qualifications, dates, employment, work authorization, demographic information, or personal facts.

## Local run and verification handoff

Use the existing configured checkout on Kyra’s Mac and its local Python Applicant for routine form fields and uploads. Preserve its private configuration and use the approved résumé. Run one application per request unless Kyra specifies a batch. Call Codex only for requested narrative writing and Pangram for those final statements. An application with only factual questions needs neither call. Keep model output to the result or the exact blocker. If the runner cannot reach the Mac checkout, report that once before spending credits on interactive browser work.

When the employer requests an emailed code, identify the employer, issuing service and application email. Prompt Kyra once: “In your ChatGPT conversation with Gmail connected, ask: Find the latest [service] verification code for my [employer] application sent to [application email]. Enter it on the matching employer verification screen.” A new Codex CLI process does not inherit the ChatGPT Gmail connection. Keep codes out of Notion, logs and application history.

If the verification page is still open, leave it available for Kyra. The current command-line runner closes its browser on exit; if it already exited, say so. Check the existing application or receipt before any retry. Clicking Submit or receiving a verification email alone does not confirm submission.

## Output

Stage Submitted and Status Active with a History entry, or Stage Blocked with a reason.

## Tools

- `python -m tools apply`
- `python -m tools notion history`
- `tools/browser/applicant.py`
