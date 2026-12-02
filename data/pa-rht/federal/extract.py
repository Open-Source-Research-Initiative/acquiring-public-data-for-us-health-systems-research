"""Rebuild selected federal-source fields for one USAspending award download."""
import argparse
import csv
import hashlib
import io
import json
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

FAIN = "RHTCMS332052"
LAYERS = {
    "subawards": (
        "Sub-Awards", "prime_award_fain",
        [
            "subaward_sam_report_id", "subaward_number", "subawardee_uei",
            "subawardee_name", "subawardee_dba_name", "subawardee_parent_uei",
            "subaward_action_date", "subaward_sam_report_year", "subaward_sam_report_month",
            "subaward_sam_report_last_modified_date", "subaward_description",
            "subaward_primary_place_of_performance_city_name",
            "subaward_primary_place_of_performance_state_code",
        ],
        {"subaward_amount": "subaward_amount_cents"},
    ),
    "federal_accounts": (
        "FederalAccountFunding", "award_id_fain",
        [
            "submission_period", "treasury_account_symbol", "federal_account_symbol",
            "program_activity_reporting_key", "program_activity_code", "object_class_code",
            "direct_or_reimbursable_funding_source", "disaster_emergency_fund_code",
        ],
        {"transaction_obligated_amount": "obligation_cents",
         "gross_outlay_amount_FYB_to_period_end": "gross_outlay_fyb_to_period_end_cents"},
    ),
    "federal_actions": (
        "TransactionHistory", "award_id_fain",
        [
            "assistance_transaction_unique_key", "modification_number", "action_date",
            "action_type_description", "recipient_uei", "recipient_name",
            "cfda_number", "period_of_performance_start_date",
            "period_of_performance_current_end_date",
        ],
        {"federal_action_obligation": "federal_action_obligation_cents"},
    ),
}


def amount_in_cents(value):
    if value == "":
        return ""
    cents = Decimal(value) * 100
    if not cents.is_finite() or cents != cents.to_integral_value():
        raise ValueError(f"Invalid cent precision in source cell {value!r}")
    return int(cents)


def extract(archive, output):
    output.mkdir(exist_ok=True, parents=True)
    with ZipFile(archive) as bundle:
        for stem, (suffix, fain_key, text_fields, money_fields) in LAYERS.items():
            member = f"Assistance_{FAIN}_{suffix}_1.csv"
            parts = [name for name in bundle.namelist()
                     if name.startswith(f"Assistance_{FAIN}_{suffix}_") and name.endswith(".csv")]
            if parts != [member]:
                raise ValueError(f"Unexpected partitioning in {suffix}: {parts}")
            with bundle.open(member) as raw, io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                expected = {fain_key, *text_fields, *money_fields}
                if not expected.issubset(reader.fieldnames or []):
                    raise ValueError(f"Changed fields in {suffix}")
                result = []
                for row_number, row in enumerate(reader, start=2):
                    if row[fain_key] != FAIN:
                        raise ValueError(f"Unexpected award on source row {row_number}")
                    record = {"source_row": row_number, "fain": row[fain_key]}
                    record.update({key: row[key] for key in text_fields})
                    record.update({name: amount_in_cents(row[key]) for key, name in money_fields.items()})
                    result.append(record)
            with (output / (stem + ".csv")).open("w", encoding="utf-8", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=["source_row", "fain", *text_fields, *money_fields.values()],
                                        lineterminator="\n")
                writer.writeheader()
                writer.writerows(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--verify-vintage", action="store_true",
                        help="Check the ZIP against this edition's source manifest before conversion.")
    args = parser.parse_args()
    if args.verify_vintage:
        manifest = json.loads(Path(__file__).with_name("source.json").read_text())
        if hashlib.sha256(args.archive.read_bytes()).hexdigest() != manifest["zip_sha256"]:
            parser.error("Source archive differs from the frozen edition.")
    extract(args.archive, args.output)
