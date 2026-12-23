"""Offline transfer of a dossier and its referenced immutable case records."""

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .core import encode, load, save
from .policy import admit, read

LIMIT = 16 * 1024**2


def source_ids(case: dict[str, Any]) -> set[str]:
    rows = case.get("sources")
    if (
        case.get("kind") != "dossier"
        or not isinstance(rows, list)
        or not 1 <= len(rows) <= 100
    ):
        raise ValueError("expected a bounded dossier")
    ids = set()
    for row in rows:
        identifier = row.get("id") if isinstance(row, dict) else None
        if not isinstance(identifier, str) or not re.fullmatch(
            "[a-f0-9]{64}", identifier
        ):
            raise ValueError("invalid evidence ID")
        ids.add(identifier)
    return ids


def pack(store: Path, root: str, destination: Path) -> None:
    case = load(store, root)
    records = {root: case}
    size = len(encode(case))
    for identifier in sorted(source_ids(case)):
        record = load(store, identifier)
        if record.get("kind") not in ("observation", "document"):
            raise ValueError("unexpected evidence kind")
        size += len(encode(record))
        if size > LIMIT:
            raise ValueError("bundle too large")
        records[identifier] = record
    data = json.dumps(
        {"format": "8722-dossier-1", "root": root, "records": records},
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode()
    if len(data) > LIMIT:
        raise ValueError("bundle too large")
    destination = admit(destination, allow_missing=True)
    with destination.open("xb") as stream:
        try:
            stream.write(data)
            stream.flush()
        except BaseException:
            stream.close()
            destination.unlink(missing_ok=True)
            raise


def unpack(store: Path, path: Path, expected: str) -> int:
    obj = json.loads(read(path, limit=LIMIT))
    if (
        not isinstance(obj, dict)
        or obj.get("format") != "8722-dossier-1"
        or obj.get("root") != expected
    ):
        raise ValueError("bundle root mismatch")
    records = obj.get("records")
    if (
        not isinstance(records, dict)
        or not 2 <= len(records) <= 101
        or not isinstance(records.get(expected), dict)
    ):
        raise ValueError("invalid record set")
    ids = source_ids(records[expected])
    if expected in ids or set(records) != ids | {expected}:
        raise ValueError("missing or unrelated records")
    for identifier, record in records.items():
        if (
            not isinstance(record, dict)
            or record.get("schema") != 1
            or hashlib.sha256(encode(record)).hexdigest() != identifier
        ):
            raise ValueError("invalid case digest")
        if identifier in ids and record.get("kind") not in ("observation", "document"):
            raise ValueError("invalid evidence kind")
    # Publish the root last so a newly restored dossier always has all its sources.
    for identifier in [*sorted(ids), expected]:
        save(store, records[identifier])
    return len(records)
