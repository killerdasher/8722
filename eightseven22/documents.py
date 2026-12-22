"""Local indexing of an explicitly supplied public document."""

import hashlib
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .policy import read, redact_label


def inspect_document(
    path: Path, publisher: str, url: str, term: str | None
) -> dict[str, Any]:
    if len(publisher) > 200 or len(url) > 1500:
        raise ValueError("metadata limit exceeded")
    if url != "unspecified":
        parts = urlsplit(url)
        if (
            parts.scheme != "https"
            or not parts.hostname
            or parts.username
            or parts.password
            or parts.query
            or parts.fragment
        ):
            raise ValueError("supply canonical HTTPS URL without credentials or query")
    if term is not None and not re.fullmatch(r"[\w -]{1,80}", term):
        raise ValueError("invalid literal search term")
    suffix = path.suffix.lower()
    if suffix not in (".md", ".txt", ".pdf"):
        raise ValueError("unsupported document format")
    raw = read(path)
    record: dict[str, Any] = {
        "schema": 1,
        "kind": "document",
        "title": redact_label(path.name),
        "publisher": redact_label(publisher),
        "canonical_url": redact_label(url),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "citation": "whole document",
        "status": "unverified",
        "confidence": "Local fingerprint. Operator-supplied origin requires verification.",
    }
    if suffix == ".pdf":
        if not raw.startswith(b"%PDF-") or term:
            raise ValueError("invalid PDF or unsupported text query")
        record.update(status="incomplete", extraction="PDF fingerprint only")
        return record
    lines = raw.decode("utf-8-sig").splitlines()
    record.update(lines=len(lines), extraction="UTF-8 line index")
    if not any(line.strip() for line in lines):
        record["status"] = "incomplete"
    if term:
        if not term.strip():
            raise ValueError("empty search term")
        matched = [
            i for i, line in enumerate(lines, 1) if term.casefold() in line.casefold()
        ]
        record.update(
            term=redact_label(term),
            match_count=len(matched),
            matching_lines=matched[:100],
            citation_limit=100,
        )
    return record
