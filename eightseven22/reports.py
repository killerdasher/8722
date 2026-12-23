import html
import json
from typing import Any
from urllib.parse import quote

from .core import encode


def table(headers: tuple[str, ...], rows: list[list[Any]]) -> str:
    head = "".join("<th scope='col'>" + html.escape(h) + "</th>" for h in headers)
    body = "".join(
        "<tr>"
        + "".join("<td dir='auto'>" + html.escape(str(v)) + "</td>" for v in row)
        + "</tr>"
        for row in rows
    )
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def render(record: dict[str, Any], fmt: str) -> str:
    body = encode(record).decode()
    if fmt == "json":
        return body
    if fmt == "html":
        summary = ""
        if record.get("kind") == "review":
            summary = f"<p>{len(record['inventory'])} files inspected · {record['skipped']} skipped · {len(record['findings'])} review candidates</p>"
            if record["findings"]:
                summary += table(
                    ("Rule", "Source", "Location", "Severity", "Review action"),
                    [
                        [
                            f["rule"],
                            f["path"],
                            f.get("pointer") or f["line"],
                            f["severity"],
                            f["remediation"],
                        ]
                        for f in record["findings"]
                    ],
                )
        elif record.get("kind") == "dossier":
            summary = "<h2 dir='auto'>" + html.escape(record["question"]) + "</h2>"
            summary += table(
                ("Publisher", "Title", "Citation", "Evidence ID"),
                [
                    [s[k] for k in ("publisher", "title", "citation", "id")]
                    for s in record["sources"]
                ],
            )
            dated = sorted(
                (s["observed"], s["title"])
                for s in record["sources"]
                if s.get("observed", "unspecified") != "unspecified"
            )
            if dated:
                summary += "<h2>Source timeline</h2>" + table(
                    ("Observation or publication date", "Document"),
                    [list(row) for row in dated],
                )
            summary += "<h2>Source relationships</h2>" + table(
                ("Publisher", "Document", "Shared content or origin"),
                [
                    [
                        s["publisher"],
                        s["title"],
                        "Yes" if s["duplicate_content_or_origin"] else "No",
                    ]
                    for s in record["sources"]
                ],
            )
        return (
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta http-equiv="Content-Security-Policy" content="default-src &#39;none&#39;; style-src &#39;unsafe-inline&#39;">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            "<title>8722 evidence report</title><style>body{font:1rem/1.55 system-ui;color:#182f39;max-width:78rem;margin:auto;padding:2rem}"
            "h1{border-bottom:3px solid #087b74}table{border-collapse:collapse;width:100%}td,th{text-align:start;vertical-align:top;padding:.5rem;border-bottom:1px solid #aaa;overflow-wrap:anywhere}"
            "details{margin-top:2rem}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style>"
            "<h1>8722 evidence report</h1>"
            + summary
            + '<details open><summary>Evidence record</summary><pre dir="auto">'
            + html.escape(body)
            + "</pre></details></html>"
        )
    if fmt == "markdown":
        return "# 8722 evidence record\n\n" + "\n".join(
            "    " + line for line in body.splitlines()
        )
    if record["kind"] != "review":
        raise ValueError("SARIF requires a review")
    results = [
        {
            "ruleId": f["rule"],
            "level": "error" if f["severity"] in ("critical", "high") else "warning",
            "message": {"text": f["remediation"]},
            "properties": {
                "severity": f["severity"],
                "confidence": f["confidence"],
                **({"pointer": f["pointer"]} if "pointer" in f else {}),
            },
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": quote(f["path"])},
                        **({"region": {"startLine": f["line"]}} if f["line"] else {}),
                    }
                }
            ],
        }
        for f in record["findings"]
    ]
    return json.dumps(
        {
            "version": "2.1.0",
            "runs": [{"tool": {"driver": {"name": "8722"}}, "results": results}],
        },
        indent=2,
    )
