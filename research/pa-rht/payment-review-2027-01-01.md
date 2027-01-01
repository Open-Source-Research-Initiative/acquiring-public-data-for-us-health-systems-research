# Payment evidence before the January cutoff

**Exploratory, January 1, 2027 | #23.** PennWATCH shows 15 more payments to named payees than it did on December 3. None has a verified allocation to a project. The December decisions and the empty January worksheet remain unchanged. These examples test the [decision form](comparison-form.md) using records already seen during development. The [source receipts](../../data/pa-rht/handoff/sources.csv) record access times, versions and locators.

## What the new issuer view establishes

In [PennWATCH](https://www.pennwatch.pa.gov/Spending/PaymentAgencyAppropriation) select payment FY 2026–2027, Search, Human Services, Federal, Rural Health Transformation, Payee Details. Use all vendors and categories. The detail handler needs that session. Both hostnames returned identical HTML. The caption still reads “Fiscal Year to Date Through Nov 2026”. It cannot identify the vintage.

* [61 lines](../../data/pa-rht/handoff/events.csv), 57 display names, September 23 to November 24. All [46 December observations](../../data/pa-rht/issuer/public-issuer-search-2026-12-03.csv) recur with unique matching payee, payment date, display amount, appropriation year, fund, category and subcategory. Reuse their keys. That match prevents adding repeated observations in this comparison. It is not a warrant ID.
* The [15 additional lines](../../data/pa-rht/handoff/november-leads.csv) span November 3–24 and display $12,126,834. The 21 candidate pairs are retrieval leads only. The 46 previously reviewed issues displayed $25,250,186 and yielded zero verified project allocations. Do not extend that review result to the new lines.
* PennWATCH's summary displays $37,377,018. Compare its detail with [Treasury 71175](../../data/pa-rht/issuer/treasury-controls.csv), November 30, pp. 89–90, [captured December 2](../../data/pa-rht/issuer/sources.csv). A January 1 retry of that archive timed out. Do not add December 1's cumulative observation.

| Appropriation year | Issues | Displayed USD | Treasury payments USD | Display less Treasury USD |
| --- | ---: | ---: | ---: | ---: |
| 2025 | 16 | 8,156,550 | 23,518,161.95 | −15,361,611.95 |
| 2026 | 45 | 29,220,470 | 13,858,856.43 | +15,361,613.57 |
| Combined | 61 | 37,377,020 | 37,377,018.38 | +1.62 |

The [November General Fund report](https://www.pa.gov/content/dam/copapwp-pagov/en/budget/documents/publications-and-reports/statusofappropriations/generalfund/2026-11-30-general%20fund%20status.pdf#page=216) adds a third measure. For 71175, column F shows ($703,000.00) on the current ledger (p. 216) and $65,912,430.34 on the prior ledger (p. 290). Preserve the negative sign. The $65,209,430.34 combined posting provides neither an individual refund nor an issue control.

The small combined display difference does not establish rounding, identical membership or complete coverage. Treasury and DHS would need to reconcile fiscal postings, appropriation-year coding, returns and reclassifications against individual issues. The portfolio residual remains **not estimable**.

## Source qualification

| Public source and period | Supported fact, precision and limits |
| --- | --- |
| DHS selections, Bulletin, Treasury grants and federal subawards, 2025–26 | [Register review](register-review-2027-01-01.md). Selection keys belong to the study. Use grant number and exhibit for work, legal parties and restricted USD share. Retain register precision, cents on signed schedules and whole federal display dollars separately. [Fiscal Code sections 201-H to 203-H](https://www.legis.state.pa.us/WU01/LI/LI/US/HTM/1929/0/0176..HTM) identifies DHS and distribution mechanisms. Require event-date delegation for each onward payer. No cash follows from authority alone. |
| FY26 Pennsylvania return via KFF, CMS summaries | [Reporting definitions](reporting-evidence.md), guide pp. 5, 7, 9, 11. December 29, 2025 to July 31, 2026. Local entity and obligation IDs, USD to cents. Cash or accrual permitted. No substantive downstream rows. KFF [edition 28](https://datawrapper.dwcdn.net/ZMuS2/28/dataset.csv) still links the same annual file. [CMS resources](https://www.medicaid.gov/resources-for-states/rural-health/rhtp-resources) returned 403 by direct client, but the public index showed scorecards and obligations. No PA quarterly workbook located by these routes. Filing unknown. |
| PennWATCH versus Treasury and Budget | [Definitions](https://pennwatch.pa.gov/FAQ) and [account controls](../../data/pa-rht/issuer/README.md). Payee issue on Treasury date, whole USD, no allocation key. Treasury reports signed cumulative payments by account in cents. Budget reports posting-based expenditures in cents. Neither series names individual work. Preserve blank versus zero and the distinct periods. |
| Recipient, intermediary and audit records | Public issuer or recipient pages, municipal reports and audit schedules below. Accept actual receipt for named work by a supported date. Record the reporting precision, payer route and legal beneficiary. Test whether a release describes a grant ceiling or actual cash. A site opening, planned expenditure, word such as “funded”, or request-only voucher alone cannot qualify. |

## Apply the form

PW and DHS refer to `source_row` in the January [payment details](../../data/pa-rht/handoff/events.csv) and [register](../../data/pa-rht/handoff/register.csv). PA numbers refer to [July Use of Funds obligations](../../data/pa-rht/reports/use_of_funds.csv). An issue date records when the state issued a payment. It does not establish receipt.

For Cameron, Packer and Birth Care, the [December scores](../../data/pa-rht/snapshots/december-2026-scores.csv) were unresolved using program reports alone and after adding other public records. Both comparisons cover December 29, 2025 through July 31, 2026. Each linked July disbursement cell shows zero. The October payments fall outside that period. Even in October the records do not identify which work the state paid for.

| Record | Strongest fact and deciding record |
| --- | --- |
| [Cameron](cameron.md), PW 5 | October 7, $88,069 displayed. Require the training-room remittance link or a dated project receipt. Keep this test separate. |
| Packer, PW 39 | October 9, $1 million. PA100 and DHS 23 describe cogeneration. Agreement 4100102735 names Packer under another lead, Guthrie's Pulse Center (DHS 178). [Competing evidence](public-recipient-core-2026-12-03.md). Budget October 31 p. 214 shows only $30,391.42 on 2026/71175. Seek DHS's agreement-coded voucher and a year/posting bridge. |
| Birth Care, PW 3 | October 23, $467,410. PA122–123 and DHS 65 support Harvest Drive work. A Bart mailing address and the [collaborative award statement](public-recipient-core-2026-12-03.md) leave the site allocation open. Seek the provider's dated project ledger. |
| Multiple sites, PW 11 and 48 | Cornerstone's $383,840 falls $1,000 below Rogersville PA64+65, with other work at Mt Morris and Greensboro. UHS's $998,287 matches Clarion PA91 but the address points to Shippensburg. [UHS 2025 Form 10-K, Exhibit 21, UHS of Pennsylvania entry](https://www.sec.gov/Archives/edgar/data/352915/000119312526071676/uhs-ex21.htm) lists Clarion and Roxbury under one entity. Require site-coded payment schedules. |
| Pitt, PW 50–52 | The November 12 $37,647 follows the October 23 dental agreement date, unlike the two earlier issues. It also follows the November 9 announcement. It cannot by itself prove receipt by November 9. Separate evaluation, administration and dental costs by agreement and paid invoice. [Earlier review, orders 45–46](../../data/pa-rht/issuer/pennwatch-payment-review.csv). |

### A total can agree while two sites disagree

These are the only two differences between the 66 first-round DHS listings and the grouped July obligations. [First-Tier Entities](../../data/pa-rht/reports/first_tier.csv) rows 47 and 55 also agree with the July amounts. Those cells are part of the same return.

| Site to check | DHS listing | July obligations | PennWATCH payee issue |
| --- | --- | --- | --- |
| Cranberry | Row 54, $415,232 | PA58 + PA59, $185,166 | PW 8, October 26, $185,166 |
| Duncansville | Row 58, $185,166 | PA70 + PA71, $415,232 | PW 16, November 18, $415,232 |
| Total | $600,398 | $600,398 | $600,398 |

Keep both versions. Seek approved site budgets, supplier identities (including Inc. versus LLC), amendments and voucher lines before correcting a listing or attributing a payment.

The [worked examples](../../data/pa-rht/handoff/README.md#worked-cash-checks) test a restricted advance, a pooled transfer with an unknown split, duplicate evidence and a refund. These examples and the cases above inform the [draft for #17](methods-draft-2027-01-01.md). Independent review remains pending.

## Historical checks outside RHTP

In [All Awards](https://www.pa.gov/content/dam/copapwp-pagov/en/budget/documents/programs-and-services/racp/racp-project-awards-itemizations/all%20racp%20awards.xlsx) take column K once per indicated agreement. The release series ends October 29, 2026. The release date cannot date a payment. Recheck the earlier independent source for each stage.

| Source locator | Earlier decision | Later ledger check |
| --- | --- | --- |
| [Auditor General, Appendix C pp. 86–87](https://www.paauditor.gov/wp-content/uploads/audits-archive/Media/Default/Reports/speRACP062712.pdf#page=86), cases 2, 3, 5 | By September 30, 2010 the Children's Home, St. Mary's and Alle-Kiski subgrantees received $5.5m, $1.5m and $1.99m. Accept at reported precision. | K654, K603, K853 show $5.5m, $5.75m and $2.5m. No individual issue dates. |
| Same audit, case 6 and Aldan ledger | Port of Bucks has explicit zero subgrantee receipt through that date. Aldan has no such finding. | K875 shows $700,000 cumulative. K4079 is blank. Neither proves all-route nonpayment. |
| [Lancaster authority, 2023 Redevelopment Authority Audit](https://lchra.com/resources/document-center/financial-statements/), note C.2.a, PDF p. 15 | Final $37,500 received in 2023 for the tower project. Keep the separate 2019 payment language and seek the closeout ledger before dating other cash. | K2420 shows $1.5m. Do not add the final receipt again. |
| [Phoenixville, Finance Committee, November 28, 2023](https://phoenixville.org/CivicSend/ViewMessage/message/216800) | Borough reports receipt of $1.5m for recreation and $1.75m for the fire station by the meeting. | K2778 and K3175 agree. Preserve two projects. |
| [Reading controls](calibration.md), Treasury VK 50254 and 50312 | Keep two $222,993.36 issues on distinct references per the prior check. | Both direct retries timed out. No fresh verification or RHTP credit. |

The Lancaster passage was visible in the indexed copy of `2023-Redevelopment-Authority-audit.pdf` on January 1. The publisher's PDF returned 404 on direct retrieval. The UHS corporate PDF returned 403, but the SEC exhibit was readable. These controls cannot estimate in-program sensitivity.

## Review needed

Retain two independent judgments for every proposed payment, finding of nonpayment across all routes or material conflict. Each should identify the source and capture date, authority, payer, payee, site, work, event interval, status, share and evidence linking it to the project. Keep disagreements unresolved until Cole Lyons or a designated human adjudicates.

Apply the [independent search procedure](snapshot-runbook.md#independent-scoring-review) to up to 16 unresolved projects per observation. Follow the specified order for funding route, date band, shared payee and failed access, then fill remaining places by the prescribed ranking. Use the same January sample when revisiting January in April. No sample was drawn or January decision scored here.
