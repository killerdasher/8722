"""Optional advisory summaries of aggregate counts, outside the review pipeline."""

import getpass
import http.client
import json
import re
import sys
import warnings
from collections import Counter
from contextlib import closing
from typing import Any


def request(
    conn: http.client.HTTPConnection,
    path: str,
    body: dict[str, Any] | None,
    key: str = "",
) -> Any:
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    conn.request(
        "POST" if body else "GET", path, json.dumps(body) if body else None, headers
    )
    with conn.getresponse() as resp:
        if resp.status != 200:
            raise ValueError("provider unavailable")
        data = resp.read(32769)
    if len(data) > 32768:
        raise ValueError("provider response too large")
    return json.loads(data)


def analyze(record: dict[str, Any], mode: str, model: str | None) -> dict[str, Any]:
    levels = Counter(
        f["severity"]
        for f in record.get("findings", [])
        if f.get("severity") in ("low", "medium", "high", "critical")
    )
    result: dict[str, Any] = {
        "severity_counts": dict(levels),
        "analysis": "deterministic",
    }
    if mode == "deterministic":
        return result
    if (
        mode not in ("ollama", "lmstudio", "openai")
        or not model
        or not re.fullmatch(r"[a-zA-Z0-9._:/-]{1,100}", model)
    ):
        raise ValueError("select provider and model")
    body = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "Summarize these candidate finding counts in one sentence. Do not infer deployment impact.",
            },
            {"role": "user", "content": json.dumps(dict(levels), sort_keys=True)},
        ],
        "max_completion_tokens": 96,
    }
    result["analysis"] = "unavailable"
    try:
        key = ""
        if mode == "openai":
            if not sys.stdin.isatty():
                return result
            print(
                "OpenAI may bill your account. Exact request to api.openai.com/v1/chat/completions:",
                file=sys.stderr,
            )
            print(json.dumps(body), file=sys.stderr)
            if input("Type SEND to approve this request: ") != "SEND":
                return result
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                key = getpass.getpass("OpenAI API key (used once): ")
            if not key:
                return result
            conn: http.client.HTTPConnection = http.client.HTTPSConnection(
                "api.openai.com", timeout=8
            )
        else:
            conn = http.client.HTTPConnection(
                "127.0.0.1", 11434 if mode == "ollama" else 1234, timeout=5
            )
            body["max_tokens"] = body.pop("max_completion_tokens")
        with closing(conn):
            if mode != "openai":
                available = request(conn, "/v1/models", None)
                if model not in [entry["id"] for entry in available["data"]]:
                    return result
            reply = request(conn, "/v1/chat/completions", body, key)
        summary = reply["choices"][0]["message"]["content"]
        if isinstance(summary, str) and 0 < len(summary.strip()) <= 1500:
            result.update(analysis="model suggestion", summary=summary)
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        EOFError,
        OSError,
        http.client.HTTPException,
        getpass.GetPassWarning,
    ):
        pass
    return result
