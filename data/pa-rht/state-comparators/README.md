# Four-state public comparator data

These tables support exploratory payment coverage checks for Delaware, Oklahoma, South Dakota and Connecticut. Results describe the published extracts inspected on December 3, 2026. [Audit and findings](../../../research/pa-rht/four-state-payment-audit-2026-12-03.md)

| File | Grain |
| --- | --- |
| `payment-source-lines.csv` | 414 financial source lines. The classification identifies the operation disclosed for the line or the remaining evidentiary gap. Include `state` when comparing identifiers. `event_type` preserves the source-specific convention. |
| `line-classification-summary.csv` | One row per state and line classification. The displayed payment reference count can include an aggregate marker such as `PAYROLL`. It describes the display grain. |
| `delaware-check-mixes.csv` | All appropriations on the 30 reviewed non-overhead checks. Amounts list the RHTP share and the share for other appropriations. |
| `delaware-connecticut-programs.csv` | 15 Delaware initiative budget lines and 30 published Connecticut project summary titles, with original source locators. |
| `delaware-connecticut-subaward-actions.csv` | 58 first-tier federal subaward action rows from the two state award downloads. Signed amounts are award actions. A subaward may appear in several actions. |
| `oklahoma-ledger-fields.csv` | 42 lines from the broader candidate search, including false-positive code hits, zero entries and the original cancellation representation. Join to the Oklahoma slice of the financial lines with `source_row_id`. |
| `oklahoma-program-index.csv` and `oklahoma-award-mentions.csv` | The 31 published dropdown items and 164 paragraphs containing a money or interagency mention. Per-recipient awards, interagency arrangements and illustrative limits have different meanings. Inspect the named source paragraph before promoting a record to an award. |
| `south-dakota-map.csv` | 305 public map features. The financial label identifies 276 PACT provider amounts without individual transfer dates and 29 award features with a contract ID. Use the OpenSD agreement and state vendor ledger for dated payment joins. |
| `source-manifest.csv` | Source URLs, response or capture date as available, last-modified metadata where provided, and SHA-256 for each inspected file used to build the extracts. Generated federal download links may expire. The stable award record is in the subaward table. |

Money fields ending in `_cents` or `_usd_cents` use signed USD cents. An empty budget or payment-date field is unknown in that record. Separate financial stages can refer to the same federal dollars. Preserve source identifiers as text in MATLAB to retain leading zeros. For example, in the directory holding this README:

```matlab
opts = detectImportOptions("payment-source-lines.csv", TextType="string");
opts = setvartype(opts, ["source_row_id", "payment_reference", "scope_reference"], "string");
payments = readtable("payment-source-lines.csv", opts);
```
