# Project and payment handoff v1 | January 1, 2027

Pennsylvania's Department of Human Services (DHS) now lists 210 rows. The [announcement review](../../../research/pa-rht/register-review-2027-01-01.md) accounts for all 179 original selections and examines the other 31 rows. Keep the December frame of 197 identified projects for review. The [payment checks](../../../research/pa-rht/payment-review-2027-01-01.md) trace 46 previously reviewed PennWATCH entries and 15 more awaiting review. No new project allocation has been verified.

This is an exploratory update for #22, #23 and #24. Keep the two editions separate. Appending the tables would duplicate observations. Leave the January worksheet unscored.

## Trace a case by hand

1. Find `source_row` 62 in [register.csv](register.csv). Its `frozen_row` points to row 62 of the [December selection list](../frame/projects.csv). Both show $88,068.72 for Cameron County Ambulance Service. Row numbers count data rows only. For a reordered example, January row 125 points to December row 99.
2. Follow Cameron's `july_scope_ids` value `PA124` to [Use of Funds](../reports/use_of_funds.csv). Workbook row 127 shows the obligation and zero disbursed through July 31. Use the obligation ID to join, even where its number differs from the worksheet row.
3. Find `source_row` 5 in [events.csv](events.csv). It shows an October 7 issue of $88,069. Its `prior_body_row` and `event_id` trace two earlier observations of the same payee entry. The record lacks a reference to the training room. [Cameron remains unresolved](../../../research/pa-rht/cameron.md).

## Dictionary and joins

Use UTF-8 CSV with headers. Keep identifiers and locators as strings. USD amounts ending in `_cents` are signed integer minor units. Preserve the printed precision when the source shows fewer decimals. Blank means missing or inapplicable as specified below. A reported zero is distinct.

| Table and unit | Keys and fields |
| --- | --- |
| [Projects](../frame/reconciled-projects-2026-12-03.csv), one identified project | `project_id` anchors all 197 rows. `frozen_register_keys` gives zero, one or two [selection keys](../frame/projects.csv) separated by a vertical bar. Keep party and work components separate. `public_by_date` is an upper bound. Split `authorization_amount_usd_cents` by `amount_basis`. Never pool the 178 DHS-based projects with the 19 obligation-based additions for an award total. |
| [Register](register.csv), one DHS row at this capture | `source_row` locates the January entry. `edition_key` hashes its six normalized cells. `frozen_row` and `frozen_key` locate the December selection, both blank for the 31 additional entries. `comparison_project_id` points to related work in the December frame, blank where none was admitted. `july_scope_ids` lists possible July obligation IDs separated by vertical bars. A blank means no proposed link. Recipient, amount, cents, region, initiative and route reflect this edition. See the [row decisions](../../../research/pa-rht/register-review-2027-01-01.md#decisions-on-changed-scope) for `disposition`. |
| [Sources](sources.csv), one downloaded edition | `source_id` identifies the local capture. `lineage` groups shared origins. Publisher, locator, coverage, evidence level and precision qualify the URL, UTC retrieval time, byte count and SHA-256. For first captures predating this refresh retain the [prior receipts](../README.md). |
| [Authorities](authorities.csv), one payer route | `authority_id` identifies the payer, stage, source and provision. Scope and limit distinguish statutory power from approval. For a delegate require a separate dated grant or instrument covering payer, work and event interval. No such route is assigned here. |
| [Events](events.csv), one displayed state issue | `event_id` reuses the original [review key](../issuer/pennwatch-payment-review.csv) or assigns `PW-20270101-<row>` at first observation here. `source_id` plus `source_row` locates the new detail. `prior_body_row` points to [December 3](../issuer/public-issuer-search-2026-12-03.csv), blank if new. These are provisional movement keys. No warrant is exposed. `authority_id`, `stage`, displayed payee, `event_date` (both interval bounds), currency, whole `displayed_dollars`, appropriation year, fund and category describe the issue. `allocation_status` distinguishes prior unresolved review from new lines awaiting review. |
| [November leads](november-leads.csv), one possible link | `event_id` and `candidate_project_id` identify a search lead with a reason. Use [December context](../snapshots/december-2026-project-context.csv) for prior leads. Joining leads to cash multiplies amounts. Never sum that join. |
| [Assignments](assignments.csv), one accepted share per observation, event, project and optional component | Empty by design. `component_key` is blank for whole-project scope. `evidence_id` resolves to a public project link in that observation's evidence register. `review_reference` must locate both judgments and any resolution. `share_status` is `measured` with signed cents, or `positive_unknown` with blank cents and evidence of a strictly positive share. A pool without evidence per project has no assignment. Do not mix parent and component shares for the same money. |
| [Decisions](../snapshots/december-2026-scores.csv), one project per snapshot | December scores retain both matched decisions, full result and reasons. Follow-up [decisions and evidence](../snapshots/README.md) use `observation_id` plus `project_id` and edition-specific `evidence_id`. Retain every project, even if unassessable. Keep event bounds, access, capture, authority, precision and work link on the evidence. Map multiple source records to one `transfer_id` (= event ID). Use `related_transfer_id` for a separate stage, refund, void or replacement. |

**Review before importing a later edition.** Use the [project form](../../../research/pa-rht/comparison-form.md). Record a recipient receipt against the same movement as its issuer record only when a shared reference or documented crosswalk supports identity. If two records might describe one payment, withhold the disputed amount until resolved. For corrections preserve the predecessor ID, status and effective date in the evidence register. Exclude a voided original, count a genuine replacement once, and link a refund to its original stage and project. A recorded issue does not by itself prove receipt or completion.

Record the event interval separately from the first public capture. A paid-by date gives only an upper bound. If the interval crosses a cutoff, leave the timing unresolved. Exclude records available only by request. Save the report-only decision before adding other sources. Record the full-period decision separately. Require two independent judgments and any necessary adjudication before counting a payment or concluding that no payment occurred. The latter also requires explicit coverage of every qualifying route.

## Import and check

From the repository root, use the existing text reader. Keep this supplement outside the two frozen downloads.

```matlab
addpath('analysis/matlab')
readPA = @(file) readPaRhtCsv(fullfile('data','pa-rht',file));
P = readPA('frame/reconciled-projects-2026-12-03.csv');
D = readPA('snapshots/december-2026-scores.csv');
R = readPA('handoff/register.csv');
S = readPA('handoff/sources.csv');
A = readPA('handoff/authorities.csv');
E = readPA('handoff/events.csv');
L = readPA('handoff/november-leads.csv');
X = readPA('handoff/assignments.csv');
assert(height(P)==197 && numel(unique(P.project_id))==197)
assert(isequal(sort(P.project_id),sort(D.project_id)))
assert(height(R)==210 && sum(~ismissing(R.frozen_key))==179)
assert(height(E)==61 && numel(unique(E.event_id))==61 && height(X)==0)
assert(all(ismember(E.source_id,S.source_id)) && all(ismember(E.authority_id,A.authority_id)))
assert(all(ismember(L.event_id,E.event_id)) && all(ismember(L.candidate_project_id,P.project_id)))
assert(sum(str2double(E.displayed_dollars))==37377020)
```

### Check the public files or rebuild from source

Run `python data/pa-rht/handoff/test_handoff.py -v` from the repository root. This checks the published tables and replays the issuer matching offline. It cannot authenticate the original HTML.

For a source rebuild, compare your [DHS](https://www.pa.gov/agencies/dhs/programs-services/healthcare/rural-health/rural-health-eligible-projects) and [PennWATCH](https://www.pennwatch.pa.gov/Spending/PaymentAgencyAppropriation) captures with the SHA-256 values in [sources.csv](sources.csv). Both pages can change. The PennWATCH detail requires a search session. Keep raw responses outside the repository and retain different editions separately.

Save the matching HTML files as `register` and `pw-detail` in `SOURCE_DIR`. Run `python data/pa-rht/handoff/build_handoff.py SOURCE_DIR OUTPUT_DIR` in the repository root and compare the two resulting CSVs byte for byte with the published files. Use a separate output directory. Add `--descriptions` for a private companion outside the repository. The Python 3.12 checks and rebuild passed locally. The new MATLAB commands await a native run.

## Worked cash checks

The [tests](test_handoff.py) use invented exact USD amounts. Combine only distinct movements at one stage. Assume all cases below belong to one period and cohort and the indicated shares are independently confirmed.

| Event | Project and award | Effect |
| --- | --- | --- |
| E1, restricted $30 advance plus a copy documenting receipt | A, $100 | One verified project, $100 award value, $30 attributable. Count the movement once. |
| E2, authorized onward payment of those $30 to A's vendor | A | No second project. Report $30 in the separate onward series. |
| E3, $60 batch, positive shares for B and C, split unknown | B, $80 and C, $50 | Two more verified projects, $130 more award value, two unknown shares. All $60 lacks a quantified allocation. |
| E4, $5 refund linked to E1 | A | Keep historical verification. Report $30 gross, $5 returned, $25 net. A void instead invalidates the erroneous original. |
| E5, $7 paid to a common payee without any work link | None established | Add $7 to unallocated cash. No new verified project. |

Thus 3/3 projects have evidence, with $230 of associated awards, $30 of quantified gross state cash and $67 of observed gross cash without a quantified allocation. The $60 subset has identified beneficiaries. In a separate check using only E1–E3, allocate E3 as $40 to A and $20 to B. Two projects qualify with $180 of awards, $90 of attributable state cash and no unallocated state cash in those events. An actual transfer with unknown total may support the count but contributes no invented dollars.

**Study limits.** December's exploratory denominator is 197, with 100 paired over July and 97 outside matched scope. Keep the original 179-selection comparison. With no accepted assignments here, report only the source amounts and separate display subtotals. Do not infer zero statewide cash. A system residual requires a complete public total for the same cohort, payer, funding, stage, period, evidence cutoff, accounting basis and correction policy. Reconcile administration, unrelated work, reissues, timing, returns and voids first. Subtract only measured allocations of those movements. The [year-level conflict](../../../research/pa-rht/payment-review-2027-01-01.md) precludes that calculation.
