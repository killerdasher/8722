"""Admission rules for stationary local snapshots."""

import os
import re
import stat
import tomllib
from pathlib import Path

LIMIT = 512 * 1024
TOKEN_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_])gh[pousr]_[A-Za-z0-9]{36}(?![A-Za-z0-9_])"
)


def redact_label(text: str) -> str:
    """Strip recognized token values and terminal control characters from display labels."""
    return "".join(
        char if char.isprintable() else " "
        for char in TOKEN_PATTERN.sub("[redacted]", text)
    )


def entry_limit(config: Path | None) -> int:
    if config is None:
        return 5000
    data = tomllib.loads(read(config, limit=4096).decode("utf-8"))
    if (
        set(data) != {"review"}
        or not isinstance(data["review"], dict)
        or set(data["review"]) != {"max_entries"}
    ):
        raise ValueError("unsupported configuration")
    value = data["review"]["max_entries"]
    if type(value) is not int or not 1 <= value <= 5000:
        raise ValueError("invalid entry budget")
    return value


def admit(path: Path, *, allow_missing: bool = False) -> Path:
    path = path.absolute()
    if os.name == "nt" and (
        path.drive.startswith("\\\\") or any(":" in part for part in path.parts[1:])
    ):
        raise ValueError("network, device and alternate-stream paths are unsupported")
    for entry in (*reversed(path.parents), path):
        try:
            info = entry.lstat()
        except FileNotFoundError:
            if allow_missing and ".." not in path.parts:
                break
            raise
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
            raise ValueError("linked path blocked")
    return path.resolve(strict=not allow_missing)


def read(path: Path, *, limit: int = LIMIT) -> bytes:
    path = admit(path)
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        raise ValueError("unsupported file or size")
    with path.open("rb") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise ValueError("source changed")
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("file grew during read")
    return data
