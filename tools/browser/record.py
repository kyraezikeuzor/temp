"""Write an application run result back to the Applications database."""

from __future__ import annotations

from datetime import date

from ..errors import Blocked
from ..notion.records import Record, Table

# Stage tracks the Applicant's progress. Stage Submitted with Status Active means
# Kyra applied and is waiting for a decision.
OWNED = ("stage", "status", "applied")


def mark_applying(table: Table, record: Record) -> None:
    table.set_fields(record, {"stage": "Applying"}, owned=OWNED)


def record_result(table: Table, record: Record, state, documents: dict[str, str]) -> str:
    """Return the new Stage. Submitted only after a confirmed submission."""
    docs = ", ".join(f"{k}: {v}" for k, v in documents.items() if v) or "none"
    if state.step == "confirmed":
        table.set_fields(record, {"stage": "Submitted", "status": "Active",
                                  "applied": date.today().isoformat()}, owned=OWNED)
        table.append_history(record, f"Applied. Confirmation: \"{state.confirmation}\". "
                                     f"Documents: {docs}. Screenshot: {state.screenshots[-1]}")
        return "Submitted"
    if state.step == "blocked" and state.blocked:
        b = state.blocked
        where = f" Field: {b['field']}." if b.get("field") else ""
        table.set_fields(record, {"stage": "Blocked"}, owned=OWNED)
        table.append_history(record, f"Blocked ({b['reason']}): {b['message']}.{where} "
                                     f"Screenshot: {b.get('screenshot') or 'none'}")
        return "Blocked"
    table.append_history(record, f"Dry run filled {len(state.filled)} fields. Not submitted. "
                                 f"Screenshot: {state.screenshots[-1] if state.screenshots else 'none'}")
    # A dry run changes nothing, so clear the Applying stage it set.
    if record.get("stage") == "Applying":
        table.set_fields(record, {"stage": None}, owned=OWNED)
    return record.get("stage") or ""


def blocked_from_error(state, error: Blocked) -> None:
    state.step = "blocked"
    state.blocked = {"reason": error.reason, "message": error.message, **error.details}
