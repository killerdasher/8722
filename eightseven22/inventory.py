"""Inventory a conservative subset of requirements.txt without resolving packages."""

import json
import re
import tomllib
from typing import Any

from .policy import TOKEN_PATTERN
from .versions import semver

PIN = re.compile(
    r"([A-Za-z0-9](?:[A-Za-z0-9._-]{0,198}[A-Za-z0-9])?)\s*==\s*([0-9]+(?:\.[0-9]+){0,9})"
)


def pinned_requirements(lines: list[str]) -> dict[str, Any]:
    packages = []
    unsupported = 0
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        declaration = re.split(r"\s+#", line, maxsplit=1)[0]
        match = PIN.fullmatch(declaration)
        if match is None or TOKEN_PATTERN.search(declaration):
            unsupported += 1
            continue
        packages.append(
            {
                "name": re.sub(r"[-_.]+", "-", match[1]).lower(),
                "version": match[2],
                "line": number,
            }
        )
        if len(packages) > 2000:
            raise ValueError("manifest entry limit exceeded")
    return {
        "ecosystem": "PyPI",
        "declarations": packages,
        "unsupported_lines": unsupported,
        "status": "incomplete" if unsupported or not packages else "reviewed",
    }


def manifest_metadata(name: str, lines: list[str]) -> dict[str, Any]:
    """Retain package identifiers, numeric versions and structural citation pointers."""
    rows: list[dict[str, str]] = []
    unsupported = 0
    ecosystem = "npm" if name == "package-lock.json" else "PyPI"
    try:
        if name == "package-lock.json":
            lock = json.loads("\n".join(lines))
            if lock.get("lockfileVersion") not in (2, 3):
                raise ValueError("unsupported lock format")
            for path, obj in lock["packages"].items():
                if not path:
                    continue
                match = re.fullmatch(
                    r"(?:node_modules/(?:@[a-z0-9._-]+/)?[a-z0-9._-]+/)*node_modules/((?:@[a-z0-9._-]+/)?[a-z0-9._-]+)",
                    path,
                )
                version = obj.get("version")
                if (
                    not match
                    or TOKEN_PATTERN.search(path)
                    or obj.get("link")
                    or obj.get("name", match[1]) != match[1]
                    or not isinstance(version, str)
                    or semver(version) is None
                ):
                    unsupported += 1
                    continue
                rows.append(
                    {
                        "name": match[1],
                        "version": version,
                        "pointer": "/packages/" + path.replace("/", "~1"),
                    }
                )
        elif name == "uv.lock":
            doc = tomllib.loads("\n".join(lines))
            if doc.get("version") != 1 or not isinstance(doc.get("package"), list):
                raise ValueError("unsupported uv lock format")
            for i, pkg in enumerate(doc["package"]):
                if (
                    pkg.get("source", {}).get("registry", "").rstrip("/")
                    != "https://pypi.org/simple"
                ):
                    unsupported += 1
                    continue
                pin = PIN.fullmatch(f"{pkg['name']}=={pkg['version']}")
                if not pin or TOKEN_PATTERN.search(pin[1]):
                    unsupported += 1
                    continue
                rows.append(
                    {
                        "name": re.sub(r"[-_.]+", "-", pin[1]).lower(),
                        "version": pin[2],
                        "pointer": f"package[{i}]",
                    }
                )
        else:
            doc = tomllib.loads("\n".join(lines))
            dependencies = doc.get("project", {}).get("dependencies", [])
            if not isinstance(dependencies, list):
                raise ValueError("invalid dependencies")
            for i, declaration in enumerate(dependencies):
                pin = (
                    PIN.fullmatch(declaration) if isinstance(declaration, str) else None
                )
                if not pin or TOKEN_PATTERN.search(declaration):
                    unsupported += 1
                    continue
                rows.append(
                    {
                        "name": re.sub(r"[-_.]+", "-", pin[1]).lower(),
                        "version": pin[2],
                        "pointer": f"project.dependencies[{i}]",
                    }
                )
    except (ValueError, AttributeError, TypeError, KeyError, RecursionError):
        return {
            "ecosystem": ecosystem,
            "status": "incomplete",
            "reason": "Unsupported or malformed manifest",
        }
    if len(rows) > 2000:
        raise ValueError("manifest entry limit exceeded")
    return {
        "ecosystem": ecosystem,
        "status": "incomplete" if unsupported or not rows else "reviewed",
        "declarations": rows,
        "unsupported_entries": unsupported,
        "scope": "Supported numeric package declarations",
    }
