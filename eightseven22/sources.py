"""Three bounded public-source operations. URLs are constructed here, never followed."""

import hashlib
import http.client
import json
import re
import sqlite3
import time
from contextlib import closing
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlsplit

from .core import load, save
from .policy import LIMIT, TOKEN_PATTERN, redact_label

PUBLISHERS = {"crossref": "Crossref", "worldbank": "World Bank", "rfc": "RFC Editor"}


class PublisherBackoff(ValueError):
    def __init__(self, retry_after: str | None):
        super().__init__("publisher requested backoff")
        try:
            self.until = (
                time.time() + int(retry_after)
                if retry_after and retry_after.isascii() and retry_after.isdigit()
                else parsedate_to_datetime(retry_after or "").timestamp()
            )
        except (ValueError, OverflowError, TypeError, OSError):
            self.until = time.time() + 60


def endpoint(source: str, key: str) -> str:
    if TOKEN_PATTERN.search(key):
        raise ValueError("identifier resembles a credential")
    if source == "crossref" and re.fullmatch(
        r"10\.[0-9]{4,9}/[a-zA-Z0-9._()/-]{1,150}", key
    ):
        return "https://api.crossref.org/works/" + quote(key, safe="")
    if source == "worldbank" and re.fullmatch(r"(19[6-9][0-9]|20[0-9]{2})", key):
        return f"https://api.worldbank.org/v2/country/WLD/indicator/SP.POP.TOTL?format=json&date={key}"
    if source == "rfc" and key == "8259":
        return "https://www.rfc-editor.org/rfc/rfc8259.txt"
    raise ValueError("unknown source operation or identifier")


def retrieve(source: str, key: str) -> bytes:
    url = urlsplit(endpoint(source, key))
    with closing(http.client.HTTPSConnection(str(url.hostname), timeout=5)) as conn:
        conn.request(
            "GET",
            url.path + ("?" + url.query if url.query else ""),
            headers={"User-Agent": "8722/0.1 (public evidence research)"},
        )
        with conn.getresponse() as response:
            if response.status in (429, 503):
                raise PublisherBackoff(response.getheader("Retry-After"))
            if response.status != 200:
                raise ValueError(f"source returned HTTP {response.status}")
            chunks = bytearray()
            deadline = time.monotonic() + 10
            while len(chunks) <= LIMIT and time.monotonic() < deadline:
                chunk = response.read1(min(16384, LIMIT + 1 - len(chunks)))
                if not chunk:
                    return bytes(chunks)
                chunks.extend(chunk)
    raise ValueError("source exceeded resource limits")


def extract(source: str, key: str, raw: bytes) -> dict[str, Any]:
    url = endpoint(source, key)
    observation: str | int
    try:
        if source == "crossref":
            msg = json.loads(raw)["message"]
            if msg["DOI"].lower() != key.lower() or not isinstance(msg["title"], list):
                raise ValueError("record mismatch")
            title = msg["title"][0]
            if not isinstance(title, str) or not 0 < len(title.strip()) <= 512:
                raise ValueError("invalid title")
            title = redact_label(title)
            observation, pointer = title, "/message/title/0"
            publication = msg.get("published", {}).get("date-parts", [[]])[0]
            date = (
                "-".join(f"{part:02d}" for part in publication)
                if isinstance(publication, list)
                and all(type(part) is int for part in publication)
                else ""
            )
        elif source == "worldbank":
            row = json.loads(raw)[1][0]
            if (
                row["indicator"]["id"] != "SP.POP.TOTL"
                or row["countryiso3code"] != "WLD"
                or row["date"] != key
                or type(row["value"]) is not int
                or row["value"] <= 0
            ):
                raise ValueError("missing or mismatched observation")
            title = f"World population, {key}"
            observation, pointer = row["value"], "/1/0/value"
            date = key
        else:
            lines = raw.decode("utf-8-sig").splitlines()
            title = "The JavaScript Object Notation (JSON) Data Interchange Format"
            number = next(
                (n for n, line in enumerate(lines, 1) if line.strip() == title), None
            )
            if (
                number is None
                or "Request for Comments: 8259" not in raw.decode()[:1200]
            ):
                raise ValueError("unexpected RFC document")
            observation, pointer = title, f"line {number}"
            date = "2017-12"
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        raise ValueError("incomplete source response") from exc
    return {
        "kind": "observation",
        "schema": 1,
        "status": "reviewed",
        "publisher": PUBLISHERS[source],
        "canonical_url": url,
        "title": title,
        "observation": observation,
        "citation": pointer,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "evidence_id": hashlib.sha256(
            (url + "\n" + pointer).encode() + raw
        ).hexdigest(),
        "publication_or_observation_date": date or "unspecified",
        "retrieved": datetime.now(UTC).isoformat(),
        "confidence": "Field extracted from the named publisher response. Independent corroboration pending.",
    }


def collect(store: Path, source: str, key: str, online: bool) -> str:
    url = endpoint(source, key)
    dbpath = store / "sources.sqlite3"
    if not online and not dbpath.is_file():
        raise ValueError("no cached record")
    store.mkdir(mode=0o700, parents=True, exist_ok=True)
    with closing(sqlite3.connect(dbpath)) as db:
        with db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS cache(url TEXT PRIMARY KEY, run TEXT NOT NULL)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS requests(source TEXT PRIMARY KEY, at REAL NOT NULL)"
            )
        if not online:
            cached = db.execute("SELECT run FROM cache WHERE url=?", (url,)).fetchone()
            if not cached or load(store, cached[0]).get("canonical_url") != url:
                raise ValueError("cache unavailable")
            return str(cached[0])
        with db:
            db.execute("BEGIN IMMEDIATE")
            last = db.execute(
                "SELECT at FROM requests WHERE source=?", (source,)
            ).fetchone()
            now = time.time()
            if last and now - last[0] < 5:
                raise ValueError("rate limited")
            db.execute("INSERT OR REPLACE INTO requests VALUES (?,?)", (source, now))
        try:
            result = extract(source, key, retrieve(source, key))
        except PublisherBackoff as exc:
            with db:
                db.execute(
                    "UPDATE requests SET at=max(at,?) WHERE source=?",
                    (exc.until, source),
                )
            raise
        run = save(store, result)
        with db:
            db.execute("INSERT OR REPLACE INTO cache VALUES (?,?)", (url, run))
        return run
