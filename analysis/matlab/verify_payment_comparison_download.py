"""Verify the archive tested in MATLAB and independently recompute its fixed results."""

import argparse
import csv
import hashlib
import io
import json
import posixpath
import re
from collections import Counter
from datetime import date
from pathlib import Path
from zipfile import ZipFile

REPO = Path(__file__).resolve().parents[2]
ARCHIVE = REPO / "downloads" / "pa-rht-payment-comparison-matlab.zip"
NATIVE_TESTED_SHA256 = "8e1df147b8bd031b0b41c28a111a3c2479323e167a052921dd23df8ec076ddfb"
TOP = "pa-rht-payment-comparison-2026-12-03/"
DATA = "data/pa-rht/"
SNAPSHOTS = DATA + "snapshots/"
CASES = DATA + "payment-comparison/four-state-rule-controls.csv"


def archive_reader(archive, path):
    return csv.DictReader(io.StringIO(archive.read(TOP + path).decode("utf-8"), newline=""))


def verify_manifest(archive, match_checkout):
    assert archive.testzip() is None, "Archive integrity"
    manifest = json.loads(archive.read(TOP + "MANIFEST.json"))["sha256"]
    expected_members = {TOP + f for f in manifest} | {TOP + "MANIFEST.json"}
    assert len(archive.namelist()) == len(expected_members) and set(archive.namelist()) == expected_members
    for path, digest in manifest.items():
        data = archive.read(TOP + path)
        assert hashlib.sha256(data).hexdigest() == digest, path
        if match_checkout and (path.endswith(".m") or (path.startswith(DATA) and path.endswith(".csv"))):
            assert data == (REPO / path).read_bytes(), f"Archive and checkout differ for {path}"
        if path.endswith(".md"):
            for link in re.findall(r"\]\(([^()\s]+)\)", data.decode("utf-8")):
                if ":" in link or link.startswith(("#", "/")):
                    continue
                local = posixpath.normpath(posixpath.join(posixpath.dirname(path), link.split("#", 1)[0]))
                assert (
                    local == "MANIFEST.json" or local in manifest
                    or any(member.startswith(local + "/") for member in manifest)
                ), (path, link)


def verify_december(archive):
    scores = list(archive_reader(archive, SNAPSHOTS + "december-2026-scores.csv"))
    frame = {row["project_id"] for row in scores}
    assert len(scores) == len(frame) == 197
    matched = [row for row in scores if row["matched_period_status"] == "linked_july_scope"]
    dates = {(row["matched_period_start_date"], row["matched_period_end_date"]) for row in matched}
    assert dates == {("2025-12-29", "2026-07-31")}
    assert Counter(
        (row["matched_report_only_decision"], row["matched_expanded_public_decision"]) for row in matched
    ) == {("unresolved", "unresolved"): 100}
    assert sum(row["matched_period_status"] == "no_linked_july_scope" for row in scores) == 97
    ids = {key for row in matched for key in row["july_obligation_ids"].split("|")}
    reports = list(archive_reader(archive, DATA + "reports/use_of_funds.csv"))
    scoped_lines = [row for row in reports if row["obligation_id"] in ids]
    assert len(scoped_lines) == len(ids) == 127 and all(row["disbursed_cents"] == "0" for row in scoped_lines)
    assert sum(int(row["disbursed_cents"] or 0) for row in reports) == 38967809
    payments = list(archive_reader(archive, DATA + "issuer/pennwatch-category-payees.csv"))
    assert len(payments) == 46 and all(row["payment_date"] > "2026-07-31" for row in payments)
    assert sum(int(row["displayed_amount_usd"]) for row in payments) == 25250186
    print("December totals verified for the same 100 projects and the 97 outside scope.")
    return frame


def period_relation(row):
    earliest = row["event_earliest_date"]
    latest = row["event_latest_date"]
    start, end = row["period_start"], row["period_end"]
    for value in (earliest, latest, start, end):
        if value:
            assert date.fromisoformat(value).isoformat() == value
    assert start <= end and (not earliest or not latest or earliest <= latest)
    if (latest and latest < start) or (earliest and earliest > end):
        return "outside"
    if start <= earliest and latest and latest <= end:
        return "within"
    return "indeterminate"


def verify_controls(archive):
    candidates = list(archive_reader(archive, DATA + "state-comparators/payment-source-lines.csv"))
    assert len(candidates) == len({(row["state"], row["source_row_id"]) for row in candidates}) == 414
    outcomes = Counter()
    for row in archive_reader(archive, CASES):
        relation = period_relation(row)
        qualifies = (
            relation == "within" and row["access_status"] == "public"
            and all(row[key] == "1" for key in (
                "actual_positive_payment", "rht_payer_route", "documented_project_link"
            ))
        )
        decision = "verified_positive" if qualifies else "unresolved"
        assert (relation, decision) == (row["expected_period_relation"], row["expected_decision"]), row["case_id"]
        outcomes[decision] += 1
        if row["source_payment_reference"]:
            assert any(
                r["state"] == row["state"] and r["payment_reference"] == row["source_payment_reference"]
                and r["event_date"] == row["event_latest_date"] and (
                    not qualifies or r["signed_usd_cents"] == row["documented_project_share_usd_cents"]
                ) for r in candidates
            ), row["case_id"]
    assert outcomes == {"verified_positive": 8, "unresolved": 7}
    splits = archive_reader(archive, DATA + "state-comparators/delaware-check-mixes.csv")
    la_red = next(row for row in splits if row["check_number"] == "0000802130")
    assert (la_red["rht_cents"], la_red["other_cents"]) == ("15857387", "893500")
    print("All 15 four-state controls verified against the captured inputs.")


def verify_review_copies(archive, frame):
    schedule = {
        "january": ("2027-01-24", "2027-01-29T17:00:00-05:00"),
        "january-reassessed-in-april": ("2027-01-24", "2027-04-16T17:00:00-04:00"),
        "april": ("2027-04-11", "2027-04-16T17:00:00-04:00"),
    }
    for name, (financial, evidence) in schedule.items():
        copies = f"review-copies/{name}/"
        decisions = list(archive_reader(archive, copies + "decisions.csv"))
        assert len(decisions) == len(frame) and {row["project_id"] for row in decisions} == frame
        for row in decisions:
            assert (row["financial_cutoff_date"], row["evidence_cutoff_at"]) == (financial, evidence)
            assert row["review_status"] == "not_started"
            assert not any(
                row[field] for field in ("matched_scope_id", "matched_report_edition",
                                        "matched_report_only_decision", "matched_expanded_public_decision",
                                        "full_period_primary_decision")
            )
        evidence_rows = archive_reader(archive, copies + "evidence.csv")
        assert "payment_support" in evidence_rows.fieldnames and not list(evidence_rows)
    print("All three follow-up copies preserve the frame, correct cutoffs, and unscored decisions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--match-checkout", action="store_true",
                        help="Also verify current MATLAB code and study CSVs match the archive.")
    args = parser.parse_args()
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == NATIVE_TESTED_SHA256
    with ZipFile(ARCHIVE) as archive:
        verify_manifest(archive, args.match_checkout)
        frame = verify_december(archive)
        verify_controls(archive)
        verify_review_copies(archive, frame)


if __name__ == "__main__":
    main()
