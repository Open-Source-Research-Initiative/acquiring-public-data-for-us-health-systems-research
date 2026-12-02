# Which PennWATCH payee rows can be observed for the RHT appropriation?

On December 2, 2026 the public FY 2026–27 appropriation report returned one Department of Human Services, federal-fund row for Rural Health Transformation, displaying **$25,250,185**. Selecting Payee Details from that row returned HTTP 500. A separate expenditure-subcategory route returned two working payee tables for the same agency and fund source. We retained every Rural Health Transformation row in those two tables. [Appropriation report](https://pennwatch.pa.gov/Spending/PaymentAgencyAppropriation) · [Expenditure-subcategory report](https://pennwatch.pa.gov/Spending/ExpenditureSubCategory) · [Source receipts and validation hashes](pennwatch-category-source.json)

| Public expenditure subcategory | Rows with named appropriation | Sum of displayed payment amounts |
| --- | ---: | ---: |
| Federal Payments - Institution Higher Ed-Non-State | 44 | $25,154,080 |
| Other Specialized Services | 2 | $96,106 |
| Combined | 46 | $25,250,186 |

Both detail reports carry the display caption **Fiscal Year to Date Through Nov 2026**. The 46 RHT lines span September 23 to October 30, with 44 distinct payee display names. The selected categories were identified in earlier development work and are not an enumeration of all possible expenditure categories. The detail sum is $1 above the independently displayed appropriation aggregate. Both sources display whole dollars. Their numerical agreement at that precision does not establish identical record membership or a rounding rule. This file establishes which payees and dates the selected public views display. Neither table supplies a project, invoice or warrant identifier. Other issuer/exploration files may contain the same issue, particularly the development cases.

**Source identifiers.** Each row in [the two-category CSV](pennwatch-category-payees.csv) identifies a retained payee-detail HTML file and a 1-based body-row ordinal (with the header excluded). These fields locate a row only within its source edition. Keep the published spelling and appropriation year. The report selection uses the payment fiscal year. The source date is a Treasury payment date. The CSV records dollars at displayed precision. [PennWATCH definitions](https://pennwatch.pa.gov/FAQ)

**Reproduction.** Open Expenditure SubCategory, select payment fiscal year 2026–27, run Search, expand the Federal entry for a specified category, then the Human Services payee breakdown. The public PayeeDetails handler uses session state from the preceding category selection. The receipt records all four HTTP steps, the selected category and byte digest. A refresh can show a later vintage. When the archived inputs are available, run the following from this directory. The parser requires both original digests and exact column headings, checks the category and federal source, and retains the rows whose appropriation equals Rural Health Transformation.

```sh
python3 pennwatch-category.py /path/to/sources/issuer /path/to/pennwatch-category-payees.csv
```
