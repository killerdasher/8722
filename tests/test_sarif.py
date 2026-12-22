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


def test_partial_run_keeps_explicit_and_driver_severity_separate(tmp_path):
    p = tmp_path / "partial.sarif"
    rule = {"id": "example", "defaultConfiguration": {"level": "error"}}
    run = {
        "tool": {"driver": {"name": "scanner", "rules": [rule]}},
        "invocations": [{"executionSuccessful": False}],
        "results": [
            {"ruleIndex": 0, "message": {"text": "example"}},
            {"ruleId": "example", "level": "note", "message": {"text": "example"}},
            {"ruleIndex": 0, "ruleId": "another", "message": {"text": "example"}},
        ],
    }
    p.write_text(json.dumps({"version": "2.1.0", "runs": [run]}))
    case = ingest(p)
    assert case["status"] == "incomplete"
    assert [
        (r["original_level"], r["driver_default_level"]) for r in case["results"]
    ] == [
        (None, "error"),
        ("note", "error"),
        (None, None),
    ]
