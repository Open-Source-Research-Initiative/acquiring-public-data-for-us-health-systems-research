"""Validate the December 2 PennWATCH review against the frozen public tables."""
import csv
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent
SOURCE_FIELDS = {
    "issued_on": "payment_date", "displayed_payment_usd": "displayed_amount_usd",
    "payee_as_displayed": "payee", "appropriation": "appropriation",
    "appropriation_year": "appropriation_year", "expenditure_subcategory": "category",
    "report_fiscal_year": "report_fiscal_year", "fund_source": "fund_source",
}


def read_csv(relative):
    with (DATA / relative).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, description):
    if not condition:
        raise ValueError(description)


def unique_index(rows, field):
    result = {row[field]: row for row in rows}
    require("" not in result and len(result) == len(rows), f"Missing or repeated {field}")
    return result


def main():
    reviews = unique_index(read_csv("issuer/pennwatch-payment-review.csv"), "pennwatch_row_id")
    source_rows = read_csv("issuer/pennwatch-category-payees.csv")
    projects = unique_index(read_csv("frame/projects.csv"), "record_key")
    annual = unique_index(read_csv("reports/use_of_funds.csv"), "obligation_id")
    original = defaultdict(list)
    for candidate in read_csv("issuer/payee-candidates.csv"):
        original[candidate["payee_row_id"]].append(candidate)

    obligations = defaultdict(list)
    for link in read_csv("frame/annual-report-crosswalk.csv"):
        key = link["register_record_key"]
        if key:
            obligation = annual[link["workbook_obligation_id"]]
            require(obligation["workbook_row"] == link["report_row"]
                    and obligation["obligation_cents"] == link["report_obligation_usd_cents"],
                    f"July crosswalk disagrees with the return for {obligation['obligation_id']}")
            obligations[key].append(obligation)

    require(len(reviews) == len(source_rows) == 46, "Expected 46 payee source and review rows")
    order = sorted(int(row["review_order"]) for row in reviews.values())
    require(order == list(range(1, 47)), "Review order must enumerate the 46 source rows")
    seen = set()
    gaps = []
    supplemental_rows = supplemental_edges = original_edges = 0
    distinct_projects = set()
    for source in source_rows:
        locator = f"{source['source_id']}#row-{source['source_row']}"
        require(locator not in seen and locator in reviews, f"Duplicated or unreviewed source row {locator}")
        seen.add(locator)
        row = reviews[locator]
        queue = original[locator]
        require(bool(queue), f"Missing original candidate queue for {locator}")
        for field, source_field in SOURCE_FIELDS.items():
            require(row[field] == source[source_field], f"{locator} differs from PennWATCH on {field}")

        old = row["original_candidate_keys"].split(" | ") if row["original_candidate_keys"] else []
        new = row["supplemental_candidate_keys"].split(" | ") if row["supplemental_candidate_keys"] else []
        require(set(old) == {x["register_record_key"] for x in queue if x["register_record_key"]},
                f"{locator} differs from its original name candidates")
        keys = old + new
        require(bool(keys) and len(keys) == len(set(keys)) and set(keys) <= projects.keys(),
                f"{locator} has missing, invalid or duplicated project candidates")
        descriptions, citations, sums = [], [], []
        for key in keys:
            project = projects[key]
            descriptions.append(f"{key} (DHS row {project['source_row']}): {project['work_label']} "
                                f"[{project['amount_as_published']}]")
            entries = obligations[key]
            if entries:
                details = [f"{e['obligation_id']} (row {e['workbook_row']}; {e['obligation_cents']} cents)"
                           for e in entries]
                citations.append(f"{key}: " + ", ".join(details))
                sums.append(f"{key}: " + str(sum(int(e["obligation_cents"]) for e in entries)))

        issued_cents = 100 * int(source["displayed_amount_usd"])
        gap = min(abs(int(projects[key]["listed_amount_usd_cents"]) - issued_cents) for key in keys)
        expected = {
            "source_file": source["source_id"], "source_html_body_row": source["source_row"],
            "payee_name": queue[0]["payee_name"], "original_name_match": queue[0]["candidate_status"],
            "source_amount_precision": "whole dollars", "july_report_cutoff": "2026-07-31",
            "candidate_work_and_award": " | ".join(descriptions),
            "july_obligations_with_workbook_rows_and_cents": " | ".join(citations),
            "july_candidate_obligation_sum_cents": " | ".join(sums),
            "nearest_single_register_award_gap_cents": str(gap),
            "row_disposition": "Unresolved project allocation", "verified_allocated_usd_cents": "",
        }
        for field, value in expected.items():
            require(row[field] == value, f"{locator} differs on {field}")
        require(row["strongest_evidence_and_gap"].strip() and row["decisive_record_to_seek"].strip(),
                f"{locator} lacks a finding or a record to seek")
        require(not (old and new), f"{locator} supplements a row already matched by name in this edition")
        supplemental_rows += bool(new)
        supplemental_edges += len(new)
        original_edges += len(old)
        distinct_projects.update(keys)
        gaps.append(gap)

    require(seen == reviews.keys() == original.keys(), "Source, review and original queue coverage differ")
    require((original_edges, supplemental_rows, supplemental_edges, len(distinct_projects)) == (47, 13, 15, 57),
            "Candidate coverage differs from the reviewed edition")
    require(gaps.count(0) == 38 and sum(gap <= 100 for gap in gaps) == 42,
            "Exact or inclusive one-dollar candidate match count differs")
    require(sum(int(s["displayed_amount_usd"]) for s in source_rows) == 25250186
            and len({s["payee"] for s in source_rows}) == 44, "PennWATCH display controls differ")
    require(len(projects) == 179 and sum(int(p["listed_amount_usd_cents"]) for p in projects.values()) == 12010676067,
            "DHS register controls differ")
    require(len(annual) == 137 and sum(r["disbursed_cents"] == "0" for r in annual.values()) == 136
            and sum(r["administrative_costs_cents"] == "" for r in annual.values()) == 131
            and sum(int(r["disbursed_cents"]) for r in annual.values()) == 38967809,
            "July return controls differ")
    print("Verified 46 reviewed payee rows, 47 original and 15 supplemental candidate links to 57 projects.")
    print("38 rows have an exact candidate award amount; 42 have one within $1 inclusive.")
    print("The review records 46 unresolved allocations. These checks validate transcription and arithmetic.")


if __name__ == "__main__":
    main()
