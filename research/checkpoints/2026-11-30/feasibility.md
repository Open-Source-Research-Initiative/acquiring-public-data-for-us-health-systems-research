# Disposition of the public-data feasibility phase

November 30, 2026. The lead accepted the following bounded finding. Public workflows and separate publisher references can establish agreement within a locked query or release. Acquisition, preservation of decision-relevant metadata, and fitness for a paper each require evidence.

| Run | Scoped comparison | Finding |
| --- | --- | --- |
| Primary, epidatpy 0.8.0 | Delphi NSSP V5 archived snapshot dated June 15, 2025, California and New York | 44 matched weekly observations. Values were exact for 19 and within the locked tolerance for 25. |
| Amended diagnostic, CDCPLACES 1.2.2 | CDC 2023 county PLACES release, Michigan, two short-sleep measure value types | 166 matched rows. The two publisher footnote fields were blank throughout the query and were omitted in the output. Preservation of populated footnotes remains untested. The earlier broader 1,000-row retrieval limitation still applies to that attempt. |
| Amended diagnostic, countyhealthR | County Health Rankings 2024 county release and 2025 mapping release | 3,143 matched county keys. Six cache files matched independent publisher captures by SHA-256. The output omitted display, rank readiness and reliability fields. It retained 202 numeric estimates for which the publisher marked display off. |

[CDC PLACES release](https://data.cdc.gov/d/h3ej-a9ec) · [County Health Rankings release](https://zenodo.org/records/18331995) · [County Health Rankings mappings](https://zenodo.org/records/18332002) · [Delphi NSSP source documentation](https://cmu-delphi.github.io/delphi-epidata/api/v5-signals/nssp.html) · [Earlier CDC scope limit](../../pilot-findings/PILOT-03.md)

The two original HTTPS-only R invocations stopped on a library connectivity check before either health-data publisher was contacted. A prospective amendment allowed only the unauthenticated HTTP GET to `captive.apple.com/hotspot-detect.html`. The broker rejected five alternate cleartext requests during qualification. Health-publisher traffic remained on HTTPS. The implementation revisions, source scope, locked references, tolerances and resource ceilings remained fixed. One separately identified diagnostic per client produced the outputs compared above. The original stop dispositions remain part of the evidence. A coordinator bookkeeping error occurred after output lock and clean teardown. The original accounting snapshots were recovered from copies using their locked cap.

Read the **3,353 matched rows** as one primary comparison and two diagnostics, each with its own scope. The technical feasibility disposition leaves metadata gaps, full-release coverage beyond the locked tasks and independent human scientific review open. The lead subsequently authorized a [separate ten-workflow procedure](acquisition-comparison.md) under the dated progression amendment. The [original eight-case pilot](../../pilot-findings/README.md) and its earlier dispositions are historical records.

The public checkpoint contains scope and comparison summaries. Source snapshots, exact locks, accounting receipts and verification logs are preserved in the controlled study archive. A source reviewer can identify which source release, claim and evidence are needed before requesting access through the maintainer.
