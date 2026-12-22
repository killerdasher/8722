"""Match only explicit versions present in the bundled OSV snapshot."""

import hashlib
import json
from importlib.resources import files
from typing import Any

SNAPSHOT_SHA256 = "dfa9951d80e96b2b13e5177e133ef31f935bf3b608435b44db1cdae03152adde"


def snapshot() -> dict[str, Any]:
    raw = files("eightseven22").joinpath("advisory.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SNAPSHOT_SHA256:
        raise ValueError("advisory snapshot failed integrity check")
    return json.loads(raw)


def match_manifest(
    manifest: dict[str, Any], path: str, digest: str
) -> list[dict[str, Any]]:
    source = snapshot()
    affected = set(source["versions"])
    manifest["advisory_coverage"] = {
        "snapshot": SNAPSHOT_SHA256,
        "advisories": [source["id"]],
        "scope": "Exact listed PyPI versions in one frozen advisory.",
    }
    return [
        {
            "rule": source["id"],
            "path": path,
            "sha256": digest,
            "line": pin["line"],
            "severity": source["severity"],
            "cvss": "unscored",
            "status": "needs review",
            "confidence": "Declared version explicitly listed by OSV. Installation and reachability unverified.",
            "source_version": source["modified"],
            "source": source["url"],
            "remediation": f"Review {source['publisher_url']} and select a maintained fixed version. First patched: {source['fixed']}.",
        }
        for pin in manifest["declarations"]
        if pin["name"] == source["package"] and pin["version"] in affected
    ]
