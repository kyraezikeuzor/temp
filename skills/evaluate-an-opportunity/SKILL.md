---
name: evaluate-an-opportunity
description: "Check an opportunity's requirements against Kyra's real background and decide Apply, Review, or Skip with a short reason. Use when Kyra asks if she is eligible, whether she should apply, or if something is a good fit."
metadata:
  title: Evaluate an Opportunity
  owner: recruiter
---

# Evaluate an Opportunity

Used by Recruiter.

## Purpose

Check an opportunity's requirements against Kyra's real background, then decide Apply, Review, or Skip with a short reason.

## When to Use

- Before an opportunity is added or marked Apply.

## Inputs

- Official posting.
- Kyra's resume: https://www.kyraezikeuzor.com/resume.pdf
- `context/career.md`, including Recruiter Guidance.
- `context/applications.md`

## Process

1. List every stated requirement: degree level, graduation year (Kyra expects May 2029), citizenship or work authorization, technical skills, Summer 2027 availability, location, compensation, working conditions, and open status. Classify industry and technical role separately.
2. Mark each one met, not met, or unclear. Use only facts from the context files. Write a short note for the Eligibility field.
3. Decide:
   - Apply: open, eligible, a strong fit, and the application can be done truthfully.
   - Review: a good fit with an open question, such as an unclear requirement or an essay that needs Kyra.
   - Skip: closed, a hard requirement not met, or a weak fit. Do not skip solely because the industry is outside healthcare, biology, or AI.
4. Give the reason in one or two sentences.

## Output

An eligibility note, one decision, and its reason.

## Tools

- Context files
