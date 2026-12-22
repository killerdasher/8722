import hashlib
import json
from pathlib import Path

import pytest

from eightseven22.assurance import review
from eightseven22.core import load, save
from eightseven22.policy import LIMIT
from eightseven22.reports import render


def test_fixture_repeatability(tmp_path):
    result = review(Path("fixtures"))
    assert [(f["path"], f["line"]) for f in result["findings"]] == [
        ("positive/settings.py", 1)
    ]
    identifier = save(tmp_path, result)
    assert save(tmp_path, review(Path("fixtures"))) == identifier
    assert load(tmp_path, identifier) == result
    assert len(json.loads(render(result, "sarif"))["runs"][0]["results"]) == 1


def test_marker_redaction(tmp_path):
    (tmp_path / "sample.pem").write_text("-----BEGIN PRIVATE KEY-----\nsynthetic-value")
    record = review(tmp_path)
    assert record["findings"][0]["rule"] == "8722-KEY"
    for fmt in ("sarif", "json", "html", "markdown"):
        assert "synthetic-value" not in render(record, fmt)


def test_limits(tmp_path):
    (tmp_path / "large.txt").write_bytes(b"A" * (LIMIT + 1))
    (tmp_path / "archive.zip").write_bytes(b"example")
    result = review(tmp_path)
    assert result["skipped"] == 2 and result["status"] == "incomplete"


def test_html():
    assert "<script>" not in render({"title": "<script>"}, "html")


def test_integrity(tmp_path):
    identifier = hashlib.sha256(b"test").hexdigest()
    (tmp_path / identifier).write_bytes(b"changed")
    with pytest.raises(ValueError):
        load(tmp_path, identifier)
    with pytest.raises(ValueError):
        load(tmp_path, "../something")


def test_junction(tmp_path):
    import os
    import subprocess

    root = tmp_path / "root"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (outside / "settings.py").write_text("DEBUG = True")
    link = root / "link"
    if os.name == "nt":
        subprocess.run(
            ["cmd", "/d", "/c", "mklink", "/J", str(link), str(outside)], check=True
        )
    else:
        link.symlink_to(outside, target_is_directory=True)
    assert review(root)["inventory"] == []
    from eightseven22.policy import admit

    with pytest.raises(ValueError, match="linked path"):
        admit(link / "new-store", allow_missing=True)
    assert admit(outside / "new-store", allow_missing=True) == outside / "new-store"
    case = {"kind": "document", "schema": 1}
    identifier = save(outside, case)
    with pytest.raises(ValueError, match="linked path"):
        load(link, identifier)
