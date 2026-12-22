"""Handwritten synthetic per-rule examples. Run with python -m benchmarks.labels."""

import tempfile
from pathlib import Path

from eightseven22.assurance import review

cases = {
    "8722-DEBUG": (
        "settings.py",
        ["DEBUG = True", "DEBUG=True # sample"],
        ["DEBUG=False", "# DEBUG=True"],
    ),
    "8722-KEY": (
        "demo.pem",
        ["-----BEGIN PRIVATE KEY-----", "-----BEGIN EC PRIVATE KEY-----"],
        ["-----BEGIN CERTIFICATE-----", "-----END PRIVATE KEY-----"],
    ),
    "8722-TOKEN": (
        "config.txt",
        ["ghp_" + "X" * 36, "token='gho_" + "Y" * 36 + "'"],
        ["ghp_example", "ghp_" + "X" * 37],
    ),
    "GHSA-9wx4-h78v-vm56": (
        "requirements.txt",
        ["requests==2.31.0", "Requests==2.30.0"],
        ["requests==2.32.0", "other==2.31.0"],
    ),
}
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    for rule, (name, positives, negatives) in cases.items():
        stats = {"TP": 0, "TN": 0, "FP": 0, "FN": 0}
        for expected, texts in ((True, positives), (False, negatives)):
            for text in texts:
                (root / name).write_text(text, encoding="utf8")
                found = any(f["rule"] == rule for f in review(root)["findings"])
                stats[
                    ("T" if expected == found else "F") + ("P" if found else "N")
                ] += 1
        (root / name).unlink()
        print(rule, stats)
        assert not stats["FP"] and not stats["FN"]
