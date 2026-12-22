from eightseven22.core import save
from eightseven22.evidence import dossier


def test_uncorroborated_republication(tmp_path):
    base = {
        "schema": 1,
        "kind": "document",
        "publisher": "A",
        "title": "sample",
        "canonical_url": "unspecified",
        "sha256": "same",
        "citation": "whole document",
        "status": "unverified",
    }
    first = save(tmp_path, base)
    second = save(tmp_path, {**base, "publisher": "B"})
    result = dossier(
        tmp_path,
        "What does the source establish?",
        [first, second, first],
        "Dates differ",
    )
    assert len(result["sources"]) == 2
    assert sum(s["duplicate_content_or_origin"] for s in result["sources"]) == 1
    assert result["observations"] == result["conclusions"] == []
