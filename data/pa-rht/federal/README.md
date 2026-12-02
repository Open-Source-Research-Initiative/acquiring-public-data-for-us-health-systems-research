# Pennsylvania’s federal Rural Health Transformation award

The December 2, 2026 USAspending award-profile export provides three financial records with different meanings. All refer to Pennsylvania’s federal prime award RHTCMS332052, Assistance Listing 93.798. The first-tier reports identify organizations and agreements for follow-up. A public state or authorized-intermediary payment for the named work still requires a project-specific financial record. [Federal award](https://www.usaspending.gov/award/ASST_NON_RHTCMS332052_075/) · [USAspending source definitions](https://www.usaspending.gov/data/about-the-data-download.pdf) · [Provenance, checksums and exact API requests](source.json)

| Table | Unit and observed coverage | Interpretation |
| --- | --- | --- |
| [First-tier subawards](subawards.csv) | 28 reported subawards, each with a distinct SAM report ID. The records include legal payee name, UEI, agreement number where published, reported scope, action date and last modification. | The $51,425,350 sum is the listed subaward amount on this edition. The same prime can also fund actions outside this subaward table. The federal reporting cutoff, exemptions and category affect which agreements appear. No project payment date or remittance appears here. |
| [Federal actions](federal_actions.csv) | Five prime award actions from December 29, 2025 through November 6, 2026. Two nonfinancial actions have an explicit zero. | Sum signed obligation changes to recover $384,024,545.99 in federal obligations through those actions. The repeated overall-award outlay on the original transaction rows has been omitted to prevent counting it five times. |
| [Federal account funding](federal_accounts.csv) | Two reported File C account/award-period records. FY2026P03 lists an obligation of $193,294,053.98 and an empty outlay field. FY2026P12 lists a fiscal-year-to-period-end gross outlay of $58,555.69 and an empty obligation field. | Period 12 ended September 30, 2026. Preserve the empty fields as unknown on this record. A month without an award row supplies no value. The outlay is cumulative within its federal fiscal year and describes the prime federal award. |

Identifiers and raw date labels are text. Keep leading zeroes in modification numbers. Monetary fields ending in `_cents` preserve reported amounts as signed integer cents where known. `source_row` is the CSV record ordinal with the header as record 1. A quoted value can contain a newline, so use a CSV reader to resolve this locator. Only the reported public fields needed for project tracing were retained. Source field names and mappings are specified in [extract.py](extract.py).

**Agreement identity in a known development case.** Federal subaward source row 11 gives Indiana University of Pennsylvania’s agreement number 4100102730 and $30,239,199. The filed state agreement uses the same number, sets a maximum of $30,239,198.33 and requires requests for reimbursement. The common number links the federal filing to a specific authorization despite the 67-cent amount difference. Neither record documents a paid reimbursement. [Executed Pennsylvania agreement, pp. 2–4](https://contracts.patreasury.gov/Admin/Upload/910837_4100102730%20OPD%20GRANT.pdf#page=2)

## Reproduce or refresh

The [source receipt](source.json) identifies the generated ZIP URL, its SHA-256 digest, and the member/table hashes. To recover a later edition, use **Download** on the [award profile](https://www.usaspending.gov/award/ASST_NON_RHTCMS332052_075/) or send the recorded JSON to USAspending’s assistance download endpoint. Poll its returned status URL until finished and save its file URL. The ZIP includes Treasury’s dictionary. Run the following from this directory for the original edition. Use a separate output folder and omit the vintage flag for a later edition.

```sh
python3 extract.py --verify-vintage /path/to/assistance-export.zip /path/to/output
```

The [separate count endpoint](https://api.usaspending.gov/api/v2/awards/count/subaward/354136773/) returned 28. The award funding API independently returned two records, no next page, with matching reporting period, obligations, outlays and null amounts. The frozen data do not assign any Pennsylvania issuer or intermediary payment to a listed project.
