from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = {
    "ticket_id",
    "title",
    "expected_behavior",
    "actual_behavior",
}


class TicketValidationError(ValueError):
    pass


def read_ticket(ticket_path: str) -> dict[str, Any]:
    path = Path(ticket_path)
    if not path.exists():
        raise FileNotFoundError(f"Ticket file does not exist: {ticket_path}")

    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    missing = REQUIRED_FIELDS - set(payload.keys())
    if missing:
        fields = ", ".join(sorted(missing))
        raise TicketValidationError(f"Ticket JSON missing required fields: {fields}")

    return payload
