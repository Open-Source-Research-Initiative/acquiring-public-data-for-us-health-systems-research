"""Build the December 2 exploratory organization-name queue using the two published CSVs."""
import csv
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = (
    "candidate_row_id", "payee_row_id", "source_id", "source_row", "payment_date",
    "report_fiscal_year", "payee_name", "candidate_status", "match_method",
    "register_record_key", "register_recipient_label", "evidence_status", "source_accessed_on",
)
# PennWATCH concatenates the name and mailing address in these two source editions.
ADDRESS_START = re.compile(r"\s+(?=(?:\d+\b|P\.?\s*O\.?\s*BOX\b|ONE NOLTE DR\b))", re.I)
# These pairs have independent address corroboration recorded in payee-candidates.md.
ADDRESSED_PAYEES = {
    "CAMERON COUNTY AMBULANCE 299 E 2ND ST EMPORIUM, PA 15834": "cameron county ambulance service",
    "ROBERT PACKER HOSPITAL ROBERT 1 GUTHRIE SQ STE B SAYRE, PA 18840": "robert packer hospital",
    "BIRTH CARE & FAM HEALTH SERVICE P.O. Box 152 BART, PA 17503":
        "birth care and family health services harvest drive location",
}
# DHS itself lists both Barnes names together. Cornerstone's own site identifies Inc.
REGISTER_NAME_VARIANTS = {
    "barnes kasson hospital": "barnes kasson county hospital",
    "cornerstone care": "cornerstone care inc",
    "cornerstone care inc mt morris": "cornerstone care inc",
    "cornerstone care inc rogersville": "cornerstone care inc",
}


def words(s):
    return " ".join(re.findall(r"[a-z0-9]+", s.casefold().replace("&", " and ")))


def org_key(label):
    # Use the register's pre-DBA name. Explicit site and acronym annotations may follow.
    legal = re.split(r"\bdba\b| \- |\s+\([A-Z]{2,}\)$", label, flags=re.I)[0]
    key = words(legal)
    return REGISTER_NAME_VARIANTS.get(key, key)


def choose_group(payee, name, groups):
    key = org_key(name)
    if payee in ADDRESSED_PAYEES:
        target = ADDRESSED_PAYEES[payee]
        if target not in groups:
            raise ValueError(f"address-corroborated recipient is absent: {target}")
        return target, "name_and_published_address"
    if key in groups:
        return key, "organization_name"
    # Only payee strings at the maximum observed length qualify. Match the complete
    # normalized string from its first character, allowing a leading article.
    if len(name) == 35:
        prefix = words(name).removeprefix("the ")
        hits = [key for key in groups if key.removeprefix("the ").startswith(prefix)]
        if len(hits) == 1:
            return hits[0], "unique_35_character_prefix"
    return None, "abstained"


def read(path):
    with path.open(newline="", encoding="utf-8") as src:
        return list(csv.DictReader(src))


def main():
    groups = defaultdict(list)
    projects = read(HERE.parent / "frame/projects.csv")
    if len({p["record_key"] for p in projects}) != len(projects):
        raise ValueError("Duplicate register keys")
    for project in projects:
        groups[org_key(project["recipient_label"])].append(project)

    queue = []
    seen = set()
    for row in read(HERE / "pennwatch-category-payees.csv"):
        payee_row_id = f"{row['source_id']}#row-{row['source_row']}"
        if payee_row_id in seen:
            raise ValueError(f"Repeated source locator: {payee_row_id}")
        seen.add(payee_row_id)
        parts = ADDRESS_START.split(row["payee"], maxsplit=1)
        if len(parts) != 2:
            raise ValueError(f"Check the name/address boundary for {payee_row_id}")
        name = parts[0]
        key, method = choose_group(row["payee"], name, groups)
        candidates = groups.get(key, [])
        status = "no_name_candidate"
        if candidates:
            status = "one_registered_candidate" if len(candidates) == 1 else "multiple_registered_candidates"
        for project in candidates or [{}]:
            project_key = project.get("record_key", "")
            queue.append({
                "candidate_row_id": f"{payee_row_id}|{project_key or 'unresolved'}",
                "payee_row_id": payee_row_id, "source_id": row["source_id"],
                "source_row": row["source_row"], "payment_date": row["payment_date"],
                "report_fiscal_year": row["report_fiscal_year"], "payee_name": name,
                "candidate_status": status, "match_method": method,
                "register_record_key": project_key,
                "register_recipient_label": project.get("recipient_label", ""),
                "evidence_status": "issued_to_payee_project_allocation_unresolved",
                "source_accessed_on": "2026-12-02",
            })
    with (HERE / "payee-candidates.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(queue)


if __name__ == "__main__":
    main()
