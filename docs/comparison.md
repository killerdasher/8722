# Choosing between 8722 and Strix

**For an offline review that a colleague can reproduce from saved source bytes, choose 8722. For model-driven security testing with coordinated agents, Strix is the better fit.** Detection accuracy across the two products remains unmeasured.

This comparison uses the Strix repository at `cd443cebc7be1518a30fdc8e0c7b17bbc0528449`, observed December 23, 2026. Its manifest reports version 1.8.1. The older snapshot in the market review is historical. [Upstream manifest](https://github.com/usestrix/strix/blob/cd443cebc7be1518a30fdc8e0c7b17bbc0528449/pyproject.toml)

| Decision | Evidence from Strix | Evidence from 8722 |
|---|---|---|
| Execution and deployment | The README describes coordinated agents, automated reporting, a local CLI and managed cloud. The manifest includes Docker and model-provider libraries. | The installed CLI reads admitted local files and returns findings without an account, container or inference service. |
| Local inference | Upstream documents Ollama and LM Studio-compatible endpoints. | An optional provider receives severity counts. Deterministic review runs independently. |
| Source provenance | The reviewed upstream materials emphasize security testing and findings. An equivalent institutional research workflow was not established in this inspection. | Three bounded publisher operations, case fingerprints, source pointers, correction notes and offline verification of supplied bytes. |
| Coverage | The upstream README advertises a wider range of security-testing tasks. | Three first-party pattern rules and one frozen advisory. Scanner imports carry external results. |

[Pinned Strix README](https://github.com/usestrix/strix/blob/cd443cebc7be1518a30fdc8e0c7b17bbc0528449/README.md) · [Pinned local-provider guide](https://github.com/usestrix/strix/blob/cd443cebc7be1518a30fdc8e0c7b17bbc0528449/docs/llm-providers/local.mdx) · [8722 evaluation and limitations](assurance.md)

## Roadmap for a measurable advantage

| Priority | User outcome | Acceptance experiment |
|---|---|---|
| Delivered in alpha 4 | A second reviewer checks a supplied document, raw publisher response or SARIF file against the saved case, offline. | Identical bytes return exit 0. Changed bytes return 1. Both paths leave the original case intact. |
| 1. Portable evidence handoff | Move a dossier and all referenced records to a fresh offline machine in one operation. | Restore a multi-source case, verify every link, refuse missing or changed records and expose duplicate origins. |
| 2. Versioned advisory packs | Reviewers can see exactly which ecosystems, advisories and dates a scan covers. | Measure matching against withheld labeled lockfiles. Include prereleases, exclusions and withdrawn records. Report per-rule misses before broadening coverage claims. |
| 3. Bilingual institutional research | An Arabic or English reader can trace a conclusion back to a cited passage or published field. | Test Arabic and English documents, right-to-left exports, missing citations and corrected editions with independent reviewers. |
| 4. Comparative evaluation | Publish results others can reproduce. | Use the same stationary fixtures, machine, task and output criteria. Measure accuracy, elapsed time, memory, replay consistency and data transmitted. Mark unsupported tasks separately. |

These targets are product investments. No evidence establishes that another project could never implement them. No upstream offensive tooling was executed.
