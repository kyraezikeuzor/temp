---
name: upload-my-handwritten-notes
description: Save phone scans of paper notes to the correct Obsidian class folder with a searchable transcription.
metadata:
  title: Upload My Handwritten Notes
  owner: teacher
  command: /notes
---

# Upload My Handwritten Notes

Used by Teacher. Command: `/notes`.

## Purpose

Save phone scans of paper notes to the correct Obsidian class folder with a searchable transcription.

## When to Use

- Kyra runs `/notes` with photos or scans.

## Inputs

- Phone photos or scans of notebook pages.
- Class, date, and topic, when known.

## Process

1. Find the class, date, and topic from the pages. Ask when any of them is unclear. Do not guess.
2. Crop, deskew, clean, and order the pages. Keep the original handwriting.
3. Save the images in the class folder's attachments.
4. Create `YYYY-MM-DD Topic.md` with the images and a transcription beside or below them.
5. Mark words you cannot read as `[unclear]`.
6. Do not recreate the scans with the handwriting tool. That tool is for generated content that should appear in Kyra's handwriting.

## Output

A searchable note with the original scans.

## Tools

- Image tools
- Obsidian vault folder
