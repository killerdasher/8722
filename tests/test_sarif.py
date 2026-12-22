import json

import pytest

from eightseven22.sarif import ingest


def test_import(tmp_path):
    p = tmp_path / "external.sarif"
    row = {"ruleId": "demo", "level": "note", "message": {"text": "private sample"}}
    run = {"tool": {"driver": {"name": "sample"}}, "results": [row, row]}
    p.write_text(json.dumps({"version": "2.1.0", "runs": [run]}))
    case = ingest(p)
    assert case["source_result_count"] == 2
    assert len(case["results"]) == 1
    assert case["results"][0]["original_level"] == "note"
    assert len(case["results"][0]["pointers"]) == 2
    assert "private sample" not in json.dumps(case)


@pytest.mark.parametrize("data", ["{", "[]", '{"version":"2.1.0","runs":{}}'])
def test_malformed(tmp_path, data):
    p = tmp_path / "bad"
    p.write_text(data)
    with pytest.raises(ValueError):
        ingest(p)
