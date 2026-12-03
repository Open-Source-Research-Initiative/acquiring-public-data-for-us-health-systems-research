# December exploratory payment score

**The frozen December evidence verifies payment for 0 of 197 identified Pennsylvania projects.** The evidence supports no affirmative project-wide findings of nonpayment. All 197 remain unresolved. There is no individually identifiable Commonwealth issue allocated to named work. The December evidence corpus was frozen on December 3, 2026 at 11:24 a.m. Eastern in commit `819e03c1e525162871e47d3ab056a1dfe769f291`. This is a score for that corpus and date.

| Evidence scored | Projects or selections | Verified positive | Affirmative nonpayment | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| Full December public evidence | 197 projects | 0 | 0 | 197 |
| Original DHS register comparison | 179 selection rows | 0 | 0 | 179 |
| July period, program report only | 100 projects | 0 | 0 | 100 |
| July period, report plus other eligible public records | The same 100 projects | 0 | 0 | 100 |

[Project scores](../../data/pa-rht/snapshots/december-2026-scores.csv) · [Machine-readable totals](../../data/pa-rht/snapshots/december-2026-score-summary.json) · [Study lead’s approved rules](../../governance/protocol-decisions.md#january-scoring-rules-on-december-3-2026)

## What is unresolved

| Strongest case-level finding for the full review | Projects |
| --- | ---: |
| An actual payment was displayed for a candidate payee, with allocation to the project unresolved | 56 |
| Another lead identifies a possible funding or work link without establishing the project payment | 65 |
| The targeted search found no qualifying project record in the routes checked | 74 |
| The strongest documentary candidates remained unresolved after independent review | 2 |

Use the first applicable category in this order: independently reviewed documentary candidate, candidate payee with allocation open, other lead, no qualifying record located. The 57 projects with candidate PennWATCH links include Pitt, counted once among the two independently reviewed leads. Pitt and TrueNorth identify funded work in public recipient statements, with actual cash still unresolved. An association announcement describes funding for Gaughn’s pharmacy. A November interview discusses plans, with no transfer record identified. Case dates, work described in the source, and the missing link are preserved in the search ledger. A dated occupancy survey for the Bloomsburg X-ray room and TrueNorth’s account of its deployed technology document work at their stated stages. [Case search ledger](../../data/pa-rht/snapshots/december-2026-case-search.csv) · [Independent case review](december-payment-triage-2026-12-03.md)

## Comparable periods and dollars

The matched comparison includes projects for which the July workbook documents the named scope through a linked use-of-funds line, independently of that line’s value. It uses December 29, 2025 through July 31, 2026 for both source sets. The 100 matched projects have 127 linked financial lines with explicit zeros in the reported disbursed cells. Those are line-level records through July 31. An affirmative finding of nonpayment requires coverage across all qualifying payers and transfer stages. The 97 projects with no matched July lines remain in the full December score and outside the paired comparison. The July workbook’s only positive reported disbursement is $389,678.09 for general administration. [Project and period context](../../data/pa-rht/snapshots/december-2026-project-context.csv) · [July report and accounting definitions](reporting-evidence.md)

PennWATCH shows **$25,250,186** across 46 reviewed issues to 44 payee display names at whole-dollar precision. Every issue falls between September 23 and October 30, outside the July comparison. The capture leaves project allocation open and covers a narrower selection of payments than a cash control for the 197 projects requires. The statewide amount of cash lacking a quantified public project allocation is **unestimable**. [Public issuer evidence](public-issuer-search-2026-12-03.md)

## Verification

The score joins the frozen case and context tables by project ID, verifies the 197 IDs and both documentary-candidate dispositions, and preserves blank cash amounts and blank comparisons outside July scope. It records why each project is unresolved rather than imputing a cash value. Independent agent checks reproduced the project frame, matched-period membership, and issuer counts. They checked the two flagged candidates and other material receipt leads. The December searches were exploratory and had prior exposure. The score applies to the identified projects and the captured public records. January’s future worksheet still has all 197 decisions unscored. [December review scope](december-case-review-2026-12-03.md) · [January worksheet guide](../../data/pa-rht/snapshots/README.md)

To reproduce the committed score from the repository root, run `python3 data/pa-rht/snapshots/build_december_scores.py --check`.
