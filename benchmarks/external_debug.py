"""Evaluate a pinned, externally authored Django settings layout. Explicit network run."""

import json
import tempfile
import time
import tracemalloc
import urllib.request
from pathlib import Path

from eightseven22.assurance import review

REVISION = "ecbbaea8c251d96261135978376ce657f9300b4b"
LABELS = {"base.py": [29], "dev.py": [3], "production.py": []}


def main() -> None:
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        directory = root / "bakerydemo/settings"
        directory.mkdir(parents=True)
        expected = set()
        for name, numbers in LABELS.items():
            url = f"https://raw.githubusercontent.com/wagtail/bakerydemo/{REVISION}/bakerydemo/settings/{name}"
            with urllib.request.urlopen(url, timeout=10) as response:
                raw = response.read(524289)
            if len(raw) > 524288:
                raise ValueError("unexpected fixture size")
            (directory / name).write_bytes(raw)
            expected.update((f"bakerydemo/settings/{name}", n) for n in numbers)
        tracemalloc.start()
        start = time.perf_counter()
        record = review(root)
        elapsed = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        found = {
            (f["path"], f["line"])
            for f in record["findings"]
            if f["rule"] == "8722-DEBUG"
        }
        print(
            json.dumps(
                {
                    "revision": REVISION,
                    "files": 3,
                    "tp": len(found & expected),
                    "fp": len(found - expected),
                    "fn": len(expected - found),
                    "seconds": elapsed,
                    "peak_python_bytes": peak,
                }
            )
        )


if __name__ == "__main__":
    main()
