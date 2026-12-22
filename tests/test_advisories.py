import pytest

from eightseven22 import advisories
from eightseven22.assurance import review


def test_frozen_coverage(tmp_path):
    (tmp_path / "requirements.txt").write_text(
        "Requests==2.31.0\nrequests==2.32.0\nother==2.31.0"
    )
    record = review(tmp_path)
    assert [(f["rule"], f["line"]) for f in record["findings"]] == [
        ("GHSA-9wx4-h78v-vm56", 1)
    ]
    assert (
        record["inventory"][0]["manifest"]["advisory_coverage"]["snapshot"]
        == advisories.SNAPSHOT_SHA256
    )


def test_corrupt_snapshot(monkeypatch):
    monkeypatch.setattr(advisories, "SNAPSHOT_SHA256", "0" * 64)
    with pytest.raises(ValueError, match="integrity"):
        advisories.snapshot()
