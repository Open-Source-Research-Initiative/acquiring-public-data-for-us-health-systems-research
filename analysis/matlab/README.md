# Pennsylvania payment comparison in MATLAB

From the repository root or the extracted download:

```matlab
addpath('analysis/matlab')
result = comparePaRhtPaymentSources();
disp(result.byWindow)
disp(result.decemberDiagnostics)
controls = checkPaRhtPaymentRules();
testPaRhtPaymentComparison
```

The default call reproduces the exploratory December decisions over the matched July report period. Expect 100 paired unresolved projects, 97 projects outside the matched scope, 127 explicit report zeros and all 46 reviewed PennWATCH issues after July. The original `loadPaRht()` and `runPaRhtPaperReplications()` entry points remain available.

## Review a later observation

Use the comparison-ready worksheet and evidence register in the download's `review-copies` folder. Keep one worksheet per observation. January's evidence, the April reassessment of January financial events, and the April financial observation use separate copies. Supply reviewed copies to MATLAB as follows:

```matlab
result = comparePaRhtPaymentSources("decision-copy.csv", "evidence-copy.csv");
disp(result.coverage)
disp(result.byWindow)
disp(result.changed)
```

Keep all 197 project IDs in each worksheet. The report-only and expanded decisions share one pair of start and end dates per project. Document the report edition, covered projects and latest fully supported financial window before comparing outcomes. Give distinct windows or release scopes different `matched_scope_id` values. A scope ID must refer to a single report edition and financial interval. The worksheet's observation and cutoff fields apply to every row.

- Use `matched_period_assessability = assessable` when a supported comparison window and report scope exist. Fill `matched_scope_id`, `matched_report_edition`, the window dates and each decision separately. Record `not_assessable` where a comparison lacks sufficient report coverage and leave the paired decisions blank.
- Use `review_status = finalized` after completing the pair, saving the report-only decision first. Cite evidence IDs separated by `|` and use `verified_positive`, `affirmatively_absent` or `unresolved`. Describe changes in `missing_link_or_access_gap`. Record independent review for conclusive decisions and material conflicts. A proposed or incomplete judgment stays pending.
- In the evidence register, use `program_report` or `supplemental_public` for `source_set` and `public` for unrestricted qualifying access. Record first capture with a UTC offset, and the public release date or timestamp if known. Preserve source edition, lineage and locator. The report-only column accepts citations from the program report source set.
- Use `payment_support = qualifying_positive` only after reviewing authority, actual cash, and attribution to the named work. For `all_routes_absent`, document verified coverage of every qualifying route for the scope and period. Evidence that is useful only for context may carry `context_only`. A positive transfer needs a canonical transfer ID, payer, payee, status, stage, and supported date bounds. Leave the amount blank if a positive share is documented and its amount is unknown.
- A paid-by date gives an upper bound. Supply the earliest supportable date based on the source and funding authority if known. A bound that spans the comparison start or end stays indeterminate. A paid-by report dated in a later reporting period needs more specific evidence to establish payment by the earlier cutoff.

`result.coverage` describes all 197 rows. `result.byWindow` and `result.transitions` count finalized pairs within each declared scope and financial window. `result.changed` includes both added and removed verification. The runner checks worksheet structure, citation eligibility and temporal fit. The reviewer establishes what the records mean and whether any correction supersedes earlier evidence. Future worksheet amounts remain at evidence level pending transfer and allocation reconciliation. The paired project counts do not supply a statewide cash total.

The source comparisons run with base MATLAB and local CSV files. The archived December summary and four-state case decisions were independently recomputed in Python. The MATLAB sources passed syntax parsing on BuilderBob. [Four-state stress tests](../../research/pa-rht/payment-rule-stress-test-2026-12-03.md) · [Snapshot forms](../../data/pa-rht/snapshots/README.md)

## Native MATLAB verification

Cole Lyons reported a successful run in **MATLAB R2026b Update 1** from the extracted December 3 package `pa-rht-payment-comparison-matlab.zip`. The [archived download](../../downloads/pa-rht-payment-comparison-matlab.zip) matches SHA-256 `8e1df147b8bd031b0b41c28a111a3c2479323e167a052921dd23df8ec076ddfb`.

- For the July 31 comparison, both source sets verified zero payments and left all 100 matched projects unresolved. The run reproduced 127 explicit zero disbursement entries, 46 PennWATCH issues after the matched period, and 97 projects outside the matched scope.
- All 15 four-state controls passed, with eight qualifying scenarios and seven unresolved. The self-test also passed simulated gains and removals of verification.
- January, January reassessed with April evidence, and April each loaded with 197 pending project rows and zero scored windows. These results establish that the unscored review copies load correctly.
