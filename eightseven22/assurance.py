import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Any

from .advisories import SNAPSHOT_SHA256, match_manifest
from .core import encode
from .inventory import manifest_metadata, pinned_requirements
from .policy import TOKEN_PATTERN, admit, read, redact_label

RULES = (
    (
        "8722-TOKEN",
        TOKEN_PATTERN,
        "high",
        "Review this token-shaped string privately. Revoke and replace it if it is a real credential.",
    ),
    (
        "8722-DEBUG",
        re.compile(r"^\s*DEBUG\s*=\s*True\s*(?:#.*)?$"),
        "medium",
        "Check deployment settings and disable production debug output.",
    ),
    (
        "8722-KEY",
        re.compile(r"^-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----$"),
        "high",
        "Inspect key provenance privately and rotate any exposed real key.",
    ),
)
SKIP = {".git", ".venv", "node_modules", "__pycache__"}


def inspect_file(
    name: str, lines: list[str], digest: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    path = Path(name)
    findings: list[dict[str, Any]] = []
    item: dict[str, Any] = {"path": name, "sha256": digest}
    if path.name in {"pyproject.toml", "package-lock.json", "uv.lock"}:
        item["manifest"] = manifest_metadata(path.name, lines)
    if path.name == "requirements.txt":
        item["manifest"] = pinned_requirements(lines)
    if "declarations" in item.get("manifest", {}):
        findings.extend(match_manifest(item["manifest"], name, digest))
        if len(findings) > 5000:
            raise ValueError("finding limit exceeded")
    for number, line in enumerate(lines, 1):
        for rule, pattern, severity, fix in RULES:
            if rule == "8722-DEBUG" and not (
                path.name == "settings.py"
                or (path.parent.name == "settings" and path.suffix == ".py")
            ):
                continue
            if pattern.search(line):
                if len(findings) >= 5000:
                    raise ValueError("finding limit exceeded")
                findings.append(
                    {
                        "rule": rule,
                        "path": name,
                        "line": number,
                        "sha256": digest,
                        "severity": severity,
                        "confidence": "pattern match",
                        "status": "needs review",
                        "remediation": fix,
                        "source_version": "1",
                        "weakness": "CWE-489" if rule == "8722-DEBUG" else None,
                        "cvss": "unscored",
                    }
                )
    return item, findings


class ReviewCache:
    """Each completed file is committed independently and keyed by its current bytes."""

    def __init__(self, db: sqlite3.Connection):
        self.db = db
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS files_v1 (key TEXT PRIMARY KEY, data BLOB NOT NULL, digest TEXT NOT NULL)"
        )

    def inspect(
        self, name: str, lines: list[str], digest: str
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        key = hashlib.sha256(
            encode(
                {
                    "path": name,
                    "digest": digest,
                    "snapshot": SNAPSHOT_SHA256,
                    "rules": 7,
                }
            )
        ).hexdigest()
        row = self.db.execute(
            "SELECT data, digest FROM files_v1 WHERE key=?", (key,)
        ).fetchone()
        if row and hashlib.sha256(row[0]).hexdigest() == row[1]:
            record = json.loads(row[0])
            return record["item"], record["findings"]
        item, findings = inspect_file(name, lines, digest)
        data = encode({"item": item, "findings": findings})
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO files_v1 VALUES (?,?,?)",
                (key, data, hashlib.sha256(data).hexdigest()),
            )
        return item, findings


def review(
    root: Path, cache: ReviewCache | None = None, *, max_entries: int = 5000
) -> dict[str, Any]:
    root = admit(root)
    if not root.is_dir():
        raise ValueError("select a directory")
    findings: list[dict[str, Any]] = []
    inventory = []
    skipped = entries = total = 0
    pending = [root]
    while pending:
        directory = pending.pop()
        with os.scandir(admit(directory)) as listing:
            for entry in listing:
                entries += 1
                if entries > max_entries:
                    raise ValueError("directory entry budget exceeded")
                path = Path(entry.path)
                if entry.name in SKIP:
                    continue
                try:
                    admit(path)
                    if entry.is_dir(follow_symlinks=False):
                        pending.append(path)
                        continue
                    if (
                        path.suffix.lower()
                        not in {
                            ".py",
                            ".toml",
                            ".txt",
                            ".pem",
                            ".env",
                            ".yaml",
                            ".json",
                            ".lock",
                        }
                        and path.name != ".env"
                    ):
                        skipped += 1
                        continue
                    data = read(path)
                    total += len(data)
                    if total > 32 * 1024**2:
                        raise OverflowError("workspace byte budget exceeded")
                    lines = data.decode("utf-8-sig").splitlines()
                except (UnicodeError, ValueError, OSError):
                    skipped += 1
                    continue
                name = redact_label(path.relative_to(root).as_posix())
                digest = hashlib.sha256(data).hexdigest()
                if cache is None:
                    item, matches = inspect_file(name, lines, digest)
                else:
                    item, matches = cache.inspect(name, lines, digest)
                findings.extend(matches)
                if len(findings) > 5000:
                    raise ValueError("finding limit exceeded")
                inventory.append(item)
    return {
        "kind": "review",
        "schema": 1,
        "status": "incomplete"
        if skipped
        or not inventory
        or any(i.get("manifest", {}).get("status") == "incomplete" for i in inventory)
        else "reviewed",
        "skipped": skipped,
        "inventory": sorted(inventory, key=lambda x: x["path"]),
        "findings": sorted(
            findings,
            key=lambda x: (x["path"], x["line"] or 0, x.get("pointer", ""), x["rule"]),
        ),
    }
