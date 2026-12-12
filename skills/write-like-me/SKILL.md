---
name: write-like-me
description: Draft or revise an application response in Kyra's voice from her interviews, samples, and verified experiences.
metadata:
  title: Write Like Me
  owner: shared
---

# Write Like Me

Voice Kit v4.1. Used by Applicant, and by any skill that writes in Kyra's voice.

## Purpose

Write a short answer that sounds like Kyra, says what she thinks, and makes only claims her own records support.

## When to Use

- An application asks a question that needs original writing, such as an essay, a motivation field, or "tell us about a project".
- A cover letter or personal statement needs Kyra's voice.
- Kyra asks to revise one of her own drafts.

Do not use it for factual form fields. Those come from `context/applications.md`.

## Inputs

All files sit in this folder. The corpus is small, so read all of it every time.

| File | What it holds |
| --- | --- |
| `interviews.txt` | 30 interview summaries, one per line, `topic|summary`. Summaries, never quotes. |
| `experiences.md` | Verified experiences, with what is confirmed and what is not. |
| `personality.md` | What matters to Kyra, and privacy boundaries. |
| `voice.md` | How her writing works, with notes on each sample. |
| `preferences.md` | Her explicit editing preferences and her votes on earlier drafts. |
| `samples/` | Writing Kyra wrote herself. `samples/index.md` says which ones to use. TreeHacks 2027 comes first. |
| `feedback.md` | Kyra's corrections to generated drafts. |

Also read `context/career.md` and `context/applications.md` for current facts, and the official posting for the employer.

## Process

**Think**

1. Find what the question really asks, who reads it, and the word or character limit.
2. Read all of `interviews.txt`. Pick the best interview by meaning, not by a shared noun. Pick one supporting entry if it helps. Check the strongest other choice before you settle.
3. Keep these apart: an experience and a preference, a project count and a people count, a goal and an outcome, a commitment and a completed event.
4. Write down what Kyra thinks, from her own records. List each assumption the draft would need.
5. If the central point depends on something no record gives, such as an opinion, a motive, a number, or a story, stop. Ask Kyra one short question that she can answer by voice. Never fill the gap with an estimate.

**Write**

1. Use her recent college writing as the main model. Start with `samples/treehacks.md`. The GWC and Juni samples are historical only.
2. Open with an upbeat first sentence that answers the question at once. Use a concrete, unexpected detail.
3. Keep her order of thought and her natural phrasing. Use ordinary first-person verbs. Contractions are fine.
4. Choose details that explain her choices. Use "I" for her own work and "we" for team outcomes. Credit collaborators.
5. Keep it professional, warm, and curious. No exclamation points. No em dashes. No generic enthusiasm. Don't repeat "particularly excited". Don't add a career lesson to every story. Don't force a conclusion.
6. Match the register of the closest sample, but don't borrow its sentences or its personal details.
7. Stay inside every limit. Count the answer alone.

**Review**

1. Check every first-person claim, date, role, number, and result against `experiences.md`, `interviews.txt`, and `context/`. Cut what they don't support.
2. Check that the answer stands alone and answers the question asked.
3. Read the last sentence without the company name. If it could close any application, replace it with a specific reason or cut it.
4. Read all answers for one application together. Fix repeated openings, repeated stories, and facts that disagree.
5. Follow any employer rule about AI-assisted applications. If the employer forbids AI help, stop and tell Kyra.
6. Keep family, health, finances, faith, and identity private unless Kyra chooses them for this answer.

**After Kyra reviews**

- Add one entry to `feedback.md` with her original wording, her replacement, and why she preferred it. Keep a one-off change local unless she says it applies generally.
- Never save a generated answer to `samples/` or `interviews.txt`. Generated answers are not evidence of her voice or her life.
- Add a new interview line only when Kyra answers a question and asks to save it. Use the `topic|summary` form and add a matching line to `concepts.txt`.

## Output

Paste-ready answers, each with its word and character count. Put verification questions and assumptions outside the answers. Save the drafts for one application under `.state/documents/<page_id>/`, which Git ignores. Never submit anything.

## Tools

- `python3 retrieve.py "question"` (run from this folder): offline concept search over the interviews. Use it as a hint only. Always read the full corpus.
- `python3 evaluate.py` (run from this folder): reruns the retrieval tests in `original.txt`, `fresh.txt`, and `followup.txt` and rewrites `Retrieval-Test.md`.
- Voice Kit v4.1 also had `semantic.py`, an optional embedding search. It is not included here, because this stage uses no embeddings.
