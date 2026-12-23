"""Match only explicit versions present in the bundled OSV snapshot."""

import hashlib
import json
from importlib.resources import files
from typing import Any

SNAPSHOT_SHA256 = "9fd61270ff284c3bdce8067583671cae1b20df8eafebee0489c8be8b8a05fed3"


def snapshot() -> dict[str, Any]:
    raw = files("eightseven22").joinpath("advisory.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SNAPSHOT_SHA256:
        raise ValueError("advisory snapshot failed integrity check")
    return json.loads(raw)


def match_manifest(
    manifest: dict[str, Any], path: str, digest: str
) -> list[dict[str, Any]]:
    records = [
        r for r in snapshot()["records"] if r["ecosystem"] == manifest["ecosystem"]
    ]
    manifest["advisory_coverage"] = {
        "snapshot": SNAPSHOT_SHA256,
        "advisories": sorted({r["id"] for r in records}),
        "scope": "Selected frozen advisories and supported numeric versions only.",
    }
    findings = []
    for source in records:
        versions = set(source.get("versions", []))
        for pin in manifest["declarations"]:
            if pin["name"] != source["package"]:
                continue
            if source["ecosystem"] == "npm":
                version = numeric_version(pin["version"])
                affected = (
                    numeric_version(source["introduced"])
                    <= version
                    < numeric_version(source["fixed"])
                )
            else:
                affected = pin["version"] in versions
            if affected:
                findings.append(
                    {
                        "rule": source["id"],
                        "path": path,
                        "sha256": digest,
                        "line": pin.get("line"),
                        "severity": source["severity"],
                        **({"pointer": pin["pointer"]} if "pointer" in pin else {}),
                        "cvss": "unscored",
                        "status": "needs review",
                        "confidence": "Declared version matches frozen advisory. Installation and reachability unverified.",
                        "source_version": source["modified"],
                        "source": source["url"],
                        "remediation": f"Review {source['publisher_url']} and select a maintained fixed version. First patched: {source['fixed']}.",
                    }
                )
    return findings


def numeric_version(value: str) -> tuple[int, ...]:
    return tuple(int(part) for part in value.split("."))
