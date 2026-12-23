from datetime import UTC, datetime

from eightseven22.triage import annotate, decide
from eightseven22.versions import semver


def test_decision_lifecycle():
    case = {"kind": "review", "findings": [{"rule": "test", "sha256": "one"}]}
    choice = decide(
        case,
        "review-id",
        1,
        "defer",
        "Check deployment defaults",
        datetime.now(UTC).date().isoformat(),
    )
    diff = {}
    annotate(diff, case, [choice])
    assert diff["decisions"][0]["status"] == "active"
    case["findings"][0]["sha256"] = "two"
    annotate(diff, case, [choice])
    assert diff["decisions"][0]["status"] == "finding changed or absent"
    annotate(diff, case, [{**choice, "expires": "2000-01-01"}])
    assert diff["decisions"][0]["status"] == "expired"


def test_semver_release_precedence():
    ordered = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-beta.2", "1.0.0-beta.11", "1.0.0"]
    assert sorted(ordered, key=semver) == ordered
    assert semver("1.0.0+build") == semver("1.0.0")
    assert semver("1.00.0") is None
