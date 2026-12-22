import json

import pytest

from eightseven22 import sources


@pytest.mark.parametrize(
    ("source", "key", "raw"),
    [
        (
            "rfc",
            "8259",
            b"Request for Comments: 8259\nThe JavaScript Object Notation (JSON) Data Interchange Format",
        ),
        (
            "crossref",
            "10.1234/sample",
            b'{"message":{"DOI":"10.1234/sample","title":["A study"]}}',
        ),
        (
            "worldbank",
            "2023",
            json.dumps(
                [
                    {},
                    [
                        {
                            "indicator": {"id": "SP.POP.TOTL"},
                            "countryiso3code": "WLD",
                            "date": "2023",
                            "value": 123,
                        }
                    ],
                ]
            ).encode(),
        ),
    ],
)
def test_cache_and_rate(tmp_path, monkeypatch, source, key, raw):
    calls = []

    def retrieve(*args):
        calls.append(args)
        return raw

    monkeypatch.setattr(sources, "retrieve", retrieve)
    with pytest.raises(ValueError):
        sources.collect(tmp_path, source, key, False)
    run = sources.collect(tmp_path, source, key, True)
    assert sources.collect(tmp_path, source, key, False) == run
    with pytest.raises(ValueError, match="rate limited"):
        sources.collect(tmp_path, source, key, True)
    assert len(calls) == 1
    with pytest.raises(ValueError):
        sources.extract(source, key, b"{}")


def test_scope():
    with pytest.raises(ValueError):
        sources.endpoint("crossref", "https://example.org")


def test_retry_after_is_persistent(tmp_path, monkeypatch):
    def unavailable(*args):
        raise sources.PublisherBackoff("60")

    monkeypatch.setattr(sources, "retrieve", unavailable)
    with pytest.raises(sources.PublisherBackoff):
        sources.collect(tmp_path, "rfc", "8259", True)
    original = sources.time.time()
    monkeypatch.setattr(sources.time, "time", lambda: original + 20)
    with pytest.raises(ValueError, match="rate limited"):
        sources.collect(tmp_path, "rfc", "8259", True)
