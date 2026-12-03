"""Build or verify project-level July report and December PennWATCH source context."""

import argparse
import csv
from collections import defaultdict
import io
from pathlib import Path
import re


DIRECTORY = Path(__file__).resolve().parent
DATA = DIRECTORY.parent
OUTPUT = DIRECTORY / "december-2026-project-context.csv"
JULY_REPORT_START = "2025-12-29"
JULY_REPORT_END = "2026-07-31"
JULY_WORKBOOK = "https://kffhealthnews.org/wp-content/uploads/sites/8/2026/11/PA.xlsx"
ADMITTED_OUTSIDE_STATUSES = {"include_named_operator_project", "include_named_work", "include_component"}
JULY_LOCATOR = re.compile(r"Use of Funds rows? (\d+)(?:[–-](\d+))? \((PA\d+(?: and PA\d+)*)\)")
CONTEXT_FIELDS = (
    "july_scope_link_status", "july_return_start", "july_return_end", "july_workbook_url",
    "july_obligation_ids", "july_workbook_rows", "july_registered_component_keys",
    "july_obligation_cents_by_line", "july_reported_disbursed_cents_by_line",
    "july_matched_obligation_cents", "july_matched_reported_disbursed_cents",
    "july_disbursed_cell_status", "pennwatch_scope_status",
    "pennwatch_candidate_row_ids", "pennwatch_original_candidate_row_ids",
    "pennwatch_supplemental_candidate_row_ids", "pennwatch_same_issue_appropriation_row_ids",
)


def read_csv(relative_path):
    with (DATA / relative_path).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def unique_index(rows, key):
    index = {}
    for row in rows:
        identifier = row[key]
        if not identifier or identifier in index:
            raise ValueError(f"Missing or duplicate {key}: {identifier!r}")
        index[identifier] = row
    return index


def frozen_key_index(projects):
    keys = (
        {"key": key, "project": project}
        for project in projects
        for key in project["frozen_register_keys"].split("|")
        if key
    )
    index = {key: record["project"] for key, record in unique_index(keys, "key").items()}
    source_keys = unique_index(read_csv("frame/projects.csv"), "record_key")
    if index.keys() != source_keys.keys() or len(index) != 179:
        raise ValueError("The reconciled projects do not represent all 179 frozen register keys exactly once.")
    return index


def july_line(project, source, register_key=""):
    return {"project_id": project["project_id"], "source": source, "register_key": register_key}


def july_lines(projects, frozen_keys):
    source_rows = unique_index(read_csv("reports/use_of_funds.csv"), "obligation_id")
    crosswalk = unique_index(read_csv("frame/annual-report-crosswalk.csv"), "workbook_obligation_id")
    outside = unique_index(read_csv("frame/outside-register-2026-12-03.csv"), "obligation_id")
    if crosswalk.keys() != source_rows.keys():
        raise ValueError("The July crosswalk and report extract have different obligation IDs.")
    for key, match in crosswalk.items():
        source = source_rows[key]
        if source["workbook_row"] != match["report_row"] or source["obligation_cents"] != match["report_obligation_usd_cents"]:
            raise ValueError(f"The July locator or amount differs in the register crosswalk: {key}")

    lines = []
    for key, match in crosswalk.items():
        register_key = match["register_record_key"]
        if register_key:
            lines.append(july_line(frozen_keys[register_key], source_rows[key], register_key))

    admitted_ids = {key for key, row in outside.items() if row["status"] in ADMITTED_OUTSIDE_STATUSES}
    linked_outside_ids = set()
    for project in projects:
        if project["frozen_register_keys"]:
            continue
        locator = JULY_LOCATOR.match(project["source_locator"])
        if not locator or project["source_url"] != JULY_WORKBOOK or project["amount_basis"] != "July reported obligation":
            raise ValueError(f"Additional project has no documented July workbook link: {project['project_id']}")
        first, last, obligation_text = locator.groups()
        obligation_ids = obligation_text.split(" and ")
        expected_rows = list(range(int(first), int(last or first) + 1))
        actual_rows = [int(source_rows[key]["workbook_row"]) for key in obligation_ids]
        if expected_rows != actual_rows:
            raise ValueError(f"Additional project has a different July row locator: {project['project_id']}")
        total = 0
        for key in obligation_ids:
            source = source_rows[key]
            if key not in admitted_ids or key in linked_outside_ids:
                raise ValueError(f"Unadmitted or repeated outside-register obligation: {key}")
            if (source["workbook_row"] != outside[key]["workbook_row"]
                    or source["obligation_cents"] != outside[key]["july_obligation_cents"]):
                raise ValueError(f"The July locator or amount differs in the outside-register crosswalk: {key}")
            lines.append(july_line(project, source))
            linked_outside_ids.add(key)
            total += int(source["obligation_cents"])
        if total != int(project["authorization_amount_usd_cents"]):
            raise ValueError(f"The admitted July component amounts differ for {project['project_id']}")

    unique_index([line["source"] for line in lines], "obligation_id")
    if linked_outside_ids != admitted_ids:
        raise ValueError("The 197-project frame does not account for every admitted July obligation.")
    by_project = defaultdict(list)
    for line in sorted(lines, key=lambda item: int(item["source"]["workbook_row"])):
        by_project[line["project_id"]].append(line)
    return by_project


def candidate_links(frozen_keys):
    reviewed = unique_index(read_csv("issuer/pennwatch-payment-review.csv"), "pennwatch_row_id")
    appropriation_view = (
        {**row, "candidate_id": f"{row['original_source_id']}#row-{row['original_body_row']}"}
        for row in read_csv("issuer/public-issuer-search-2026-12-03.csv")
    )
    mirrors = unique_index(appropriation_view, "candidate_id")
    if reviewed.keys() != mirrors.keys():
        raise ValueError("The reviewed PennWATCH rows and their same-issue appropriation counterparts differ.")

    by_project = defaultdict(dict)
    for row_id, row in reviewed.items():
        mirror = mirrors[row_id]
        if (row["displayed_payment_usd"] != mirror["payment_display_dollars"]
                or row["issued_on"] != mirror["payment_date"] or mirror["project_allocation"] != "unresolved"):
            raise ValueError(f"PennWATCH source-scope or amount differs: {row_id}")
        for column, kind in (("original_candidate_keys", "original"), ("supplemental_candidate_keys", "supplemental")):
            for key in filter(None, map(str.strip, row[column].split("|"))):
                project_id = frozen_keys[key]["project_id"]
                links = by_project[project_id]
                if row_id not in links:
                    links[row_id] = {
                        "kinds": set(),
                        "mirror_id": f"{mirror['source_edition']}#row-{mirror['appropriation_body_row']}",
                    }
                links[row_id]["kinds"].add(kind)
    return by_project


def july_fields(lines):
    if not lines:
        return {"july_scope_link_status": "no_matched_july_obligation_line"}

    sources = [line["source"] for line in lines]
    disbursed = [source["disbursed_cents"] for source in sources]
    populated = [int(amount) for amount in disbursed if amount]
    status = "all_matched_lines_report_numeric"
    if not populated:
        status = "no_matched_line_reports_numeric"
    elif len(populated) < len(disbursed):
        status = "some_matched_lines_report_numeric"

    return {
        "july_scope_link_status": "matched_july_obligation_lines",
        "july_return_start": JULY_REPORT_START,
        "july_return_end": JULY_REPORT_END,
        "july_workbook_url": JULY_WORKBOOK,
        "july_obligation_ids": "|".join(source["obligation_id"] for source in sources),
        "july_workbook_rows": "|".join(source["workbook_row"] for source in sources),
        "july_registered_component_keys": "|".join(line["register_key"] for line in lines if line["register_key"]),
        "july_obligation_cents_by_line": "|".join(source["obligation_cents"] for source in sources),
        "july_reported_disbursed_cents_by_line": "|".join(amount or "blank" for amount in disbursed),
        "july_matched_obligation_cents": sum(int(source["obligation_cents"]) for source in sources),
        "july_matched_reported_disbursed_cents": sum(populated) if len(populated) == len(disbursed) else "",
        "july_disbursed_cell_status": status,
    }


def pennwatch_fields(links, project):
    if not project["frozen_register_keys"]:
        return {"pennwatch_scope_status": "outside_december_candidate_ledger_frame"}
    if not links:
        return {"pennwatch_scope_status": "no_candidate_link_in_reviewed_rows"}
    return {
        "pennwatch_scope_status": "candidate_link_recorded_allocation_unresolved",
        "pennwatch_candidate_row_ids": "|".join(links),
        "pennwatch_original_candidate_row_ids": "|".join(k for k, link in links.items() if "original" in link["kinds"]),
        "pennwatch_supplemental_candidate_row_ids": "|".join(
            k for k, link in links.items() if "supplemental" in link["kinds"]
        ),
        "pennwatch_same_issue_appropriation_row_ids": "|".join(link["mirror_id"] for link in links.values()),
    }


def context_bytes():
    projects = read_csv("frame/reconciled-projects-2026-12-03.csv")
    if len(unique_index(projects, "project_id")) != 197:
        raise ValueError("Expected the approved 197-project frame.")
    frozen_keys = frozen_key_index(projects)
    by_project = july_lines(projects, frozen_keys)
    candidates = candidate_links(frozen_keys)
    rows = (
        {
            **project,
            **july_fields(by_project[project["project_id"]]),
            **pennwatch_fields(candidates[project["project_id"]], project),
        }
        for project in projects
    )
    with io.StringIO(newline="") as output:
        writer = csv.DictWriter(output, fieldnames=tuple(projects[0]) + CONTEXT_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return output.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="Check the committed context table.")
    action.add_argument("--output", type=Path, help="Write the context table to the given path.")
    args = parser.parse_args()
    try:
        expected = context_bytes()
        if args.check:
            if OUTPUT.read_bytes() != expected:
                raise ValueError(f"The context table differs from the source-linked build: {OUTPUT}")
            print("Verified the 197-project December source context table.")
        else:
            args.output.write_bytes(expected)
            print(f"Wrote the 197-project December source context table to {args.output}.")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
