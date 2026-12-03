# Verifying payments for Pennsylvania’s rural health projects

For how many of Pennsylvania’s Rural Health Transformation projects announced from December 3, 2021, through December 2, 2026, can public records verify that the Commonwealth or an authorized intermediary paid at least some money for the named work?

This study follows the official project announcements to financial records. For each project it will identify the work, the record that verifies payment or the missing piece of evidence, and the amount that can be attributed to the work. A payment to an organization with several projects leaves the project allocation open until another record identifies which work it covered. [Study overview and worked example](research/pa-rht/README.md)

Congress authorized the program in 2025. Pennsylvania’s published register provides a starting list of 179 projects and $120,106,760.67 in announced awards. The December 2026 collection checks the full announcement window and records additions or revisions alongside the original list. The protocol sets follow-ups in January and April 2027. Statewide payment counts and attributable dollar totals depend on project-level adjudication. [CMS program history](https://www.medicaid.gov/resources-for-states/rural-health) · [Pennsylvania DHS project register](https://www.pa.gov/agencies/dhs/programs-services/healthcare/rural-health/rural-health-eligible-projects) · [Prior study frame](research/pa-rht/protocol-v0.6.md)

Pennsylvania’s July return lists 137 uses of funds. Its only positive reported disbursement was for general administration. It also names work outside the DHS register, including a rural technology audit. A later PennWATCH search recovered 46 issues to 44 payees. The review found a named-work lead for each issue and verified zero project allocations among those 46. [Annual return](data/pa-rht/reports/README.md) · [Announcement comparison](data/pa-rht/frame/README.md) · [Review and outstanding evidence](data/pa-rht/issuer/payment-review.md)

The [December 2 MATLAB package](downloads/pa-rht-2026-12-02-matlab.zip) contains the 16 tables verified in MATLAB R2026b Update 1. The subsequent [46-row review ledger](data/pa-rht/issuer/pennwatch-payment-review.csv) records the strongest lead and decisive record for each payment.

## Study materials

| To examine | Start here |
| --- | --- |
| Which projects count, what qualifies as a payment, and how to report unresolved dollars | [Study protocol](research/pa-rht/protocol.md) |
| Whether earlier research answered the Pennsylvania question and which other-state methods transfer | [Literature and methods](research/pa-rht/literature-and-methods.md) |
| Dated project payments in other states and reproductions of related papers | [State cases](research/pa-rht/cross-state-payments-2026-12-03.md) · [Four-state data audit](research/pa-rht/four-state-payment-audit-2026-12-03.md) · [MATLAB replication methods](research/pa-rht/replication-methods-2026-12-03.md) |
| Source tables, field definitions, and instructions for loading them in MATLAB | [Pennsylvania data guide](data/pa-rht/README.md) |
| Compare project decisions from program reports and added public records over the same financial period | [Native-tested MATLAB download](downloads/pa-rht-payment-comparison-matlab.zip) · [MATLAB guide](analysis/matlab/README.md) · [Payment rule stress test](research/pa-rht/payment-rule-stress-test-2026-12-03.md) |
| Reconciled public frame and evidence capture at each cutoff | [Announcement reconciliation](research/pa-rht/announcement-reconciliation-2026-12-03.md) · [Snapshot procedure](research/pa-rht/snapshot-runbook.md) |
| Upcoming collection, adjudication, and analysis tasks | [Study task list](research-task.md) |
| Ways to contribute a source, check a method, or review the study | [Contributor guide](CONTRIBUTING.md) |

Cole Lyons ([@ajhcs](https://github.com/ajhcs)) leads this Open Source Research Initiative study. [OSRI-0002 project directory](https://open-source-research-initiative.github.io/research/osri-0002/) · [Publication plan](writing/README.md) · [Research history](research/README.md)

The project follows [OSRI-0.1.0](https://github.com/Open-Source-Research-Initiative/osri/blob/8c39a0a36c0e962060659b1d51f666c367f9464a/governance/contribution-standards.md). Original documentation and research metadata use CC BY 4.0 and original code uses MIT. Source records retain their own terms. [License](LICENSE.md) · [Data and sharing policy](data/README.md)
