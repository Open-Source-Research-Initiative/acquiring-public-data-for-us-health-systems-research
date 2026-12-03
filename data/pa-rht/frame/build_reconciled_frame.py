"""Build the December 3 analysis frame from the frozen register and reviewed adjustments."""
import argparse
import csv
from pathlib import Path


FRAME = Path(__file__).resolve().parent
REGISTER_URL = "https://www.pa.gov/agencies/dhs/programs-services/healthcare/rural-health/rural-health-eligible-projects"
FIELDS = (
    "project_id", "frozen_register_keys", "recipient_label", "work_label",
    "region", "funding_route", "authorization_amount_usd_cents", "amount_basis",
    "public_by_date", "source_url", "source_locator", "frame_decision",
)


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def register_projects():
    projects = {}
    for row in read_rows(FRAME / "projects.csv"):
        key = row["record_key"]
        if key in projects:
            raise ValueError(f"Repeated frozen project key {key}")
        projects[key] = {
            "project_id": key,
            "frozen_register_keys": key,
            "recipient_label": row["recipient_label"],
            "work_label": row["work_label"],
            "region": row["region_as_published"],
            "funding_route": row["funding_round_as_published"],
            "authorization_amount_usd_cents": row["listed_amount_usd_cents"],
            "amount_basis": "DHS listed award",
            "public_by_date": "2026-11-25",
            "source_url": REGISTER_URL,
            "source_locator": f"DHS register row {row['source_row']}",
            "frame_decision": "DHS selection retained",
        }
    if len(projects) != 179 or sum(award(row) for row in projects.values()) != 12010676067:
        raise ValueError("The frozen register differs from its published December baseline.")
    return projects


def award(row):
    return int(row["authorization_amount_usd_cents"])


def apply_adjustments(projects, path):
    merged_sources = set()
    adjusted_projects = {}
    for row in read_rows(path):
        if set(row) != set(FIELDS):
            raise ValueError("Adjustment columns differ from the analysis frame.")
        key = row["project_id"]
        if not key or key in projects or key in adjusted_projects:
            raise ValueError(f"Missing or repeated adjustment project ID {key}")
        keys = row["frozen_register_keys"].split("|") if row["frozen_register_keys"] else []
        required = ("recipient_label", "work_label", "public_by_date", "source_url", "source_locator")
        if any(not row[field] for field in required):
            raise ValueError(f"Missing documentary locator or project description for {key}")
        if not "2025-07-04" <= row["public_by_date"] <= "2026-12-02":
            raise ValueError(f"Public availability outside the program and study window for {key}")
        if keys:
            if len(keys) < 2 or len(keys) != len(set(keys)) or set(keys) & merged_sources:
                raise ValueError(f"Repeated or insufficient frozen components for {key}")
            if (row["frame_decision"] != "Joint DHS project"
                    or row["amount_basis"] != "DHS listed award"
                    or award(row) != sum(award(projects[k]) for k in keys)):
                raise ValueError(f"Joint project does not reconcile to frozen amounts for {key}")
            merged_sources.update(keys)
        elif row["frame_decision"] != "Additional public authorization":
            raise ValueError(f"Unexpected disposition for {key}")
        if bool(row["authorization_amount_usd_cents"]) != bool(row["amount_basis"]):
            raise ValueError(f"Amount and its basis must be paired for {key}")
        if row["authorization_amount_usd_cents"] and award(row) < 0:
            raise ValueError(f"Unexpected negative authorization for {key}")
        adjusted_projects[key] = row
    return [row for key, row in projects.items() if key not in merged_sources] + list(adjusted_projects.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = apply_adjustments(register_projects(), FRAME / "resolved-project-adjustments-2026-12-03.csv")
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} projects in the reconciled December 3 frame.")


if __name__ == "__main__":
    main()
