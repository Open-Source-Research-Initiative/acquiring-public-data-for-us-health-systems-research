"""Reproduce the exploratory score for the frozen December evidence corpus."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
FROZEN_COMMIT = "819e03c1e525162871e47d3ab056a1dfe769f291"
EVIDENCE_FROZEN_AT = "2026-12-03T16:24:12+00:00"
UNRESOLVED = "unresolved"
CONTEXT = "december-2026-project-context.csv"
SEARCH = "december-2026-case-search.csv"
ISSUER = "../issuer/public-issuer-search-2026-12-03.csv"
REVIEWED_CANDIDATES = {
    "PA:2a0e4442b5d85c123b13": "december-payment-triage-2026-12-03.md#truenorth-technology-in-fulton-county",
    "PA:d72157fe371eed8638a1": "december-payment-triage-2026-12-03.md#pitt-dental-training-centers",
}
SEARCH_REASONS = {
    "lead_only": "lead_without_qualified_project_cash",
    "no_qualifying_record_located": "no_qualifying_record_in_searched_sources",
}
SCORE_FIELDS = (
    "project_id", "frozen_register_keys", "recipient_label", "work_label", "funding_route",
    "evidence_frozen_at", "case_captured_utc", "review_batch", "receipt_evidence_status",
    "full_period_primary_decision", "full_period_reason", "pa_state_issue_decision",
    "qualified_project_payment_usd_cents", "pennwatch_candidate_row_ids",
    "matched_period_start_date", "matched_period_end_date", "matched_period_status",
    "matched_report_only_decision", "matched_expanded_public_decision",
    "july_obligation_ids", "july_workbook_rows", "july_reported_disbursed_usd_cents",
    "candidate_review_locator", "missing_record",
)


def read_rows(filename, digest):
    raw = (HERE / filename).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"{filename} differs from the scored December edition.")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")))


def scores_for(context, searches):
    project_ids = [row["project_id"] for row in context]
    if len(project_ids) != 197 or len(set(project_ids)) != len(project_ids):
        raise ValueError("The context table must contain 197 unique project IDs.")
    if project_ids != [row["project_id"] for row in searches]:
        raise ValueError("The source and case tables must match by project ID and order.")
    candidates = {row["project_id"] for row in searches
                  if row["receipt_evidence_status"] == "documentary_candidate"}
    if candidates != REVIEWED_CANDIDATES.keys():
        raise ValueError("Each documentary candidate must have an independent review disposition.")

    for project, search in zip(context, searches, strict=True):
        key = project["project_id"]
        status = search["receipt_evidence_status"]
        review = REVIEWED_CANDIDATES.get(key, "")
        if review:
            reason = "candidate_cash_unresolved_after_independent_review"
        elif project["pennwatch_candidate_row_ids"]:
            reason = "payee_issue_with_project_allocation_unresolved"
        else:
            reason = SEARCH_REASONS[status]

        paired = project["july_scope_link_status"] == "matched_july_obligation_lines"
        if paired and (project["july_return_start"], project["july_return_end"],
                       project["july_matched_reported_disbursed_cents"],
                       project["july_disbursed_cell_status"]) != (
                           "2025-12-29", "2026-07-31", "0", "all_matched_lines_report_numeric"):
            raise ValueError(f"Unexpected financial period or use-of-funds values for {key}.")
        yield {
            **{field: project[field] for field in SCORE_FIELDS[:5]},
            "evidence_frozen_at": EVIDENCE_FROZEN_AT,
            "case_captured_utc": search["captured_utc"],
            "review_batch": search["review_batch"],
            "receipt_evidence_status": status,
            "full_period_primary_decision": UNRESOLVED,
            "full_period_reason": reason,
            "pa_state_issue_decision": UNRESOLVED,
            "qualified_project_payment_usd_cents": "",
            "pennwatch_candidate_row_ids": project["pennwatch_candidate_row_ids"],
            "matched_period_start_date": project["july_return_start"],
            "matched_period_end_date": project["july_return_end"],
            "matched_period_status": "linked_july_scope" if paired else "no_linked_july_scope",
            "matched_report_only_decision": UNRESOLVED if paired else "",
            "matched_expanded_public_decision": UNRESOLVED if paired else "",
            "july_obligation_ids": project["july_obligation_ids"],
            "july_workbook_rows": project["july_workbook_rows"],
            "july_reported_disbursed_usd_cents": project["july_matched_reported_disbursed_cents"],
            "candidate_review_locator": review,
            "missing_record": search["missing_record"],
        }


def disposition_counts(values):
    counts = Counter(values)
    return {label: counts[label] for label in ("verified_positive", "affirmatively_absent", UNRESOLVED)}


def summarize(scores, issues):
    if len(issues) != 46 or {r["project_allocation"] for r in issues} != {UNRESOLVED}:
        raise ValueError("The issuer view differs from the 46 reviewed, unallocated rows.")
    if any(r["payment_date"] <= "2026-07-31" for r in issues):
        raise ValueError("A reviewed issuer row falls within the matched report window.")
    paired = [row for row in scores if row["matched_period_status"] == "linked_july_scope"]
    original = {
        frozen_key: row
        for row in scores
        if row["frozen_register_keys"]
        for frozen_key in row["frozen_register_keys"].split("|")
    }
    original_key_count = sum(
        len(row["frozen_register_keys"].split("|")) for row in scores if row["frozen_register_keys"]
    )
    if len(original) != original_key_count or original_key_count != 179:
        raise ValueError("The scores must represent each of the 179 frozen selections exactly once.")
    routes = defaultdict(list)
    for row in scores:
        routes[row["funding_route"]].append(row)
    return {
        "scored_source_commit": FROZEN_COMMIT,
        "scored_evidence_frozen_at": EVIDENCE_FROZEN_AT,
        "full_frame": {
            "project_count": len(scores),
            "decisions": disposition_counts(r["full_period_primary_decision"] for r in scores),
            "identifiable_state_issue_positive_count": sum(r["pa_state_issue_decision"] == "verified_positive" for r in scores),
            "unresolved_reasons": Counter(r["full_period_reason"] for r in scores),
            "search_status_counts": Counter(r["receipt_evidence_status"] for r in scores),
            "by_funding_route": {
                route: {
                    "projects": len(rows),
                    "linked_july_scope": sum(r["matched_period_status"] == "linked_july_scope" for r in rows),
                    "pennwatch_candidate_projects": sum(bool(r["pennwatch_candidate_row_ids"]) for r in rows),
                }
                for route, rows in sorted(routes.items())
            },
        },
        "frozen_dhs_selection_comparison": {
            "selection_count": len(original),
            "decisions": disposition_counts(r["full_period_primary_decision"] for r in original.values()),
        },
        "matched_comparison": {
            "financial_start": "2025-12-29",
            "financial_end": "2026-07-31",
            "linked_project_count": len(paired),
            "outside_linked_scope_count": len(scores) - len(paired),
            "linked_workbook_rows": sum(len(r["july_workbook_rows"].split("|")) for r in paired),
            "report_only": disposition_counts(r["matched_report_only_decision"] for r in paired),
            "expanded_public": disposition_counts(r["matched_expanded_public_decision"] for r in paired),
        },
        "issuer_view": {
            "payment_row_count": len(issues),
            "first_payment_date": min(r["payment_date"] for r in issues),
            "last_payment_date": max(r["payment_date"] for r in issues),
            "distinct_payee_display_names": len({r["payee_name_as_displayed"] for r in issues}),
            "display_total_whole_usd": sum(int(r["payment_display_dollars"]) for r in issues),
            "candidate_project_count": sum(bool(r["pennwatch_candidate_row_ids"]) for r in scores),
        },
        "dollar_findings": {
            "verified_quantified_project_payments": 0,
            "admissible_complete_statewide_cash_control": False,
            "statewide_cash_without_quantified_project_allocation_usd_cents": None,
        },
    }


def build():
    context = read_rows(CONTEXT, "a52d627b4a3859a3cc907bbf6a73ce3c93f9e03906263176b1a9ff7e60fdb992")
    searches = read_rows(SEARCH, "dec5a30d49b6a0ed9f2e9bf3609b444f0916612047e8669c02bf01ae3bed97b6")
    issues = read_rows(ISSUER, "b38976b5d7940d3316592257f855b8ac2c49b834bfa215b7f91a0ffcfbe89edd")
    scores = list(scores_for(context, searches))
    with io.StringIO(newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=SCORE_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(scores)
        table = stream.getvalue().encode("utf-8")
    summary = (json.dumps(summarize(scores, issues), indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return {"december-2026-scores.csv": table, "december-2026-score-summary.json": summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    outputs = build()
    if not args.check:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for name in outputs:
            if (args.output_dir / name).exists():
                parser.error(f"Output already exists: {args.output_dir / name}")
    for name, expected in outputs.items():
        if args.check:
            if (HERE / name).read_bytes() != expected:
                raise ValueError(f"{name} differs from the frozen December score.")
        else:
            with (args.output_dir / name).open("xb") as output:
                output.write(expected)
    print("Verified scored project rows and summary for the frozen December corpus." if args.check
          else f"Wrote December scores and summary to {args.output_dir}.")


if __name__ == "__main__":
    main()
