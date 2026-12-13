"""Prepare application packets without requiring an AI API."""

import json
from pathlib import Path
from datetime import datetime


def prepare_packet(record, resume, root):
    root = Path(root)
    resume = Path(resume).expanduser().resolve()

    if not resume.is_file():
        raise FileNotFoundError(resume)

    folder = root / ".state" / "packets" / record.id
    folder.mkdir(parents=True, exist_ok=True)

    packet = {
        "application_id": record.id,
        "role": record.get("role"),
        "company": record.get("group"),
        "url": record.get("link"),
        "description": record.get("description"),
        "eligibility": record.get("eligibility"),
        "instructions": record.get("instructions"),
        "deadline": record.get("deadline"),
        "resume": str(resume),
        "prepared_at": datetime.now().isoformat(),
        "status": "needs_review"
    }

    (folder / "packet.json").write_text(
        json.dumps(packet, indent=2)
    )

    answers = folder / "answers.json"
    if not answers.exists():
        answers.write_text("{}\n")

    return folder


def main():
    import argparse
    from ..config import Config
    from ..notion.connect import open_table
    from ..notion.records import WritePlan

    parser = argparse.ArgumentParser()
    parser.add_argument("page_id")
    parser.add_argument("--resume", required=True)
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[2]
    config = Config.load(root / 'config.yaml')
    table = open_table(
        config,
        "applications",
        WritePlan(dry_run=True)
    )

    record = next(
        (r for r in table.all() if r.id == args.page_id),
        None
    )

    if record is None:
        raise SystemExit("Application not found")

    folder = prepare_packet(record, args.resume, root)
    print((folder / "packet.json").read_text())


if __name__ == "__main__":
    main()
