# 8722

**Local security review and public-source evidence, from the command line.**

Inspect a project, keep a record of what was observed, and check a source file against that record later. Reviews run offline with Python 3.12+ and zero third-party runtime packages. Project owner and designer: **killerdasher**. Developed with AI assistance.

[Quick start](#quick-start) | [Rule coverage](docs/assurance.md) | [Architecture](docs/architecture.md) | [Comparison and roadmap](docs/comparison.md) | [Security](SECURITY.md)

![8722 offline report showing the rule, source line and review action for a synthetic finding](docs/demo.png)

| Task | Command |
|---|---|
| Inspect an owned source snapshot | `8722 review PATH` |
| Inspect an external scanner result | `8722 import-sarif FILE` |
| Open a case as a portable HTML report | `8722 report ID --format html --output report.html` |
| Check whether the source bytes still match | `8722 verify ID --file FILE` |

## Quick start
Use Python 3.12 or newer. From a source checkout run `uv build --wheel --out-dir dist` to build the local bundle wheel. In an activated virtual environment install the bundled wheel:

```console
python -m pip install --no-index --find-links dist 8722==0.1.0a6
8722 doctor
8722 init
8722 review fixtures
8722 report RUN_ID --format html
8722 research --from-file public-note.txt
```

Replace RUN_ID with the ID printed by review. Redirect report output to an HTML file to open it offline. From the checkout, `python -m eightseven22.cli` accepts the same arguments. Use `--store DIRECTORY` before the command to select a private case directory. Default is ~/.8722/cases.

Review flags supported GitHub token shapes, literal DEBUG = True in settings.py and private-key header lines in supported UTF-8 files. Findings include the source hash, relative path, line and suggested review action. Check the referenced line against its hashed source, confirm deployment context, and review a separate change. Findings are review candidates. Unsupported files count toward incomplete coverage. Excluded dependency, VCS and cache directories are outside coverage.

Document research fingerprints supplied public text. Titles, URLs and publishers are operator assertions. Keep sensitive information out of metadata and file names. The SHA-256 identifies the bytes observed. Preserve the original document separately.

Status and limitations appear in docs/architecture.md and docs/checkpoint.md. The local package name is provisional.

When reviewing requirements.txt, the CLI records package names, exact numeric version pins and line numbers. Includes, ranges, URLs and other unsupported declarations count toward incomplete coverage. It never resolves or installs packages.


## Evidence workflow

```console
8722 import-sarif scanner.sarif
8722 sources list
8722 fetch worldbank 2023 --online
8722 fetch crossref 10.1038/nphys1170 --online
8722 fetch rfc 8259 --online
8722 fetch worldbank 2023
8722 dossier --question "What population does the publisher report for 2023?" RUN_ID
8722 report DOSSIER_ID --format html
```

Each online command contacts its named publisher once. Omitting --online replays an existing observation. The SARIF importer retains original level, a hash of the original file, and JSON pointers for each occurrence. Only identical result objects within the same run are coalesced. Free-text scanner messages remain in the original. Keep that file for inspection.

The frozen advisory check covers four published advisories for Requests, lodash and lodash-es. See [source registry](docs/source-registry.md) for scope and provenance. Repeating an interrupted review re-reads admitted files and reuses completed checks for identical paths, hashes and rule revisions.

## Optional model summary

```console
8722 analyze REVIEW_ID
8722 analyze REVIEW_ID --mode ollama --model INSTALLED_MODEL
8722 analyze REVIEW_ID --mode lmstudio --model INSTALLED_MODEL
8722 analyze REVIEW_ID --mode openai --model AVAILABLE_MODEL
```

Local clients check the loopback model list first. OpenAI mode previews the exact count-only request and requires interactive approval and an API key for that request. Provider terms and usage charges apply. Keys are entered at the terminal and never saved by 8722. An unavailable provider returns the deterministic severity counts.

## Development

Run `uv sync --locked`, `uv run --locked pytest tests`, `uv run --locked ruff check eightseven22 tests` and `uv run --locked mypy eightseven22`. An offline wheel installation uses no runtime dependencies.


## Review, compare and back up

```console
8722 review fixtures --config examples/8722.toml --progress
8722 compare OLD_RUN_ID NEW_RUN_ID
8722 export RUN_ID --output backup.json
8722 restore backup.json --expected-id RUN_ID
8722 report RUN_ID --format html --output report.html
8722 research --from-file agency.txt --publisher "Example agency" --term population
```

Store the original run ID separately from the exported JSON. Restore checks that digest before writing. For a complete local backup, close active 8722 commands and copy the private case directory. Core PDF support records a fingerprint. The optional pdf extra indexes textual PDF pages for a supplied term. UTF-8 text can be indexed by literal topic with up to 100 line citations.

Exit 0 means the command produced its stated result. Read the case status for coverage. For verify, exit 1 means the source bytes differ. This check establishes byte identity only. Exit 2 means input, policy, resource or availability failure. Cancellation returns 130. An unavailable optional analysis retains deterministic counts. Progress events are opt-in and exclude source text and paths.



[Rule coverage and evaluation](docs/assurance.md) and [Research method](docs/research-method.md) and [Agent skill installation](docs/skill-install.md)


## Release comparisons and evidence handoff

```console
8722 compare BASELINE_ID CURRENT_ID --ci
8722 pack DOSSIER_ID --output handoff.json
8722 --store recipient unpack handoff.json --expected-id DOSSIER_ID
8722 --store recipient report DOSSIER_ID --format html --output dossier.html
```

CI prints JSON with added, removed and changed findings. Exit 0 means complete coverage under the selected checks with no additions, 1 means new findings, and 2 means incomplete coverage or an error. A changed finding is reported separately. The two review records must be in the same store.

Give the recipient the original dossier ID separately. The bounded bundle contains the dossier and its referenced evidence records, including operator notes. Review it before sharing. Raw documents and publisher response bodies remain separate. The recipient can check a supplied original with `8722 verify`.

Numeric Python pins are recognized in requirements.txt, project.dependencies and public-PyPI uv.lock entries. Supported npm package-lock v2/v3 entries are compared against frozen numeric ranges. Resolved npm prereleases use SemVer precedence. Unresolved declarations and advisories outside the snapshot remain outside coverage.


## Review decisions and local viewing

```console
8722 triage REVIEW_ID 1 defer --reason "Check deployment settings" --expires YYYY-MM-DD
8722 compare BASELINE_ID CURRENT_ID --ci --decision DECISION_ID
8722 view DOSSIER_ID --seconds 120
```

Findings are numbered from one in report order. A decision applies only to the exact finding fingerprint and expires at the end of the specified UTC date. Supply its ID explicitly to carry it forward. CI continues to surface findings independently of the decision. The viewer prints a temporary loopback URL, serves only that report, and closes on timeout or Ctrl+C. New dossiers can show dated source observations and publisher relationships.

For PDF text-layer indexing, install the optional dependency with `python -m pip install ".[pdf]"` from the checkout and run `8722 research --from-file publication.pdf --term population`. The indexer returns page numbers and occurrence counts, capped at 200 pages and one million text characters. Scanned images need separate OCR. Missing optional software, encrypted files and extraction failures produce incomplete results.

[External benchmark](docs/assurance.md) | [Maintainer pilot](docs/pilot.md)
