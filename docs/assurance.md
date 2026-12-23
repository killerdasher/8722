# Review coverage and standards

| Rule | Evidence and limitation | Human review |
|---|---|---|
| 8722-DEBUG | Exact literal assignment in settings.py. Development settings can legitimately enable debugging. Related weakness CWE-489. | Check the deployment settings module and effective environment. |
| 8722-KEY | PEM private-key header on its own line. The header alone cannot establish that key material exists. | Inspect privately, determine provenance and rotate an exposed real key. |
| 8722-TOKEN | A GitHub token-shaped prefix and 36-character body. Other token formats and split strings are outside this rule. | Confirm ownership privately. Never send the candidate to a verification endpoint. |
| GHSA-9wx4-h78v-vm56 | requirements.txt line and hash, normalized name, explicitly listed affected version. Installation and reachability require separate evidence. | Compare the advisory with the actual deployed lockfile before selecting an upgrade. |

The local review and retained evidence support selected activities in NIST SSDF PW.7 (review human-readable code) and RV.1 (identify potential vulnerabilities). Reviewers can use OWASP ASVS requirements to define additional checks for their application. These limited rules establish no ASVS level or certification. CWE labels classify weakness types. Publisher severity and match confidence occupy different fields. Missing CVSS ingredients are unscored. [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) · [OWASP ASVS](https://asvs.owasp.org/) · [CWE-489](https://cwe.mitre.org/data/definitions/489.html) · [FIRST CVSS](https://www.first.org/cvss/)

SARIF import applies a bounded subset of the 2.1.0 interchange format. Inspect the original result using the recorded digest and JSON pointer. Imports preserve the explicit result level and the matching driver rule's default level separately. An inline driver rule can be identified by ruleId or ruleIndex. Extension rule defaults are unresolved. Conflicting rule references, unsuccessful scanner invocations, empty runs and external references mark coverage incomplete. [OASIS SARIF 2.1.0](https://docs.oasis-open.org/sarif/sarif/v2.1.0/os/sarif-v2.1.0-os.html)

## Evaluation

Run python -m benchmarks.labels to evaluate 16 handwritten synthetic examples. Each of four rules has two positive and two negative examples. On Windows each rule produced TP=2, TN=2, FP=0, FN=0, precision=1 and recall=1 on these examples. The sample tests literal patterns and known version boundaries. It provides no estimate of prevalence or performance in customer repositories.

Run python -m benchmarks.evaluate for 30 inspections of the same two small settings files with Python allocation tracing. One Windows Python 3.14.11 run measured median 5.25 ms and peak traced allocation 663577 bytes. The benchmark excludes process startup, disk persistence, network and model calls. Peak process RSS and competing tools were not measured.

## Externally authored Django layout

Run `python -m benchmarks.external_debug` to fetch three pinned public configuration files into a temporary directory. The label is a literal debug-enabled setting worth reviewing, irrespective of the deployed effective value. Alpha 5 saw zero of two labeled lines. The settings-package fix saw both, with zero other alerts on the three files. The post-change scan took 0.0415 seconds and peaked at 697008 traced Python bytes on this Windows run. Fetch time is excluded. This is a maintainer-labeled regression on external code after tuning, not an independent third-party accuracy audit. [Pinned source](https://github.com/wagtail/bakerydemo/tree/ecbbaea8c251d96261135978376ce657f9300b4b/bakerydemo/settings)

A separate held-out check used [django-oscar sandbox settings](https://github.com/django-oscar/django-oscar/blob/4890ee2a01465c6a4cf0b69302081606b1ee9eac/sandbox/settings.py#L11). For the broader question ?does debugging default to enabled?? line 11 was a labeled positive. The final rule missed this environment-based default (TP=0, FP=0, FN=1). No detection change was made after scoring that example. Labels describe review candidates in example applications, not confirmed production exposures.
