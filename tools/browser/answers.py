"""Read truthful, repeatable application answers from context/applications.md.

Format: "- Key: Value" lines. A value of TODO, blank, or "ask" counts as missing,
so the Applicant blocks instead of guessing.
"""

from __future__ import annotations

import re
from pathlib import Path

from ..notion.schema import normalize

MISSING = {"", "todo", "ask", "unknown", "tbd"}

# Form label phrases that map to an answer key. The longest phrase wins,
# so "first name" beats "name".
SYNONYMS = {
    "full name": ["full name", "name", "legal name", "your name"],
    "first name": ["first name", "given name"],
    "last name": ["last name", "family name", "surname"],
    "preferred name": ["preferred name"],
    "email": ["email", "e mail", "email address"],
    "phone": ["phone", "phone number", "mobile"],
    "location": ["location", "city", "current location", "where are you based"],
    "school": ["school", "university", "college", "institution"],
    "degree": ["degree", "major", "field of study"],
    "graduation year": ["graduation year", "expected graduation", "graduation date", "class of"],
    "work authorization": ["authorized to work", "work authorization", "legally authorized",
                           "eligible to work"],
    "sponsorship": ["sponsorship", "require sponsorship", "visa sponsorship"],
    "relocation": ["relocate", "relocation", "willing to relocate"],
    "linkedin": ["linkedin"],
    "github": ["github"],
    "website": ["website", "portfolio", "personal site"],
    "pronouns": ["pronouns"],
    "start date": ["start date", "available to start", "earliest start"],
}

DEMOGRAPHIC_PHRASES = ["gender", "race", "ethnicity", "hispanic", "latino", "veteran",
                       "disability", "sexual orientation", "transgender"]


def parse_answers(path: Path) -> dict[str, str]:
    answers: dict[str, str] = {}
    if not path.exists():
        return answers
    for line in path.read_text().splitlines():
        m = re.match(r"^\s*[-*]\s*([^:]+):\s*(.*)$", line)
        if not m:
            continue
        key, value = normalize(m.group(1)), m.group(2).strip()
        if value.lower() not in MISSING:
            answers[key] = value
    return answers


def answer_key_for(label: str) -> str | None:
    text = f" {normalize(label)} "
    best, best_len = None, 0
    for key, phrases in SYNONYMS.items():
        for phrase in phrases:
            if f" {phrase} " in text and len(phrase) > best_len:
                best, best_len = key, len(phrase)
    return best


def is_demographic(label: str) -> bool:
    text = normalize(label)
    return any(p in text for p in DEMOGRAPHIC_PHRASES)
