"""Recreate the 2027-01-01 register concordance and issuer observations from pinned HTML."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATA = HERE.parent
sys.path.insert(0, str(DATA / "frame"))
from extract_frame import HEADER, SourceTable, write_csv


def read(path):
    with (DATA / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


def index(rows, key):
    result = {}
    for row in rows:
        value = key(row)
        if not value or value in result:
            raise ValueError(f"Missing or repeated key: {value}")
        result[value] = row
    return result


def table(folder, source_id):
    receipt, = [r for r in read("handoff/sources.csv") if r["source_id"] == source_id]
    raw = (folder / source_id).read_bytes()
    if sha256(raw).hexdigest() != receipt["sha256"]:
        raise ValueError(f"Different {source_id} edition. Review the crosswalk before reuse.")
    parser = SourceTable()
    parser.feed(raw.decode("utf-8-sig"))
    parser.close()
    result, = parser.tables
    return result


def register_key(cells):
    # Same normalized six cells as the frozen DHS extractor.
    return "PA:" + sha256(json.dumps(cells, ensure_ascii=False).encode()).hexdigest()[:20]


# Reviewed row correspondence for this digest only. DHS reordered technology
# selections and round 2. Row numbers without an edition are not identifiers.
FROZEN_ROWS = [*range(1, 67), *range(141, 160), 138, 139, 140, *range(160, 164),
               *range(67, 138), *range(164, 180)]
# A comparison target need not be the same authorization. See the review note.
ADDITIONS = {
    180: ("PA39", "scope_overlap"),
    **{n: (f"PA{n - 160}", "operator_relisting") for n in range(181, 195) if n != 189},
    189: ("PA29", "operator_authority_open"),
    195: ("PA14", "party_conflict"),
    196: ("PA15", "bundle"),
    197: ("", "timing_open"),
    198: ("PA50", "scope_overlap"),
    199: ("PA36|PA37", "joint_components"),
    200: ("PA6", "pool"),
    201: ("PA7", "pool"),
    202: ("PA8", "unit_open"),
    203: ("PA10", "unit_open"),
    204: ("PA9", "unit_open"),
    205: ("", "timing_open"),
    206: ("", "timing_open"),
    207: ("PA38", "scope_overlap"),
    208: ("", "administration"),
    209: ("", "timing_open"),
    210: ("PA35", "unit_open"),
}


def component_keys(value):
    # A blank field means no link. A blank within a list is a missing identifier.
    keys = [] if value == "" else value.split("|")
    if any(not key.strip() for key in keys) or len(keys) != len(set(keys)):
        raise ValueError(f"Repeated or missing component in {value!r}")
    return keys


def project_index(scores, field):
    owners = {}
    for row in scores:
        for key in component_keys(row[field]):
            if key in owners:
                raise ValueError(f"Repeated {field} entry: {key}")
            owners[key] = row["project_id"]
    return owners


def comparison_project(key, lines, by_key, by_line):
    # A single row can cover several July lines, but only one comparison project.
    targets = {by_key[key]} if key else set()
    for line in component_keys(lines):
        if line not in by_line:
            raise ValueError(f"Unrecognized July line: {line}")
        targets.add(by_line[line])
    if len(targets) > 1:
        raise ValueError(f"Conflicting projects for {key} and July lines {lines}")
    return next(iter(targets), "")


def crosswalk(table_rows):
    header, *rows = table_rows
    if header != HEADER or len(rows) != 210:
        raise ValueError("Unexpected DHS layout")
    frozen = index(read("frame/projects.csv"), lambda r: int(r["source_row"]))
    scores = read("snapshots/december-2026-scores.csv")
    by_key = project_index(scores, "frozen_register_keys")
    by_line = project_index(scores, "july_obligation_ids")
    for row in read("frame/outside-register-2026-12-03.csv"):
        if row["status"].startswith("unresolved_"):
            line = row["obligation_id"]
            if line in by_line:
                raise ValueError(f"Unresolved July line assigned to a project: {line}")
            by_line[line] = ""
    components = read("frame/annual-report-crosswalk.csv")
    for n, cells in enumerate(rows, 1):
        name, amount, description, region, initiative, route = cells
        cents = Decimal(amount.removeprefix("$").replace(",", "")) * 100
        if cents != int(cents):
            raise ValueError(f"Unexpected DHS precision at row {n}")
        key = frozen_row = ""
        if n <= len(FROZEN_ROWS):
            frozen_row = FROZEN_ROWS[n - 1]
            old = frozen[frozen_row]
            key = old["record_key"]
            lines = "|".join(r["workbook_obligation_id"] for r in components
                             if r["register_record_key"] == key)
            # Substitute just the new description into the prior six fields.
            trial = [old["recipient_label"], old["amount_as_published"], description,
                     old["region_as_published"], old["initiative_as_published"],
                     old["funding_round_as_published"]]
            status = "relisted" if register_key(trial) == key else "description_changed"
            if int(old["listed_amount_usd_cents"]) != cents:
                status = "amount_changed"
        else:
            lines, status = ADDITIONS[n]
        target = comparison_project(key, lines, by_key, by_line)
        yield dict(source_row=n, frozen_row=frozen_row, edition_key=register_key(cells),
                   frozen_key=key, comparison_project_id=target, july_scope_ids=lines,
                   recipient=name, amount_as_published=amount, listed_cents=int(cents),
                   region=region, initiative=initiative, route=route, disposition=status)


PAYEE_HEADER = ["Payee Name and Address", "Expenditure Category -> Sub Category", "Approp Year",
                "Fund Source", "Payment Date", "Amount Paid", "Payee Name", "Expenditure Category",
                "Expenditure Sub Category"]


def signature(row):
    return tuple(row[k] for k in ("payee_name_as_displayed", "payment_date", "payment_display_dollars",
                                  "appropriation_year", "fund_source", "payment_category",
                                  "payment_subcategory"))


def issues(table_rows):
    header, *rows = table_rows
    if header != PAYEE_HEADER or len(rows) != 61:
        raise ValueError("Unexpected PennWATCH layout")
    old = index(read("issuer/public-issuer-search-2026-12-03.csv"), signature)
    seen = set()
    for n, cells in enumerate(rows, 1):
        _, _, year, fund, date, usd, name, category, subcategory = cells
        date = datetime.strptime(date, "%m/%d/%Y").date().isoformat()
        amount = usd.removeprefix("$").replace(",", "")
        key = (name, date, amount, year, fund, category, subcategory)
        if key in seen or fund != "Federal" or not amount.isdigit():
            raise ValueError(f"Ambiguous issuer observation at row {n}")
        seen.add(key)
        prior = old.pop(key, None)
        if prior:
            event = f"{prior['original_source_id']}#row-{prior['original_body_row']}"
        else:
            event = f"PW-20270101-{n}"
        yield dict(event_id=event, source_id="pw-detail", source_row=n,
                   prior_body_row=prior["appropriation_body_row"] if prior else "",
                   authority_id="DHS-203H", payee=name, stage="state_issue", event_date=date,
                   currency="USD", displayed_dollars=amount, appropriation_year=year,
                   fund_source=fund, category=category, subcategory=subcategory,
                   allocation_status="unresolved" if prior else "awaiting_review")
    if old:
        raise ValueError("A December issue lacks a unique counterpart")


def build(source, output, descriptions=False):
    register = table(source, "register")
    projects = list(crosswalk(register))
    payments = list(issues(table(source, "pw-detail")))
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("register", projects), ("events", payments)):
        write_csv(output / f"{name}.csv", list(rows[0]), rows)
    if descriptions:
        for project, cells in zip(projects, register[1:], strict=True):
            project["description_as_published"] = cells[2]
        write_csv(output / "register-with-descriptions.csv", list(projects[0]), projects)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--descriptions", action="store_true", help="Also write a private source companion")
    args = parser.parse_args()
    if args.descriptions and args.output_dir.resolve().is_relative_to(DATA.parents[1]):
        parser.error("Keep the source companion outside the repository")
    build(args.source_dir, args.output_dir, args.descriptions)
