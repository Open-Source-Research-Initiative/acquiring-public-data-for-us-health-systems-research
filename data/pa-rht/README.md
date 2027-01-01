# Pennsylvania RHTP data for local MATLAB analysis

Each row of the Pennsylvania Department of Human Services register identifies announced work. The research question asks which of those projects public records can connect to a positive payment by the Commonwealth or an authorized intermediary. This package gives the analyst the register and prepared financial sources to investigate that link. A project-level decision also requires dated evidence connecting the payer, payee and named work. [Current study protocol](../../research/pa-rht/protocol.md)

The [public-record search guide](../../research/pa-rht/records-to-search.md) identifies additional sources for project-specific receipts, legal payment authority and delivery, including municipal finance packets, audit schedules, bond disclosures and facility records.

For January and April use the [reconciled public project frame](frame/reconciled-projects-2026-12-03.csv) with its [inclusion and overlap decisions](../../research/pa-rht/announcement-reconciliation-2026-12-03.md). The December MATLAB archive represents the original 179-selection edition.

The [January 1 handoff](handoff/README.md) compares the later DHS register and PennWATCH observations with the frozen files. It includes pending links, controls and separate MATLAB import instructions. The January follow-up remains unscored.

## Import in MATLAB

Start in the extracted repository directory containing `analysis` and `data`. Run these commands in the MATLAB Command Window. The importer uses the location of its own file to find the CSVs. No network connection, add-on toolbox or path to BuilderBob is needed.

```matlab
addpath(fullfile(pwd, 'analysis', 'matlab'))
D = loadPaRht();
disp(D.inventory)
D.projects(1:5, {'record_key','recipient_label','work_label','listed_amount_usd_cents'})
```

For a command-line check, run the following from the same directory.

```sh
matlab -batch "addpath(fullfile(pwd,'analysis','matlab')); D=loadPaRht(); disp(D.inventory)"
```

The inventory gives row counts for 16 tables. The importer also checks that the candidate queue covers every PennWATCH category row, that every nonblank project key and recipient label exists in the register, and that abstentions are preserved. The importer checks the complete header, count and unique source locator for each table, then verifies the frozen 179 project keys are unique and their listed awards sum to $120,106,760.67. The full list of included CSVs, their expected columns and keys are machine readable. [Input manifest](../../analysis/matlab/inputs.csv) · [MATLAB loader](../../analysis/matlab/loadPaRht.m)

## Reading the tables

| MATLAB table | Unit and time | What the source supports |
| --- | --- | --- |
| `D.projects` | One frozen DHS register entry. | Published award amounts and the named work. `record_key` identifies a project in this freeze. `source_row` locates it in the DHS edition. `work_label` is a research-team description. |
| `D.announcementSources` | One source check for the announcement search. | Preserves the capture date, status and file reference, including limits on access. |
| `D.nachcCrosswalk` | One National Association of Community Health Centers tracker entry checked against the DHS register. | Source list and register values are separate. Records republished from DHS share that source lineage and provide no additional payment evidence. |
| `D.annualCrosswalk` | One use-of-funds return entry compared with announced work. | The reviewer-supplied `register_record_key` identifies overlap with a frozen register project where evidence supports it. The crosswalk can map multiple obligations to one project. It supplies a lead for financial adjudication. |
| `D.regionalBoardScreen` | One dated regional board document screened. | Meeting minutes and matching pages are discovery leads for specific actions, authority and records of the reporting body. A keyword hit has no payment disposition. |
| `D.firstTier`, `D.useOfFunds`, `D.downstream` | One substantive row of the corresponding Pennsylvania FY2026 annual return worksheet, covering December 29, 2025 through July 31, 2026. | The entity, activity, obligation or disbursement reported at that tier. Preserve the reporting basis and verify actual cash movement and project allocation for each candidate. Worksheet identifiers are local to the return. |
| `D.fiscalControls` | One state appropriation-account observation at the reported snapshot. | Budget posting and appropriation context. The dates, amounts and accounting basis may differ from Treasury issues. |
| `D.treasuryControls` | One Treasury status-of-appropriations account observation for a reporting period and fiscal year. | Cumulative agency-account payments and available balance. Use the reported account, business meaning and cutoff. Adding snapshots would count repeated values. |
| `D.categoryPayees` | One program line displayed for a payee in the two captured PennWATCH categories, “Federal Payments - Institution Higher Ed-Non-State” (44 rows) and “Other Specialized Services” (2 rows). | Payee-level payment evidence at whole-dollar display precision. Source ID plus row identifies a displayed line. The research record for a development case can point to one of those same payments; use one canonical transfer for overlapping observations. Use the capture, payee, appropriation and date to investigate the identity of the transfer. |
| `D.payeeCandidates` | One PennWATCH source row paired with a possible DHS project, or one row with a blank project key when the search abstained. | Candidate links guide document retrieval. Join `source_id` and `source_row` to `D.categoryPayees` and a nonblank `register_record_key` to `D.projects.record_key`. A source row may have multiple candidates; its displayed amount remains solely in the payee table. Only adjudicated evidence can establish a project payment. |
| `D.developmentPayees` | Previously investigated payee cases. | Illustrates the distinction between a known payment to a payee and proof of its allocation to one project. PennWATCH display precision is recorded as supplied. |
| `D.federalActions`, `D.federalAccounts`, `D.subawards` | Federal award actions, budget-account observations, and reported subaward rows, respectively. | Federal funding and downstream award authority; identifiers and descriptions can locate other records. These sources occupy different stages and may repeat cumulative amounts or obligations. |

**Source texts and reproduction.** The public MATLAB ZIP contains the prepared tables, short work descriptions, extraction code and source references. The separate local source archive holds the original captures and two enriched tables. Use `sources/frame/projects-with-source-descriptions.csv` for the exact DHS description, matching `record_key`. Use `sources/reports/use_of_funds_source.csv` for the annual return’s exact description, matching both `workbook_row` and `obligation_id` within that edition. The public ZIP can be imported independently.

Without the companion archive, retrieve the DHS register and Pennsylvania workbook directly from the source links, compare their SHA-256 digests to the recorded edition and run the appropriate extractor. Keep a later or changed capture as a new edition. The source folders document publisher, dates, retrieval instructions and coverage. [DHS register provenance](frame/register-source.json) · [Pennsylvania annual return source receipt](../../research/pa-rht/annual-report-source.json) · [DHS register](https://www.pa.gov/agencies/dhs/programs-services/healthcare/rural-health/rural-health-eligible-projects) · [Pennsylvania workbook](https://kffhealthnews.org/wp-content/uploads/sites/8/2026/11/PA.xlsx)

### Amounts and identifiers

All identifier columns, source row locators and source date labels are imported as MATLAB strings. This preserves leading zeros, local labels and interval evidence. Variables ending in `_cents` accept signed whole-cent text only. MATLAB stores them as integer-valued doubles strictly inside its exact integer range. A source blank is `NaN` and an explicit zero is numeric `0`. Use `ismissing` or `isnan` before interpreting either. Whole-dollar or rounded display fields remain text at their published precision. A count or amount imported from a return retains the accounting meaning of that specific field.

The July annual return has 103 first-tier entries, 137 use-of-funds entries and zero substantive downstream entries. The downstream table therefore has column names and zero rows. It makes no project assignments. The same payment may appear in more than one publication, or at issuer and recipient stages. Similar names, amounts, dates and geographic areas are search leads. Do not combine federal outlays to Pennsylvania, state payments to a payee and onward payments as if they were different dollars spent on named work.

To check the three import conventions against published cells in this edition, run the following after loading the data.

```matlab
assert(any(D.federalActions.modification_number == "00"))
assert(any(D.federalActions.federal_action_obligation_cents == 0))
assert(any(isnan(D.useOfFunds.administrative_costs_cents)))
```

## Pending analyst decisions

1. Reconcile other dated announcement routes against the frozen frame. Record source coverage and uncertainty, distinct named work, amendments and duplicates. Report any additional eligible projects in a separately identified frame.
2. Retain a unique locator for each independent source assertion, including record vintage, publisher, public availability, financial cutoff, date or interval, currency precision and accounting basis. For each intermediary, preserve the document establishing payment authority effective on the event date.
3. For each observed issuer payment or recipient receipt, create a canonical transfer with its payer, payee, transfer stage, identifier, amount or amount status, and documented voids, returns or replacements. Use a separate allocation table to attach one transfer to one or more `record_key` values. A partial or unknown positive share requires explicit source support.
4. Create per-project, per-snapshot decisions after reviewing the evidence. Preserve findings for the financial report alone and the full public search for the same financial period. Distinguish affirmative project-wide zero, narrower stage-specific nonreceipt, unresolved allocation, source lag, uncertain basis, access failure and conflicting evidence. Track any independently evidenced work milestone and its date separately.
5. Count each project with a verified qualifying transfer once. Sum only individually attributable, nonduplicated amounts at the same transfer stage, and retain how many verified positives lack a known amount. Calculate cash lacking project allocation only against a complete, same-scope and same-period cash control. When that control is missing, the statewide residual is **not estimable**.

The queue comprises 60 review rows for 46 PennWATCH source lines. Thirteen lines have no name candidate, 24 have one and nine have multiple candidates. The 47 proposed pairs touch 42 distinct register projects. Every proposed pair still requires financial attribution. The final canonical transfers, allocations, project-by-date decisions and portfolio residual await source review. [Payment decisions, timing and dollar measures](../../research/pa-rht/protocol.md)

## Verification of this handoff

A separate Python readback checked the packaged input schemas, row counts, source locators, integer-cent representation, 179-project frame total, both announcement crosswalks, and all payee-queue links, source groups and abstentions. MISS_HIT Core 0.9.44 parsed the MATLAB file. Cole Lyons verified the extracted package on Windows in MATLAB R2026b Update 1. The native run imported all 16 tables and 824 rows, preserved 136 explicit disbursement zeros, and returned NaN for the 131 blank administrative-cost cells. The subsequent [46-row review ledger](issuer/pennwatch-payment-review.csv) and [findings and checks](issuer/payment-review.md) are available separately from the frozen package.
