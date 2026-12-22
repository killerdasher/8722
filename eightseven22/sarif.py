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


def level_of(obj: dict[str, Any]) -> str | None:
    if "level" not in obj:
        return None
    level = obj["level"]
    if level not in ("error", "warning", "note", "none"):
        raise ValueError("invalid SARIF severity")
    return level


def driver_levels(driver: dict[str, Any]) -> tuple[list[str], dict[str, str | None]]:
    ids: list[str] = []
    levels: dict[str, str | None] = {}
    for item in sequence(driver.get("rules", [])):
        rule = mapping(item)
        identifier = rule.get("id")
        if not isinstance(identifier, str) or not identifier or identifier in levels:
            raise ValueError("invalid driver rule ID")
        ids.append(identifier)
        levels[identifier] = level_of(mapping(rule.get("defaultConfiguration", {})))
    return ids, levels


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
        for invocation in sequence(run.get("invocations", [])):
            if mapping(invocation).get("executionSuccessful") is not True:
                incomplete = True
        ids, levels = driver_levels(driver)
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
            level = level_of(result)
            default_level = None
            if "rule" not in result:
                identifier = result.get("ruleId")
                if identifier is not None and not isinstance(identifier, str):
                    raise ValueError("invalid result rule ID")
                index = result.get("ruleIndex", -1)
                if type(index) is not int or index < -1:
                    raise ValueError("invalid rule index")
                if index >= len(ids) or (
                    index >= 0 and identifier not in (None, ids[index])
                ):
                    incomplete = True
                else:
                    default_level = levels.get(
                        ids[index] if index >= 0 else identifier or ""
                    )
            mapping(result.get("message"))
            key = fingerprint({"context": context, "result": result})
            row = entries.setdefault(
                key,
                {
                    "id": key,
                    "original_level": level,
                    "driver_default_level": default_level,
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
