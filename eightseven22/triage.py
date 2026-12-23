"""Immutable review decisions, explicitly selected for reuse across releases."""

import hashlib
from datetime import UTC, date, datetime
from typing import Any

from .core import encode
from .policy import redact_label


def decide(
    review: dict[str, Any],
    identifier: str,
    number: int,
    action: str,
    reason: str,
    expiry: str,
) -> dict[str, Any]:
    if review.get("kind") != "review" or not 1 <= number <= len(review["findings"]):
        raise ValueError("select an existing finding, numbered from one")
    if (
        not reason.strip()
        or len(reason) > 500
        or date.fromisoformat(expiry) < datetime.now(UTC).date()
    ):
        raise ValueError("invalid reason or expiry")
    finding = review["findings"][number - 1]
    return {
        "schema": 1,
        "kind": "decision",
        "review": identifier,
        "finding": number,
        "fingerprint": hashlib.sha256(encode(finding)).hexdigest(),
        "action": action,
        "reason": redact_label(reason),
        "expires": expiry,
    }


def annotate(
    diff: dict[str, Any], current: dict[str, Any], decisions: list[dict[str, Any]]
) -> None:
    current_ids = {hashlib.sha256(encode(f)).hexdigest() for f in current["findings"]}
    rows = []
    for d in decisions:
        if d.get("kind") != "decision":
            raise ValueError("select a decision record")
        status = (
            "active" if d["fingerprint"] in current_ids else "finding changed or absent"
        )
        if date.fromisoformat(d["expires"]) < datetime.now(UTC).date():
            status = "expired"
        rows.append({**d, "status": status})
    diff["decisions"] = rows
