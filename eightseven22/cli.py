import argparse
import json
import sqlite3
import sys
from contextlib import closing
from http.client import HTTPException
from pathlib import Path

from .assurance import ReviewCache, review
from .core import compare, load, restore, save
from .documents import inspect_document
from .evidence import dossier, verify_source
from .policy import admit, entry_limit
from .providers import analyze
from .reports import render
from .sarif import ingest
from .sources import PUBLISHERS, collect


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="8722", description="Local evidence workbench by killerdasher"
    )
    parser.add_argument("--store", type=Path, default=Path.home() / ".8722" / "cases")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    analysis = sub.add_parser("analyze", help="Summarize local review counts")
    analysis.add_argument("id")
    analysis.add_argument(
        "--mode",
        choices=["deterministic", "ollama", "lmstudio", "openai"],
        default="deterministic",
    )
    analysis.add_argument("--model")
    sub.add_parser("init")
    verify = sub.add_parser(
        "verify", help="Compare supplied source bytes with a case fingerprint"
    )
    verify.add_argument("id")
    verify.add_argument("--file", required=True, type=Path)
    backup = sub.add_parser(
        "restore", help="Restore exported JSON against its trusted original ID"
    )
    backup.add_argument("file", type=Path)
    backup.add_argument("--expected-id", required=True)
    case = sub.add_parser("dossier", help="Link a research question to local evidence")
    case.add_argument("--question", required=True)
    case.add_argument("--contradiction")
    case.add_argument("--interpretation")
    case.add_argument("--alternative")
    case.add_argument("ids", nargs="+")
    inspection = sub.add_parser("review")
    inspection.add_argument("root", type=Path)
    inspection.add_argument(
        "--config", type=Path, help="Explicit local TOML resource limits"
    )
    inspection.add_argument(
        "--progress",
        action="store_true",
        help="Emit redacted JSON stage events to stderr",
    )
    sub.add_parser("import-sarif").add_argument("file", type=Path)
    research = sub.add_parser("research")
    research.add_argument("--from-file", type=Path, required=True)
    research.add_argument("--publisher", default="unspecified")
    research.add_argument(
        "--term", help="Index a literal public topic in supplied text"
    )
    research.add_argument("--url", default="unspecified")
    sub.add_parser("sources").add_argument("action", choices=["list"])
    fetch = sub.add_parser(
        "fetch", help="Replay a source observation or explicitly retrieve one"
    )
    fetch.add_argument("source", choices=sorted(PUBLISHERS))
    fetch.add_argument("key", help="DOI, World Bank population year, or RFC 8259")
    fetch.add_argument(
        "--online", action="store_true", help="Send this identifier to its publisher"
    )
    for name in ("report", "export"):
        cmd = sub.add_parser(name)
        cmd.add_argument("id")
        cmd.add_argument("--output", type=Path, help="Create a new UTF-8 report file")
        cmd.add_argument(
            "--format", choices=["json", "markdown", "sarif", "html"], default="json"
        )
    comparison = sub.add_parser("compare")
    comparison.add_argument("old")
    comparison.add_argument("new")
    args = parser.parse_args()
    try:
        if args.command not in ("doctor", "sources"):
            args.store = admit(args.store, allow_missing=True)
        if args.command == "doctor":
            print(
                json.dumps(
                    {
                        "python": sys.version.split()[0],
                        "mode": "deterministic",
                        "network": False,
                    }
                )
            )
        elif args.command == "analyze":
            review_record = load(args.store, args.id)
            if review_record["kind"] != "review":
                raise ValueError("analysis requires a review")
            print(json.dumps(analyze(review_record, args.mode, args.model)))
        elif args.command == "init":
            args.store.mkdir(parents=True, exist_ok=True, mode=0o700)
            print("Case store ready")
        elif args.command == "verify":
            verification = verify_source(args.store, args.id, args.file)
            print(json.dumps(verification))
            return 0 if verification["status"] == "match" else 1
        elif args.command == "restore":
            print(
                json.dumps({"run_id": restore(args.store, args.file, args.expected_id)})
            )
        elif args.command == "dossier":
            record = dossier(
                args.store,
                args.question,
                args.ids,
                args.contradiction,
                args.interpretation,
                args.alternative,
            )
            print(
                json.dumps(
                    {"run_id": save(args.store, record), "status": record["status"]}
                )
            )
        elif args.command == "sources":
            print(json.dumps(PUBLISHERS))
        elif args.command == "fetch":
            run = collect(args.store, args.source, args.key, args.online)
            print(
                json.dumps(
                    {"run_id": run, "retrieval": "live" if args.online else "cached"}
                )
            )
        elif args.command in ("review", "research", "import-sarif"):
            if args.command == "import-sarif":
                record = ingest(args.file)
            elif args.command == "review":
                args.root = admit(args.root)
                if args.store.is_relative_to(args.root):
                    raise ValueError("select a store outside the review tree")
                budget = entry_limit(args.config)
                if args.progress:
                    print(
                        json.dumps(
                            {
                                "stage": "review",
                                "status": "started",
                                "max_entries": budget,
                            }
                        ),
                        file=sys.stderr,
                    )
                args.store.mkdir(parents=True, exist_ok=True, mode=0o700)
                with closing(
                    sqlite3.connect(args.store / "review-cache.sqlite3")
                ) as db:
                    record = review(args.root, ReviewCache(db), max_entries=budget)
                if args.progress:
                    print(
                        json.dumps(
                            {
                                "stage": "inspection",
                                "status": record["status"],
                                "files": len(record["inventory"]),
                            }
                        ),
                        file=sys.stderr,
                    )
            else:
                record = inspect_document(
                    args.from_file, args.publisher, args.url, args.term
                )
            print(
                json.dumps(
                    {"run_id": save(args.store, record), "status": record["status"]}
                )
            )
        elif args.command == "compare":
            before, after = (load(args.store, i) for i in (args.old, args.new))
            print(json.dumps(compare(before, after)))
        else:
            output = render(load(args.store, args.id), args.format)
            if args.output is None:
                print(output)
            else:
                destination = admit(args.output, allow_missing=True)
                with destination.open("x", encoding="utf-8", newline="\n") as stream:
                    stream.write(output + "\n")
    except (
        ValueError,
        OSError,
        OverflowError,
        RecursionError,
        HTTPException,
        sqlite3.Error,
    ):
        print(
            "Incomplete: check input type, limits, store integrity and permissions.",
            file=sys.stderr,
        )
        return 2
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
