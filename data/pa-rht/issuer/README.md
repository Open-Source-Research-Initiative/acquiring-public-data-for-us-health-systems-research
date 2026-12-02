# Pennsylvania issuer records collected December 2, 2026

The Pennsylvania Treasury reported **$37,377,018.38** in signed fiscal-year-to-date payments on Human Services program account 71175 at November 30 and December 1. Earlier month-end totals were $0.00 on August 31, $28,925.69 on September 30 and $25,250,185.32 on October 30. These figures cover the appropriation. Its individual projects and payees do not appear in Treasury's Status of Appropriations report. [Treasury monthly archive](https://www.patreasury.gov/tabs/) · [November 30 archive](https://www.patreasury.gov/tabs/soa/monthly/SOA2026-11-30.zip) · [December 1 report](https://www.patreasury.gov/tabs/soa/daily/SOA2026-12-01.pdf)

The [organization-name candidate queue](payee-candidates.md) identifies possible register projects for all 46 extracted PennWATCH payment rows and preserves payees without a candidate. The [recipient records](recipient-checks.md) document searches for independent evidence of the work.

The subsequent [review of all 46 issues](payment-review.md) adds legal-name and site leads for all 13 original abstentions, records one disposition per issue, and identifies the source record needed in each case.

## Two fiscal series

| Reporting month | Treasury 71175 payments, combining appropriation-year lines shown | Office of the Budget 71175 expenditures, combining appropriation-year lines shown |
|---|---:|---:|
| June 2026 | $0.00 | Expenditure field blank |
| July 2026 | $0.00 | Expenditure fields blank |
| August 2026 | $0.00 | $39,720,279.49 |
| September 2026 | $28,925.69 | $41,294,413.37 |
| October 2026 | $25,250,185.32 | $62,972,292.61 |
| November 2026 | $37,377,018.38 | Report absent from the Budget index on December 2 |

[treasury-controls.csv](treasury-controls.csv) contains 53 published account rows at 10 dates. June belongs to the preceding Pennsylvania fiscal year. December 1 is a separate daily observation. [fiscal-controls.csv](fiscal-controls.csv) contains 25 rows from five monthly Budget reports. The two agencies used different reporting dates in October (Treasury October 30, Budget October 31) and report different administrative events. The spending portal uses the Treasury payment date. The budget portal uses the posting date. The subtraction between sources does not measure missing cash. June's Budget report includes year-end adjustments and appropriations signed in July. July's Budget document and listing specify the month, while the URL spells July 30. We leave its exact day empty. [Office of the Budget reports](https://www.pa.gov/agencies/budget/publications-and-reports/status-of-appropriations) · [PennWATCH definitions](https://www.pennwatch.pa.gov/FAQ)

All money columns ending in `_cents` are signed integer cents. Blank Budget cells preserve blank displayed fields. Explicit Treasury zeroes are numeric zero. When an account is absent from an edition it has no row. Preserve `source_id`, `fund_symbol`, agency and `appropriation_year` as the row key. `pdf_page` is one-based, including cover pages. Treasury's report fiscal year, accounting period and appropriation year are retained separately. Its accounting year follows Pennsylvania's fiscal cycle and cannot substitute for the CMS budget period.

| Account and agency | Treasury payments through December 1 | Interpretation |
|---|---:|---|
| 71175, Human Services | $37,377,018.38 | $23,518,161.95 on appropriation year 2025 and $13,858,856.43 on year 2026. |
| 71180, Human Services | $550,197.41 | Separate administration line, comprising $159,057.66 on year 2025 and $391,139.75 on year 2026. |
| 80940, Health | $0.00 | Restricted account executive authorization of $40,317,000, year 2026. |
| 80941, Aging | $0.00 | Restricted account executive authorization of $2,307,000, year 2026. |

Treasury's November 24–25 rows show equal and opposite changes of $4,067,419.13 between 71175's two appropriation-year balances. The combined balance held steady. This demonstrates one recoding pattern that aggregate or rounded payee matches cannot resolve. At July 31, a zero *net* appropriation balance alone cannot establish that every project had zero issued payments. [November 24](https://www.patreasury.gov/tabs/soa/daily/SOA2026-11-24.pdf) · [November 25](https://www.patreasury.gov/tabs/soa/daily/SOA2026-11-25.pdf)

## Three development cases

[development-payees.csv](development-payees.csv) identifies three previously exposed payees in fresh Treasury-date PennWATCH rows. Each row establishes a positive state issue to that payee under the named appropriation. The published fields give whole dollars, recipient, appropriation year and issue date. Project, award, voucher and invoice identifiers are absent. The three displayed payments total $1,555,479. Their project-attributed amount remains unknown. These observations are included in the [category extract](pennwatch-category.md) and must not be added again.

| Legal/display payee | DHS project and authorized amount | Public payment row | Remaining evidence |
|---|---|---|---|
| Cameron County Ambulance | Conference/EMS training-room expansion, $88,068.72 | October 7, $88,069 | The supplier and rounded amount support the match candidate. There is no published cross-reference or explicit receipt for the training-room funding in the inspected records. |
| Robert Packer Hospital | Cogeneration engine upgrade, $1,000,000.00 | October 9, $1,000,000 | The exact displayed match leaves the project reference unresolved. Distinct posting and payment dates and changing appropriation-year allocations preclude resolving it from the budget line. |
| Birth Care & Fam Health Service | Harvest Drive/Gordonville maternity diagnostics and infusion, $467,410.00 | October 23, $467,410 | The paying record identifies a Bart mailing address for the organization. Confirm allocation specifically to the Harvest Drive project. |

DHS recipient table locations are the rows beginning with those names. The saved category HTML locators are lines 80, 539 and 566, respectively. The Cameron-only modal independently reproduced the same date and amount through a second view of the same state system. It labels its coverage through October. The category view labels its coverage through November. The latest underlying date of each category must be checked in its actual rows. [DHS authorized projects](https://www.pa.gov/agencies/dhs/programs-services/healthcare/rural-health/rural-health-eligible-projects) · [PennWATCH category form](https://www.pennwatch.pa.gov/Spending/ExpenditureSubCategory) · [PennWATCH payee form](https://www.pennwatch.pa.gov/Spending/Payments)

### Cameron follow-up

The CMS obligations PDF, page 77, identifies the $88,068.72 training-room authorization. Two other sources document distinct Cameron funding. June 18, 2025 county minutes, page 2, record an $89,000 ME Foundation grant for building improvements before RHTP began. HHS records an October 8, 2026 federal award action of $250,000 for a vehicle. Neither supports the state's October 7 payment for the named room. [CMS report](https://www.medicaid.gov/resources-for-states/rural-health/rhtp-resources/RHTP-Obligated-Funds-20261014.pdf#page=77) · [June 2025 minutes](https://cms8.revize.com/revize/cameronpa/6.18.25%20Meeting%20Minutes.pdf#page=2) · [HRSA vehicle award](https://taggs.hhs.gov/Detail/AwardDetail?arg_AwardNum=GE1HS60053&arg_ProgOfficeCode=2)

On December 2 the collector inspected four county meeting minutes for October 1, 15, 22 and November 5, plus six published agendas for October 1, 15, 22, November 5, 19 and December 3. The December 3 agenda was posted on December 2. October 1 minutes discuss potential regional transformation funding. The November 19 agenda identifies a special recognition for an ambulance representative. No inspected item connects a payment to the training room; the December 3 agenda is prospective. The county agenda index labels the November 19 document as November 9; the file date and document control. The project evidence issue contained no reader comments. These records cover selected public sources and the county is a separate body from the provider. [County minutes](https://www.cameroncountypa.com/government/commissioners/minutes.php) · [County agendas](https://www.cameroncountypa.com/government/commissioners/agendas.php) · [Development issue](https://github.com/Open-Source-Research-Initiative/acquiring-public-data-for-us-health-systems-research/issues/16)

## Reproduction

[sources.csv](sources.csv) records retrieval times in UTC, actual byte counts, SHA-256 hashes and source URLs for the 38 directly inspected downloads. Two detail URLs require session state. Start on the public form, choose state fiscal year 2026–27 and select Human Services. The category branch uses Federal Payments - Institution Higher Ed-Non-State and Federal, then opens Human Services payee details. For the Cameron-only view, search the displayed name CAMERON COUNTY AMBULANCE and open Federal. Fresh direct links without form state returned HTTP 500. Two other direct payee searches yielded no data, while the agency/category route returned all three rows. The guessed November Budget PDF and December 2 Treasury daily PDF returned HTTP 404 when checked at approximately 21:29 UTC. The November Treasury monthly archive was available and its PDF bytes matched the November 30 daily report. ["Status of Appropriation" archive](https://www.patreasury.gov/tabs/) · [PennWATCH](https://www.pennwatch.pa.gov/Spending/Payments)

Run the scripts below from the project root, setting `raw_dir` to the bundle's `sources/issuer` directory. The first script needs PyMuPDF. The second uses the Python standard library. The source index contains the inputs needed for replay. The separate category capture and extractor have their own provenance. The December 2 acquisition and checks were performed by Codex under Cole Lyons's direction. Human project-payment review is pending.

```bash
python3 data/pa-rht/issuer/extract_controls.py "$raw_dir"
python3 data/pa-rht/issuer/extract_payees.py "$raw_dir"
```
