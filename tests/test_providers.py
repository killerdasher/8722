from unittest.mock import MagicMock

import pytest

from eightseven22 import providers, transport


def test_response_read_budget(monkeypatch):
    connection = MagicMock()
    response = connection.getresponse.return_value.__enter__.return_value
    response.status = 200
    response.read1.side_effect = [b'{"ok":', b"true}", b""]
    assert providers.request(connection, "/v1/models", None) == {"ok": True}
    response.read1.side_effect = lambda count: b"x" * count
    with pytest.raises(ValueError, match="limits"):
        providers.request(connection, "/v1/models", None)
    times = iter([10, 11, 21])
    monkeypatch.setattr(transport.time, "monotonic", lambda: next(times))
    with pytest.raises(ValueError, match="limits"):
        providers.request(connection, "/v1/models", None)


def test_model_fallback(monkeypatch):
    record = {"findings": [{"severity": "high", "path": "sensitive-path"}]}

    def offline(*args, **kwargs):
        raise ConnectionRefusedError

    monkeypatch.setattr(providers.http.client, "HTTPConnection", offline)
    assert providers.analyze(record, "deterministic", None)["severity_counts"] == {
        "high": 1
    }
    assert providers.analyze(record, "ollama", "missing") == {
        "analysis": "unavailable",
        "severity_counts": {"high": 1},
    }


def test_byok_no_terminal(monkeypatch):
    monkeypatch.setattr(providers.sys.stdin, "isatty", lambda: False)
    assert providers.analyze({}, "openai", "model")["analysis"] == "unavailable"


def test_approved_payload_and_decline(monkeypatch):
    monkeypatch.setattr(providers.sys.stdin, "isatty", lambda: True)
    connection = MagicMock()
    monkeypatch.setattr(providers.http.client, "HTTPSConnection", connection)
    monkeypatch.setattr("builtins.input", lambda prompt: "NO")
    record = {
        "findings": [
            {"severity": "high", "path": "private/file", "secret": "private-text"}
        ]
    }
    assert providers.analyze(record, "openai", "sample")["analysis"] == "unavailable"
    connection.assert_not_called()
    monkeypatch.setattr("builtins.input", lambda prompt: "SEND")
    monkeypatch.setattr(providers.getpass, "getpass", lambda prompt: "fake-key")
    sent = MagicMock(
        return_value={
            "choices": [{"message": {"content": "One high-severity candidate."}}]
        }
    )
    monkeypatch.setattr(providers, "request", sent)
    result = providers.analyze(record, "openai", "sample")
    _, url, body, key = sent.call_args.args
    assert url == "/v1/chat/completions" and key == "fake-key"
    assert (
        body["messages"][1]["content"] == '{"high": 1}'
        and body["max_completion_tokens"] == 96
    )
    assert "private" not in str(body) and "fake-key" not in str(result)
    assert result["analysis"] == "model suggestion"
