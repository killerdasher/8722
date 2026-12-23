"""SemVer precedence for resolved npm versions, excluding build metadata."""

import re

CORE = r"(0|[1-9][0-9]*)"
IDS = r"[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*"
VERSION = re.compile(rf"{CORE}\.{CORE}\.{CORE}(?:-({IDS}))?(?:\+{IDS})?")


def semver(value: str) -> tuple | None:
    match = VERSION.fullmatch(value) if len(value) <= 128 else None
    if not match:
        return None
    major, minor, patch, pre = match.groups()
    parts = []
    for item in pre.split(".") if pre else []:
        if item.isdigit() and len(item) > 1 and item.startswith("0"):
            return None
        parts.append((0, int(item)) if item.isdigit() else (1, item))
    return (int(major), int(minor), int(patch), pre is None, tuple(parts))
