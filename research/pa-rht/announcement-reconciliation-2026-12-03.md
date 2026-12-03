# Pennsylvania announcement reconciliation

The December 3 reconciliation covers publicly announced authorizations for Pennsylvania Rural Health Transformation Program work through December 2, 2026, Eastern time. Congress established this program in 2025, during the five-year study window. Earlier Pennsylvania Rural Health Model projects enter only when a separate authorization under the current program identifies the work. The denominator measures identified work rather than the number of financial reporting lines.

| Frame or comparison | Unit and amount |
| --- | --- |
| Frozen DHS register | 179 selection rows and $120,106,760.67 in listed awards. The November 25, December 2 afternoon and December 3 morning captures had identical SHA-256 digests. |
| DHS entries counted as projects | 178 projects. Rows 164 and 166 identify the University of Pennsylvania and University of Pittsburgh Physicians as partners implementing one statewide bridge clinic. Both awards are retained under the same project ID, with $1,815,831.58 in listed authorizations. The eight separately awarded regional collaborative setups remain eight projects. |
| Additional documented projects | 19. The July state return and related public sources identify five distinct scopes, one separately commissioned evaluation and 13 separately authorized 988 operators. The July obligations recorded for these projects total $8,753,568.19. |
| Reconciled public frame | **197 distinct projects identified by the end of the window.** Retain separate totals for DHS award amounts and July obligations. |

[Reconciled project list](../../data/pa-rht/frame/reconciled-projects-2026-12-03.csv) · [Adjustments with source locators](../../data/pa-rht/frame/resolved-project-adjustments-2026-12-03.csv) · [Frozen DHS register](../../data/pa-rht/frame/projects.csv)

## Decisions that affect the denominator

- Five distinct scopes came from the July return, which we confirmed publicly available by December 1. They cover rural primary-care behavioral health integration, the Primary Care Medic infrastructure and curriculum, the For People technology audit, LIFE/PACE expansion with integrated behavioral health and the Department of Aging’s PA Link redesign. The June Aging directive identifies a single agency-led modernization. [Aging directive](https://www.pa.gov/content/dam/copapwp-pagov/en/aging/documents/aging-program-directives/program-area-21--aging-and-disability/26-21-01%20-%20transitional%20apd%20pa%20link.pdf#page=1) Combine the two LIFE obligations into one scope. The listed LIFE vehicle award covers different work. The October UPMC Collaborative Care Model agreement and the July Pitt Collaborative Care Model obligation describe related work with different legal parties and amounts. The linkage remains unresolved, so a second project is not counted on that evidence.
- Include Pitt’s separately commissioned RHTP evaluation. Its contract names an implementer and a defined evaluation service. The first renewal continues the same work. Preserve different versions and use the July reported obligation in this frame.
- Keep 13 individually authorized crisis center projects under the common 988 initiative. Link each center’s own grant and July obligation. The 13 grants list $1,881,017.16 in RHT-specific funding. Twelve match their July obligation and Holy Spirit differs. The corresponding 13 July obligations total $1,890,429.22. The frame uses the July amount for every addition and retains the signed amounts separately. The full contract ceilings include other funds. Philadelphia’s signed 988 grant shows $161,419.67 for RHT in Exhibit B within a $2,215,712.17 blended agreement. Treasury agreement 4100102774 identifies Holy Spirit Medical Center. Federal reporting uses Pennsylvania State University on that agreement, which supplies no separate operator project. The July Resources for Human Development line repeats the same statewide scope as the other 988 lines. Its $109,570.78 obligation identifies an operator, but we found no public authorization establishing its own project. Counting that line as one additional project would give 198. [Philadelphia grant, p. 11](https://contracts.patreasury.gov/Admin/Upload/911336_4100102765%20-%20Phila%20City%20Treasure%20Dept%20of%20BHAID%20OMHSAS%20GRANT.pdf#page=11) · [Holy Spirit agreement](https://contracts.patreasury.gov/View.aspx?ContractID=911353)
- Leave broad agency pools, unspecified administration and unresolved selections outside the declared frame. Preserve the source, amount type and the missing deciding record for each. The reconciliation distinguishes duplicates, component scopes, unresolved leads and programs for which only applications or budget information have appeared.

[July-to-register crosswalk](../../data/pa-rht/frame/annual-report-crosswalk.csv) · [July obligation review](announcement-obligations-2026-12-03.md) · [Line-by-line dispositions](../../data/pa-rht/frame/outside-register-2026-12-03.csv) · [July return](https://kffhealthnews.org/wp-content/uploads/sites/8/2026/11/PA.xlsx) · [Published DHS register](https://www.pa.gov/agencies/dhs/programs-services/healthcare/rural-health/rural-health-eligible-projects)

## Coverage and reuse

Use 197 as the denominator for the reconciled public frame and keep the 179 original selections as a named comparison. Where a payment qualifies for one funded component of the joint clinic, count the clinic once in the reconciled frame and report the verified component. Attribute any frozen-register comparison to the original selection whose work the payment covers. Project identity and payment adjudication use different evidence.

Both DHS register captures around the cutoff match. This establishes the registered cohort observed on either side of the cutoff. The separate authority, procurement and regional sweeps document the accessible sources and intervals. Statewide completeness remains unverified where publication paths, agency awards or regional archives have gaps. Restrict the headline to the identified projects.

Run the following from the repository root to regenerate the analysis frame. The generator keeps the base selections, applies accepted project adjustments and checks that the grouped bridge clinic accounts for both underlying award amounts.

```sh
python3 data/pa-rht/frame/build_reconciled_frame.py --output /path/to/reconciled-projects.csv
```

[State announcement sweep](../../data/pa-rht/frame/announcement-state-2026-12-03.csv) · [Regional announcement sweep](../../data/pa-rht/frame/announcement-regions-2026-12-03.csv) · [Snapshot procedure](snapshot-runbook.md)
