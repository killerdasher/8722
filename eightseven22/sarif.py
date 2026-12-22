"""Read result metadata from a supplied SARIF 2.1.0 file without resolving references."""

import hashlib
import json
from pathlib import Path
from typing import Any

from .core import encode
from .policy import read


def mapping(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected SARIF object")  # noqa: TRY004 - malformed input document
    return value


def sequence(value: Any) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError("expected SARIF array")  # noqa: TRY004
    return value


def fingerprint(value: dict[str, Any]) -> str:
    return hashlib.sha256(encode(value)).hexdigest()


def ingest(path: Path) -> dict[str, Any]:
    raw = read(path)
    doc = mapping(json.loads(raw))
    if doc.get("version") != "2.1.0":
        raise ValueError("unsupported SARIF version")
    entries: dict[str, dict[str, Any]] = {}
    incomplete = False
    count = 0
    for i, obj in enumerate(sequence(doc.get("runs"))):
        run = mapping(obj)
        driver = mapping(mapping(run.get("tool")).get("driver"))
        if not isinstance(driver.get("name"), str):
            raise ValueError("missing scanner")  # noqa: TRY004
        if run.get("externalPropertyFileReferences") or not run.get("results"):
            incomplete = True
        context = fingerprint(
            {
                "driver": driver,
                "bases": run.get("originalUriBaseIds"),
                "artifacts": run.get("artifacts"),
                "run_index": i,
            }
        )
        for j, item in enumerate(sequence(run.get("results", []))):
            count += 1
            if count > 5000:
                raise ValueError("result limit exceeded")
            result = mapping(item)
            level = result.get("level")
            if level is not None and level not in ("error", "warning", "note", "none"):
                raise ValueError("invalid SARIF severity")
            mapping(result.get("message"))
            key = fingerprint({"context": context, "result": result})
            row = entries.setdefault(
                key,
                {
                    "id": key,
                    "original_level": level,
                    "status": "unverified",
                    "pointers": [],
                },
            )
            row["pointers"].append(f"/runs/{i}/results/{j}")
    return {
        "kind": "scanner-import",
        "schema": 1,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "status": "incomplete" if incomplete or not count else "needs review",
        "results": list(entries.values()),
        "source_result_count": count,
    }
