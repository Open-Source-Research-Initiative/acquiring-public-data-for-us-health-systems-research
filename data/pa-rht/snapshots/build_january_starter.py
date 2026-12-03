"""Build or verify the unscored January 2027 decision and evidence worksheets."""

import argparse
import csv
import hashlib
import io
from pathlib import Path


DIRECTORY = Path(__file__).resolve().parent
FRAME = DIRECTORY.parent / "frame" / "reconciled-projects-2026-12-03.csv"
FRAME_SHA256 = "019c902d7eeb74423b502e2f8b013ddcde31771bbf12c1374b9e94f57a3f0332"
PROJECT_FIELDS = ("project_id", "recipient_label", "work_label", "region", "funding_route", "public_by_date")
OBSERVATION = {
    "observation_id": "january_2027_as_observed",
    "financial_cutoff_date": "2027-01-24",
    "evidence_cutoff_at": "2027-01-29T17:00:00-05:00",
    "review_status": "not_started",
}
DECISION_FIELDS = (
    "program_report_coverage_status", "program_report_coverage_through_date",
    "matched_period_start_date", "matched_period_end_date", "matched_period_assessability",
    "matched_report_only_decision", "matched_report_only_evidence_ids", "matched_report_only_saved_at",
    "matched_expanded_public_decision", "matched_expanded_evidence_ids", "matched_expanded_saved_at",
    "full_period_primary_decision", "full_period_evidence_ids", "full_period_saved_at",
    "full_period_search_status", "pa_state_issue_identified", "qualifying_transfer_ids",
    "strongest_supported_fact", "missing_link_or_access_gap",
    "reviewer_id", "prior_exposure", "independent_review_reference",
)
EVIDENCE_FIELDS = (
    "evidence_id", "project_id", "source_set", "source_publisher",
    "public_url", "source_locator", "source_edition_or_hash", "origin_lineage_id",
    "access_status", "first_public_at_or_date", "first_captured_at",
    "coverage_start_date", "coverage_end_date", "accounting_basis",
    "payer", "payee", "transfer_stage", "transfer_status",
    "transfer_id", "related_transfer_id", "intermediary_authority_evidence_id",
    "event_earliest_date", "event_latest_date", "reported_amount_as_displayed",
    "reported_amount_precision", "documented_project_share_usd_cents",
    "named_work_link_or_gap",
)


def csv_bytes(fields, rows=()):
    with io.StringIO(newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return output.getvalue().encode("utf-8")


def starter_files():
    frame_bytes = FRAME.read_bytes()
    if hashlib.sha256(frame_bytes).hexdigest() != FRAME_SHA256:
        raise ValueError(f"The input differs from the December 3 reconciled frame: {FRAME}")

    projects = list(csv.DictReader(io.StringIO(frame_bytes.decode("utf-8"), newline="")))
    keys = {project["project_id"] for project in projects}
    if len(projects) != 197 or len(keys) != 197 or "" in keys:
        raise ValueError("Expected 197 distinct, nonblank project IDs in the reconciled frame.")

    rows = [{**OBSERVATION, **{key: project[key] for key in PROJECT_FIELDS}} for project in projects]
    fields = tuple(OBSERVATION) + PROJECT_FIELDS + DECISION_FIELDS
    return {
        "january-2027-decisions.csv": csv_bytes(fields, rows),
        "january-2027-evidence.csv": csv_bytes(EVIDENCE_FIELDS),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="Verify the checked-in unscored worksheets.")
    action.add_argument("--output-dir", type=Path, help="Write the starter to a new or empty directory.")
    args = parser.parse_args()
    try:
        files = starter_files()
        if args.check:
            for filename, expected in files.items():
                if (DIRECTORY / filename).read_bytes() != expected:
                    raise ValueError(f"{filename} differs from the unscored starter.")
            print("Verified 197 unscored January decision rows and an empty evidence register.")
        else:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            if any(args.output_dir.iterdir()):
                raise ValueError(f"Choose a new or empty output directory: {args.output_dir}")
            for filename, contents in files.items():
                with (args.output_dir / filename).open("xb") as output:
                    output.write(contents)
            print(f"Wrote unscored January worksheets to {args.output_dir}")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
