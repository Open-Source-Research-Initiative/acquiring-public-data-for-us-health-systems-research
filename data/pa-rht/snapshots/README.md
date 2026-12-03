# January 2027 decision starter

The [January decision worksheet](january-2027-decisions.csv) has one row for each of the 197 identified projects in the [December 3 reconciled frame](../frame/reconciled-projects-2026-12-03.csv). The starter contains project metadata and January observation dates. Every row is marked `not_started`. Payment decisions and evidence citations are blank. The [evidence register](january-2027-evidence.csv) starts with a header and no observations. [Snapshot procedure](../../../research/pa-rht/snapshot-runbook.md) · [Payment decision form](../../../research/pa-rht/comparison-form.md)

The January financial cutoff is January 24, 2027, through the end of the local day. The public evidence cutoff is January 29 at 5 p.m. Eastern. The project’s `public_by_date` comes from the announcement frame. It dates public evidence of authority or scope, independently of any payment or receipt.

The [December case review](../../../research/pa-rht/december-case-review-2026-12-03.md) is available alongside the [197-row source context](december-2026-project-context.csv) and [targeted search ledger](december-2026-case-search.csv). The [December scoring report](../../../research/pa-rht/december-score-2026-12-03.md) explains the resulting case-level decisions and the July coverage comparison. These sources retain their December vintage.

## Record three decisions for each project

| Fields | How to use them |
| --- | --- |
| `full_period_primary_decision` | Score the primary endpoint through January 24 using all eligible public records. Record its evidence IDs and save time. A qualifying dated receipt can establish a payment. Use `pa_state_issue_identified` for the narrower Commonwealth issue finding. |
| `matched_report_only_decision` | Score the project using program reports within the single matched financial period recorded in the row. Save the decision, cited evidence and timestamp before reviewing supplemental records. |
| `matched_expanded_public_decision` | Score the same project over exactly the same matched financial period after adding eligible supplemental public evidence. Record which evidence supports the result. A later-period transfer belongs in the full-period review when it falls by January 24. |
| `matched_period_start_date`, `matched_period_end_date`, `matched_period_assessability` | Record the scope shared by the matched pair. Use `assessable` or `not_assessable` and explain the limiting source period, where applicable. Keep the paired decisions blank when the comparison is unassessable. Record actual program report coverage and full-period search status in their own fields. |

A proposed positive, affirmative finding of nonpayment or material conflict needs two separately recorded reviews. Cole Lyons or a designated human adjudicator decides disagreements. Keep the reviewed evidence and adjudication reference. For a completed decision, use `verified_positive`, `affirmatively_absent`, or `unresolved`. Use `affirmatively_absent` for evidence of no qualifying payment covering the whole project and every qualifying payer and transfer stage through the applicable cutoff. A blank means the role has not entered a decision. `unresolved` records an explicit judgment based on the evidence reviewed. Record partial coverage, prior exposure and the precise outstanding document or access gap, and retain a reference to any separate independent review.

## Log evidence

Add one line for each public source assertion used in a decision. Give it an evidence ID and use pipe-separated IDs to reference multiple assertions in a worksheet cell. Use `source_set` to identify a program report or supplemental public source. Record the issuing publisher, accessible URL, page, row or query, and the edition or hash. Copies of the same original assertion share an `origin_lineage_id`. An access gap may be recorded with its publicly observable path and status. Private responses and request-only records cannot support the public decisions.

Record coverage dates, accounting basis, the payer, recipient, transfer status and stage, any intermediary authority reference, and the supported event date or interval. A record saying funds had been paid by a date establishes an upper bound. Record capture and known public release separately. A January capture should carry a timezone offset. Link multiple records of the same cash movement to one transfer ID, and retain links between distinct movements such as an intermediary receipt and its onward disbursement. Record the source amount as displayed and a project share in integer USD cents only when documented at that precision. A verified positive share can have an unknown amount. Reconcile transfers and allocations before summing dollars across source assertions. [Observation and financial rules](../../../research/pa-rht/protocol.md#observation-dates-and-sources)

## Verify or reproduce

The generator pins the SHA-256 of the reconciled frame from repository revision `8d4b820024f07c5ec3958302db351dc1dfa487b2`. From the repository root, verify the starter or generate a copy in a fresh folder. Review copies can then be populated independently.

```text
python3 data/pa-rht/snapshots/build_january_starter.py --check
python3 data/pa-rht/snapshots/build_january_starter.py --output-dir path/to/january-review
```
