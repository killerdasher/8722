"""Produce a reviewable refresh of the existing sealed advisory selection."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen


def fetch(url: str) -> tuple[dict, str]:
    with urlopen(url, timeout=10) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("source too large")
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    selection = {
        "GHSA-j8r2-6x86-q33q": ("PyPI", ["requests"]),
        "GHSA-9wx4-h78v-vm56": ("PyPI", ["requests"]),
        "GHSA-35jh-r3h4-6jhm": ("npm", ["lodash", "lodash-es"]),
        "GHSA-29mw-wpgm-hmr9": ("npm", ["lodash", "lodash-es"]),
    }
    rows = []
    withdrawn = []
    for key, (ecosystem, names) in selection.items():
        url = "https://api.osv.dev/v1/vulns/" + key
        osv, digest = fetch(url)
        github, _ = fetch("https://api.github.com/advisories/" + key)
        if osv["id"] != key or github["ghsa_id"] != key:
            raise ValueError("source identity mismatch")
        if osv.get("withdrawn") or github.get("withdrawn_at"):
            withdrawn.append(key)
            continue
        for name in names:
            (affected,) = [
                a
                for a in osv["affected"]
                if a["package"]["name"] == name
                and a["package"]["ecosystem"] == ecosystem
            ]
            (gh,) = [
                v for v in github["vulnerabilities"] if v["package"]["name"] == name
            ]
            row = {
                "id": key,
                "url": url,
                "source_sha256": digest,
                "modified": osv["modified"],
                "ecosystem": ecosystem,
                "package": name,
                "fixed": gh["first_patched_version"],
                "severity": github["severity"],
                "publisher_url": github["html_url"],
            }
            if ecosystem == "npm":
                (span,) = affected["ranges"]
                lo, hi = span["events"]
                if (
                    span["type"] != "SEMVER"
                    or hi != {"fixed": row["fixed"]}
                    or set(lo) != {"introduced"}
                ):
                    raise ValueError("manual range review required")
                row["introduced"] = lo["introduced"]
            else:
                row["versions"] = sorted(set(affected["versions"]))
                if not row["versions"]:
                    raise ValueError("manual version review required")
            rows.append(row)
    data = (
        json.dumps(
            {"schema": 1, "records": rows, "withdrawn": withdrawn},
            sort_keys=True,
            indent=2,
        )
        + "\n"
    ).encode()
    with args.output.open("xb") as stream:
        stream.write(data)
    print(hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
