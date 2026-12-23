import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

from .policy import read


def encode(record: dict[str, Any]) -> bytes:
    return json.dumps(record, sort_keys=True, ensure_ascii=False, indent=2).encode()


def save(store: Path, record: dict[str, Any]) -> str:
    data = encode(record)
    if len(data) > 16 * 1024**2:
        raise ValueError("case size limit exceeded")
    identifier = hashlib.sha256(data).hexdigest()
    store.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=store, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        os.replace(temporary, store / identifier)
    finally:
        temporary.unlink(missing_ok=True)
    return identifier


def load(store: Path, identifier: str) -> dict[str, Any]:
    if not re.fullmatch("[0-9a-f]{64}", identifier):
        raise ValueError("invalid run ID")
    data = read(store / identifier, limit=16 * 1024**2)
    if hashlib.sha256(data).hexdigest() != identifier:
        raise ValueError("case integrity check failed")
    result = json.loads(data)
    if not isinstance(result, dict) or result.get("schema") != 1:
        raise ValueError("unsupported schema")
    return result


def restore(store: Path, exported: Path, expected_id: str) -> str:
    """Restore one exported case against an independently retained original run ID."""
    if not re.fullmatch("[0-9a-f]{64}", expected_id):
        raise ValueError("invalid expected ID")
    record = json.loads(read(exported, limit=16 * 1024**2).decode("utf-8-sig"))
    if (
        not isinstance(record, dict)
        or record.get("schema") != 1
        or hashlib.sha256(encode(record)).hexdigest() != expected_id
    ):
        raise ValueError("backup does not match original case")
    return save(store, record)


def compare(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    diff: dict[str, Any] = {
        "changed_fields": sorted(
            k for k in before.keys() | after.keys() if before.get(k) != after.get(k)
        )
    }
    if before.get("kind") == after.get("kind") == "review":

        def index(
            case: dict[str, Any],
        ) -> dict[tuple[str, str, int, str], dict[str, Any]]:
            return {
                (f["rule"], f["path"], f["line"] or 0, f.get("pointer", "")): f
                for f in case["findings"]
            }

        old, new = index(before), index(after)
        diff.update(
            added=[new[k] for k in sorted(new.keys() - old.keys())],
            removed=[old[k] for k in sorted(old.keys() - new.keys())],
            changed=[
                {"before": old[k], "after": new[k]}
                for k in sorted(old.keys() & new.keys())
                if old[k] != new[k]
            ],
        )
    return diff
