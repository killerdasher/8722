# 0.1.0a6 delivery checkpoint

Windows source and clean installed-wheel suites each passed 35 tests with zero failures or skips. Ruff passed and mypy checked 19 application modules. Optional PDF indexing found the selected term once on each of two generated PDF pages. The viewer served an actual loopback HTTP response and exited at the configured deadline. pip-audit reported no known vulnerabilities in the checked Windows development and optional PDF requirements. See assurance.md for externally authored benchmark inputs, the pre-fix misses and the remaining held-out miss.

Pilot invitations, two-release retention and human bilingual usability observations require participants. Public distribution awaits owner selection and approval. GitHub's authenticated session lacks workflow scope, so Linux and macOS CI remain pending. Live local-model generation is still unverified. The optional PDF dependency is installed separately from the offline core bundle.

# 0.1.0a3 engineering checkpoint, December 23

Implementation commit 4db598313f491fcd7e57aabaaf0a0ab97b79eb39 on development. git show --name-status lists the 11 changed files. SARIF imports retain unsuccessful-invocation status and driver severity metadata. Input and output path admission checks ancestors before resolving destinations.

Windows source tests on Python 3.14 and installed-wheel tests on Python 3.12.10 each finished with 30 passed, 0 failed, 0 skipped. Commands were python -m pytest -q -p no:cacheprovider tests, ruff check eightseven22 tests benchmarks tools and python -m mypy eightseven22. The fresh wheel environment ran python -I -m pytest outside the source tree. The installed CLI produced fixture run 41add42f4f6e05efbb67eb5c6fe9306ff7c8042c609b67945e8bc931a64d9b27. Wheel SHA-256 ab932c1af01626a594828403f55c2faa1c60a53c1fb0b09f0b39950217320517.

Codex CLI 0.179.0 and OpenCode 2.6.3 discovered the project skill on Windows. See skill-install.md for observed startup behavior. Neither configured local-model port responded to the capability probe within one second. Live model generation remains unverified. GitHub advertised repo, gist and read:org scopes. Cross-platform CI still needs workflow authorization. Public release requires owner approval.

# 0.1.0a2 engineering checkpoint

The tested implementation on release/v0.1-rc is b80e1af362619199245052dcd4baf1147ab54c46. List its 41 changed files with git show --name-status b80e1af. Its predecessor is 0b1ac4d5d8f53838919bf72e6c89ae0bfed53c8b. The private GitHub development snapshot excludes the workflow because GitHub requires an additional OAuth permission for that file.

| Gate | Measured result |
|---|---|
| Upstream research | 575 Git blobs, 1.8.1, Apache-2.0, HEAD 40703ea6764a21757b37d1083561e8ac45367553. See market-review.md. |
| Assurance | Source hashes, three pattern checks, one frozen advisory, limited manifest and lockfile inventory, SARIF result metadata import, four report formats. A sample SARIF export validated against the 2.1.0 schema from SchemaStore. |
| Evidence | Three publisher operations exercised live and in offline fixtures. All three cached observations replayed without a publisher request. Research dossiers, contradiction notes and operator interpretations remain separately labeled. |
| Providers | Deterministic, unavailable-service fallback, denied and approved count-only requests checked with tests. Live model quality, paid calls and coding-agent host integration were not exercised. |
| Recovery | Mid-review interrupt regression retained completed file results. Changed file content invalidated the cache. Export and restore validated the independently supplied original ID. |
| Packaging | Zero third-party runtime dependencies. setuptools upgraded after audit. uv.lock pins development tooling. pip-audit 2.10.1 reported no known vulnerabilities for the exported Windows development dependency set after updating setuptools to 84.2.1. |
| Portability | Windows Python 3.14.11 source tests and Windows Python 3.12.10 clean wheel tests each passed 29, failed 0, skipped 0. Linux and macOS require CI. |

Commands: python -m pytest -p no:cacheprovider -q tests, ruff check eightseven22 tests benchmarks tools, python -m mypy eightseven22, python -m benchmarks.labels, python -m benchmarks.evaluate. Clean installation used uv build --wheel, a fresh Python 3.12 venv, uv pip install --no-deps --no-index against the wheel and python -I -m pytest from outside the checkout. All 13 application modules passed mypy. Review of fixtures produced run 41add42f4f6e05efbb67eb5c6fe9306ff7c8042c609b67945e8bc931a64d9b27. Wheel SHA-256 f4712ce05d302edec057de0f2e19034541a54061819ecbdf1ba3b767ce2e7fd5.

Remaining release decisions include cross-platform results, external agent and local-model smoke tests, and owner approval. PDF ingestion fingerprints files without extracting PDF text. Benchmarks cover a small synthetic sample. There is no head-to-head result with Strix. Source labels and case exports require operator privacy review.

## Historical checkpoints

# Local checkpoint · 0.1.0a1
Offline alpha commit a6813723cae1a6c0633a57612fd6f2363fb7532e on release/v0.1-rc. On December 22 git ls-remote returned 40703ea6764a21757b37d1083561e8ac45367553 for Strix HEAD, matching the supplied baseline. Six Windows tests passed again with one pytest cache-write warning. All work remains local.

Source inventory: .github/workflows/check.yml, .gitignore, LICENSE, README.md, CHANGELOG.md, CONTRIBUTING.md, SECURITY.md, pyproject.toml, benchmarks/evaluate.py, docs/{architecture,checkpoint,market-review,skill-install,upstream-observations}.md, docs/demo.html, eightseven22/{__init__,assurance,cli,core,policy,reports}.py, fixtures/{positive,negative}/settings.py, skills/8722-review/SKILL.md, tests/test_workbench.py. Local artifacts in dist include the wheel and SHA256SUMS.

Windows, Python 3.14.11. Final verification:
- python -m pytest -q tests --basetemp=.cases/test-rc --tb=short · 6 passed, 0 failed, 0 skipped. The initial default temporary directory denied access. A workspace-local test directory fixed setup.
- ruff check eightseven22 tests · passed
- python -m mypy eightseven22 · 6 modules passed
- python -m benchmarks.evaluate · two handwritten synthetic settings files, one positive and one negative. Debug rule TP 1, TN 1, FP 0, FN 0. Precision and recall both 1 on this pair alone. Median 5.65 ms, peak traced Python allocations 663441 bytes across 30 runs. Process RSS and real-project accuracy unmeasured.
- python -m pip wheel --no-index --no-deps --no-build-isolation -w dist . · passed using setuptools 82.0.1. Wheel installed in a fresh local venv and reinstalled after hardening. Runtime has zero third-party dependencies.
- 8722 --store .cases review fixtures · reviewed, one finding. Run 35bc00e0f28062ad6ea4ecef17ecead13f4bab21177034bdb8f7f7e4fb9ef3bb.
- Wheel SHA-256 06b1e7e1eb829a301908f185dbe25fd9aa043636eacb7a8f09a56b3460d830b9.

Next gate: complete pinned upstream source review. Pending acceptance includes advisory snapshot and matching, SARIF import, three validated source connectors, claim relationships, PDF, provider approval and fallback, interrupted-stage recovery, audit/SBOM and cross-platform verification. Document ingestion currently records fingerprints and operator-supplied provenance only. No live connector or model support claimed. License Apache-2.0. Owner approval required for public release.
