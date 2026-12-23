# Public sources · checked December 22, 2026

Only the following operations are enabled. Each --online invocation sends one GET to a fixed HTTPS host. The client refuses redirects and limits responses to 512 KiB. The local store allows one request per publisher per five seconds. A non-200 response, including a rate-limit response, stops collection. A cached replay reads the saved, hashed observation. It does not claim a fresh observation.

| Publisher and operation | Access and scope | Rights and freshness |
|---|---|---|
| [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) DOI lookup | Public metadata endpoint, no key used. Identifier sent to api.crossref.org. Publisher-side quotas can change. | Only the deposited title is retained. Crossref describes most metadata as reusable. Deposits can be corrected. |
| [World Bank](https://data.worldbank.org/indicator/SP.POP.TOTL) world population by year | Public indicator API, no key used. Year sent to api.worldbank.org. One global aggregate. | Cite the indicator and observation year. Estimates can be revised. Check the [dataset terms](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) and individual indicator attribution. |
| [RFC Editor](https://www.rfc-editor.org/rfc/rfc8259) RFC 8259 title and exact line | Public text, no key used. Current pilot admits one document. | Evidence points into the observed edition. Rights are described in the document and [IETF Trust provisions](https://trustee.ietf.org/documents/trust-legal-provisions/). |

All three sample calls returned data without payment credentials. Service availability, pricing and provider quotas are external conditions. Case records retain a response digest, citation and retrieval timestamp. Raw remote payloads, author lists and personal-profile searches are outside this pilot.

The frozen assurance dataset is independent of research fetches. It records 151 explicitly enumerated PyPI versions for one advisory. Matching is deliberately limited to supported numeric declarations. Missing matches have no general security meaning. [OSV record](https://api.osv.dev/v1/vulns/GHSA-9wx4-h78v-vm56) · [GitHub advisory](https://github.com/advisories/GHSA-9wx4-h78v-vm56)

Alpha 5 adds numeric affected ranges for lodash and lodash-es from [GHSA-35jh-r3h4-6jhm](https://osv.dev/vulnerability/GHSA-35jh-r3h4-6jhm) and [GHSA-29mw-wpgm-hmr9](https://osv.dev/vulnerability/GHSA-29mw-wpgm-hmr9). Source timestamps and response digests are in advisory.json. Fixed endpoints were checked against the GitHub Advisory Database.

Alpha 6 also includes GHSA-j8r2-6x86-q33q. To prepare an update, run `python tools/refresh_advisories.py candidate.json`. Review the diff against eightseven22/advisory.json, including any withdrawn IDs, package ranges and first patched versions. Replace the reviewed dataset and its SHA-256 constant together, run the tests, and commit both. Runtime review performs no downloads. [Additional Requests advisory](https://github.com/advisories/GHSA-j8r2-6x86-q33q)
