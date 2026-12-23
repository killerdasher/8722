"""Build a question-centered dossier from immutable local case references."""

import hashlib
import re
from pathlib import Path
from typing import Any

from .core import load
from .policy import read, redact_label


def verify_source(store: Path, identifier: str, source: Path) -> dict[str, str]:
    record = load(store, identifier)
    if record.get("kind") not in {"document", "observation", "scanner-import"}:
        raise ValueError("select a single-source case")
    expected = record.get("sha256")
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("case has no valid source fingerprint")
    digest = hashlib.sha256(read(source)).hexdigest()
    return {
        "run_id": identifier,
        "check": "source byte identity",
        "status": "match" if digest == expected else "mismatch",
        "expected_sha256": expected,
        "observed_sha256": digest,
    }


def dossier(
    store: Path,
    question: str,
    ids: list[str],
    contradiction: str | None,
    interpretation: str | None = None,
    alternative: str | None = None,
) -> dict[str, Any]:
    if not question.strip() or len(question) > 500 or not 1 <= len(ids) <= 100:
        raise ValueError("invalid question or evidence count")
    if any(
        note and len(note) > 1000
        for note in (contradiction, interpretation, alternative)
    ):
        raise ValueError("note too long")
    sources = []
    observations = []
    seen_content: set[str] = set()
    seen_origins: set[str] = set()
    for identifier in sorted(set(ids)):
        record = load(store, identifier)
        if record.get("kind") not in ("observation", "document"):
            raise ValueError("research evidence required")
        digest = record["sha256"]
        origin = record["canonical_url"]
        repeated = digest in seen_content or (
            origin != "unspecified" and origin in seen_origins
        )
        seen_content.add(digest)
        seen_origins.add(origin)
        sources.append(
            {
                "id": identifier,
                "publisher": record["publisher"],
                "title": record["title"],
                "url": origin,
                "sha256": digest,
                "citation": record["citation"],
                "duplicate_content_or_origin": repeated,
                "status": record["status"],
                "observed": record.get(
                    "publication_or_observation_date", "unspecified"
                ),
                "retrieved": record.get("retrieved", "unspecified"),
            }
        )
        if record["kind"] == "observation":
            observations.append(
                {
                    "source_id": identifier,
                    "statement": record["observation"],
                    "basis": "Publisher response field",
                    "citation": record["citation"],
                }
            )
    return {
        "schema": 1,
        "kind": "dossier",
        "status": "needs review",
        "question": redact_label(question),
        "scope": "Supplied local evidence records",
        "sources": sources,
        "observations": observations,
        "contradiction_note": redact_label(contradiction) if contradiction else None,
        "conclusions": [
            {
                "statement": redact_label(interpretation),
                "source_ids": sorted(set(ids)),
                "status": "operator interpretation; unverified",
            }
        ]
        if interpretation
        else [],
        "competing_explanations": [redact_label(alternative)] if alternative else [],
        "limitations": [
            "Matching bytes or canonical URLs can indicate repeated evidence.",
            "Different publishers may repeat the same upstream claim.",
            "Causal explanations and independent corroboration require human review.",
        ],
    }
