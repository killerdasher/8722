# Research checkpoint
On December 22, 2026 the authenticated GitHub tree API returned 575 blobs at 40703ea6764a21757b37d1083561e8ac45367553. The dependency manifest declares Strix 1.8.1 and Apache-2.0. Independent git ls-remote returned the same HEAD. This was a read-only source review. [Manifest](https://github.com/usestrix/strix/blob/40703ea6764a21757b37d1083561e8ac45367553/pyproject.toml)

The design goal is useful deterministic inspection with no inference dependency. No comparative performance measurement exists. Local providers and agent skills are overlapping design goals.

Crossref documents public DOI metadata with no signup and warns about rights in abstracts. Restrict a pilot to bibliographic fields. [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)

OpenAlex redirects its earlier documentation to its Help Center. Authentication, tariff and quotas require verification before implementation. [OpenAlex](https://help.openalex.org/)

## Architectural comparison
| Surface | Observed in Strix | 8722 implementation |
|---|---|---|
| Configuration | Pydantic settings, saved overrides and loader tests. [Loader](https://github.com/usestrix/strix/blob/40703ea6764a21757b37d1083561e8ac45367553/strix/config/loader.py) and [Tests](https://github.com/usestrix/strix/blob/40703ea6764a21757b37d1083561e8ac45367553/tests/test_config_loader.py) | Standard library CLI, explicit case directory, fixed operations. |
| Providers | Local Ollama and LM Studio-compatible endpoints, cloud API keys. [Local providers](https://github.com/usestrix/strix/blob/40703ea6764a21757b37d1083561e8ac45367553/docs/llm-providers/local.mdx) | Optional count-only summary. Review and reporting run independently. |
| Reporting | SARIF 2.1.0 writer and dedicated report package. [SARIF writer](https://github.com/usestrix/strix/blob/40703ea6764a21757b37d1083561e8ac45367553/strix/report/sarif.py) | Deterministic records, restricted SARIF metadata import, offline export. |
| Skills and operation | Coding-agent skills, multi-agent orchestration and optional Strix Cloud are documented. [README](https://github.com/usestrix/strix/blob/40703ea6764a21757b37d1083561e8ac45367553/README.md) | One foreground process, portable local review skill and evidence records. |

## Assumptions to test
A solo maintainer may find the smaller dependency surface easier to operate. Two synthetic settings files cannot measure comparative security coverage. There is no equivalent-task head-to-head benchmark or superiority claim.
