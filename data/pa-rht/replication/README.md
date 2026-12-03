# Comparator inputs for MATLAB

These compact tables reproduce published results and selected public-record checks. The Pennsylvania project evidence and decisions are maintained in the study's separate snapshot tables. The input captures and extracts below are dated December 3, 2026.

| File | Rows | Source and transformation |
| --- | ---: | --- |
| `lindenfeld-appendix.csv` | 21 | Appendix Table 1, state and seven binary criteria. The two rows the appendix marks as having no local expenditures available are flagged separately. The file omits the local allocation column and the authors' narrative notes. [Publisher supplement](https://links.lww.com/JAM/A757) |
| `kavanaugh-table1.csv` | 13 | Table 1 in the user-supplied paper, PDF page 5. Dollar figures are the published state estimates at their reported precision. [Article record](https://doi.org/10.1016/j.drugpo.2026.105403) |
| `li-table2b-comparison.csv` | 6 | Published Table 2(b) totals and shares. The three `kff_` fields give the sum and count of categories from KFF's original *How Opioid Settlement Money Was Spent* chart (Flourish 19820722), and visible records in its item chart (20608183). The original KFF chart records and descriptions are available at the source. Credit to KFF Health News, the Johns Hopkins Bloomberg School of Public Health, and Shatterproof. [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12771406/#T2) · [Original KFF charts and methodology](https://kffhealthnews.org/public-health/opioid-settlement-funds-detailed-database-state-county-city-spending/) |
| `fox-fact-sheets.csv` | 45 | Authors' archive sheet `USAID Col. Fact Sheets 8.23`, rows 2–46, with project and eight disclosure fields. The CSV retains source literal codes, including qualified `Yes*` and `N/A`. |
| `fox-fy21-sectors.csv` | 952 | Authors' archive sheet `FY21 FA.gov 10.15.23`, columns AC and AY. One row per source record, with its original sector coding and signed nominal dollars represented in cents. |
| `fox-disbursements.csv` | 2,905 | Authors' archive sheet `USAID FA.gov 1.11.24`, columns AW, AX, and BA. One row per source record. The source's `ARC Streamlined Coding` is the objective. The MATLAB results include FY2012–22, following the published Table 2 columns. The CSV also retains FY2023 so the period decision is inspectable. |
| `fox-localization.csv` | 96 | Authors' archive sheet `USAID Localization & V-dem CCSI`, columns A–E. Pearson correlation uses complete pairs in each year. |
| `pa-pennwatch-amount-leads.csv` | 46 | Reduces the [December payment review](../issuer/pennwatch-payment-review.csv) to its source locator, displayed amount at whole-dollar precision, nearest award candidate gap and verified allocation flag. A blank gap is missing. |
| `rht-payment-examples.csv` | 12 | Six Delaware checkbook lines from five specified checks, including an unrelated line on the La Red check. Six positive payment lines selected by the Oklahoma health department's program codes in 11 monthly files. The four reviewed Delaware project titles and three Oklahoma titles are supported by item descriptions or project fields. See the [state comparison](../../../research/pa-rht/cross-state-payments-2026-12-03.md) for work descriptions, filters, and sources. |

The four Fox and Hallock extracts are adapted from their *Open Government and US Development Cooperation in Colombia* workbook under CC BY 4.0. `source_row` preserves the one-based worksheet row. [Archive record](https://doi.org/10.57912/25274497) · [Workbook download](https://ndownloader.figshare.com/files/47233855) · [License](https://creativecommons.org/licenses/by/4.0/)

The retrieved Fox and Hallock workbook had MD5 `1d66b20ef583399d3bbf160d9e1269d6`, as declared in the archive. The Lindenfeld supplement redirected to the publisher's DOCX and had SHA-256 `1984e57c68c79b58e6ec987da153a25a48efb412717f90e05025144ee136c938`. Source costs and amounts in these inputs are shown in `_cents` columns, including values converted from coarser published precision.

See the [replication notes](../../../research/pa-rht/replication-methods-2026-12-03.md) for reported results, source-access limits, and instructions.
