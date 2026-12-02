# December 2 review of the 46 PennWATCH payment rows

Cole Lyons reported a successful Windows run of the December 2 package in MATLAB R2026b Update 1 and supplied the completed [46-row review ledger](pennwatch-payment-review.csv). Every issue has a payee, a research lead and a description of the specific record needed to tie it to named work. **The review verified a project allocation for 0 of the 46 issues.** The 46 payment records total $25,250,186 at PennWATCH's displayed whole-dollar precision. All 46 project-allocated amount cells are blank. The statewide project count remains open. A statewide amount of paid cash without a public project allocation requires complete cash coverage for a comparable set of projects, payers, dates and transfer stages. [Original PennWATCH coverage](pennwatch-category.md) · [Study payment criteria](../../../research/pa-rht/protocol.md)

## What the review added

| Measure | December result |
| --- | --- |
| Original organization-name search | 24 payee rows had one registered candidate, nine had several, and 13 had none. The source lists 46 payments to 44 payee names. |
| Additional legal-name, alias and site searches | The review proposed 15 project links across the 13 previously unmatched payment rows. Twelve gained one candidate each. One gained three competing sites. |
| All search leads | 36 payment rows have one candidate and 10 have several. The 62 payment–project pairs reach 57 distinct frozen register entries. A candidate identifies which records to seek. |
| Amount agreement | Using the candidates recorded for each payment, 38 rows match the listed award for at least one candidate exactly at the precision displayed. Four more are within $1, for 42 of 46 inclusive. The extra absolute differences are 28¢, 46¢, 46¢ and $1.00. |
| Review decisions | Every issue is coded “Unresolved project allocation.” The two University of Pittsburgh rows share one separate recipient-level lead. A project-specific recipient ledger entry could qualify a project even if its corresponding state issue remained unidentified. |

The CSV preserves the reviewer's evidence notes, citations, primary search strings and proposed next record. Join `source_file` and `source_html_body_row` to `source_id` and `source_row` in the original [PennWATCH collection](pennwatch-category-payees.csv). Each row carries both the original and supplemental register keys. Links separated by a vertical bar are alternative candidates. The amount check multiplies the displayed whole dollars by 100, takes the absolute difference from each candidate's listed award in cents, then retains the smallest difference per payment row. There is no inferred rounding rule, partial-payment fraction or split across sites. The same award value can occur for several unrelated projects. [Frozen DHS entries](../frame/projects.csv) · [Original search](payee-candidates.md)

## Three cases for follow-up

- **Meadville Medical Center, PennWATCH body row 898.** The $997,900 issue on October 26 matches both the AHU-18 award and July obligation PA99. The hospital announced two phases of rooftop crane work. Its notices establish the site and schedule. An approved certification and a voucher or remittance sharing a reference for AHU-18 would establish the financial link. A commissioning record identifying AHU-18 would answer the separate completion question. [Recipient records](recipient-checks.md) · [DHS certification, pp. 2, 7 and 9](https://www.pa.gov/content/dam/copapwp-pagov/en/dhs/documents/rural-health/rhtp-funding/rapid-response-stabilization/rapid-response-stabilization-program-payment-certification.pdf)
- **Pitt dental training, specialized-services body rows 38 and 214.** The September 23 issue of $28,926 and the October 19 issue of $67,180 both predate the October 23 execution of dental agreement 4100102733. The agreement permits an earlier performance period, sets an initial ceiling of $9,428,042.01 and calls for approved quarterly reimbursement. Pitt publicly reported $9,428,042 in funding on November 9. That wording leaves the date and amount of a cash receipt unresolved. Pitt also had a separate evaluation agreement. A dated sponsored-project receipt identifying the dental grant could establish the primary endpoint, while a coded state voucher could resolve an individual issue. Pitt separately reported that Bradford and Titusville opened in July and had served 1,147 patients combined by November 9. [Pitt announcement](https://www.upb.pitt.edu/posts/news/94-million-grant-fund-regional-training-centers) · [Dental agreement, pp. 2–4](https://contracts.patreasury.gov/Admin/Upload/910844_4100102733%20OPD%20GRANT.pdf#page=2) · [Treasury execution record](https://www.patreasury.gov/OpenBookPA/e-library/Home/ContractView?id=910844) · [Evaluation agreement](https://www.patreasury.gov/OpenBookPA/e-library/Home/ContractView?id=898151)
- **Cranberry Township Comprehensive Treatment Center, body row 439.** PennWATCH shows an October 26 issue of $185,166 to Center for Behavioral Health-PA, LLC. The July van and security obligations PA58 and PA59 total exactly $185,166 ($137,615 and $47,551), each with zero reported disbursed through July 31. The DHS register lists $415,232 for this provider's project. Another provider in Duncansville has a registered award of exactly $185,166. The Cranberry award history and October voucher lines would show which components the issue covered. [July workbook, Use of Funds rows 61–62](https://kffhealthnews.org/wp-content/uploads/sites/8/2026/11/PA.xlsx) · [DHS entries, source rows 54 and 58](../frame/projects.csv)

## Verification and reuse

The native MATLAB run imported 16 tables with 824 rows, including 179 register entries totaling $120,106,760.67. The analyst reproduced 107 July obligation lines linked to 82 register entries, the $389,678.09 reported for program administration, 136 explicit disbursement zeros, and 131 blank administrative-cost cells imported as NaN. The reviewed ledger is a subsequent standalone CSV. Its SHA-256 is `ecf24fbe65190c73affcaeb96d659289dcad8a7a7abb7572ab15468e800ae3ce`. The supplied PA.xlsx matches the archived workbook byte for byte (SHA-256 `2e10e15bdf5bc831668ef48039352b76783cfd6b5535e8e3ff672e2f8f7c9b89`). [Annual return](../reports/README.md) · [Native import guide](../README.md)

To use the ledger with the verified extract, place the review CSV in `data/pa-rht/issuer` inside the extracted package. MATLAB can read the decision and evidence fields alongside the original 16 tables. Explicit string import preserves source identifiers and blank allocations.

```matlab
file = fullfile(pwd, 'data', 'pa-rht', 'issuer', 'pennwatch-payment-review.csv');
opts = detectImportOptions(file, 'TextType', 'string');
opts = setvartype(opts, opts.VariableNames, 'string');
review = readtable(file, opts);
assert(height(review) == 46 && numel(unique(review.pennwatch_row_id)) == 46);
```

Run `python3 data/pa-rht/issuer/check_review.py` from the updated repository to reproduce the source-row, candidate and amount checks. Those checks establish agreement with the frozen inputs. The ledger records the local analyst's documentary decisions. Independent scientific adjudication and the subsequent evidence cutoffs remain open. [Validation script](check_review.py) · [Draft records requests](payment-record-requests.md)
