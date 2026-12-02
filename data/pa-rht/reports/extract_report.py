"""Export the three financial schedules in PA's pinned FY2026 annual report."""
import argparse
import csv
import hashlib
import re
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

WORKBOOK_SHA = "2e10e15bdf5bc831668ef48039352b76783cfd6b5535e8e3ff672e2f8f7c9b89"
MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
# Each export follows the source's columns B onward. Explicitly selecting literal
# input columns omits prefilled line numbers and blank/zero template formulas.
SCHEDULES = {
    "First-Tier Entities": ("first_tier", 5, "CDE", [
        "entity_id", "first_tier_entity", "entity_type", "obligated_cents",
        "uncategorized_cents", "total_disbursed_cents", "unliquidated_cents",
        "downstream_disbursed_cents", "retained_disbursed_cents",
        "unpaid_downstream_commitments_cents", "net_available_unliquidated_cents"]),
    "Use of Funds": ("use_of_funds", 4, "CDEFGHIJKLMN", [
        "obligation_id", "obligation_cents", "disbursed_cents", "first_tier_entity",
        "description", "initiative_number", "use_of_funds_category", "administrative_costs_cents",
        "capital_expenditures_cents", "provider_payments_cents", "emr_replacement_cents",
        "rural_tech_catalyst_cents", "no_limitation_confirmation"]),
    "Downstream Reporting": ("downstream", 5, "BEFGH", [
        "parent_id", "parent_entity", "entity_id", "downstream_entity", "entity_type",
        "committed_cents", "retained_disbursed_cents", "downstream_disbursed_cents",
        "accounted_disbursed_cents", "unpaid_downstream_commitments_cents",
        "net_unpaid_cents", "first_tier_entity"]),
}


def to_cents(value):
    if value in (None, ""):
        return ""
    scaled = Decimal(value) * 100
    rounded = scaled.to_integral_value()
    if abs(rounded - scaled) > Decimal("0.00001"):
        raise ValueError(f"Source has sub-cent precision requiring review: {value}")
    return int(rounded)


def export_rows(sheet, strings, start, input_columns, names):
    output = []
    for row in sheet.findall(f"{MAIN}sheetData/{MAIN}row"):
        idx = int(row.attrib["r"])
        if idx < start:
            continue
        values, literals = {}, set()
        for cell in row.findall(f"{MAIN}c"):
            col = re.match("[A-Z]+", cell.attrib["r"]).group()
            value = cell.findtext(f"{MAIN}v")
            category = cell.get("t")
            if category == "s":
                value = strings[int(value)]
            elif category == "inlineStr":
                value = "".join(node.text or "" for node in cell.iter(f"{MAIN}t"))
            elif category == "e":
                raise ValueError(f"Excel error {value} at {cell.attrib['r']}")
            values[col] = value if value is not None else ""
            if value not in ("", None) and cell.find(f"{MAIN}f") is None:
                literals.add(col)
        if not literals.intersection(input_columns):
            continue
        result = {"workbook_row": idx}
        for index, name in enumerate(names, start=ord("B")):
            value = values.get(chr(index), "")
            result[name] = to_cents(value) if name.endswith("_cents") else value
        output.append(result)
    return output


def read_workbook(workbook):
    if hashlib.sha256(workbook.read_bytes()).hexdigest() != WORKBOOK_SHA:
        raise ValueError("Workbook digest differs from the recorded annual return")
    with ZipFile(workbook) as book:
        strings = ["".join(t.text or "" for t in item.iter(f"{MAIN}t"))
                   for item in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        paths = {r.attrib["Id"]: r.attrib["Target"] for r in
                 ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))}
        records = {}
        for sheet in ET.fromstring(book.read("xl/workbook.xml")).iter(f"{MAIN}sheet"):
            title = sheet.attrib["name"]
            if title in SCHEDULES:
                path = "xl/" + paths[sheet.attrib[REL]]
                stem, start, inputs, names = SCHEDULES[title]
                records[stem] = export_rows(ET.fromstring(book.read(path)), strings, start, inputs, names)
        return records


def check(records):
    first, lines, downstream = [records[t] for t in ("first_tier", "use_of_funds", "downstream")]
    assert len(first) == 103 and len(lines) == 137 and len(downstream) == 0
    assert all(x["entity_id"] == str(x["workbook_row"] - 4) for x in first)
    assert all(x["obligation_id"] == "PA" + str(x["workbook_row"] - 3) for x in lines)
    assert len({x["first_tier_entity"] for x in first}) == len(first)
    sums = defaultdict(Counter)
    for x in lines:
        sums[x["first_tier_entity"]].update(obligated=x["obligation_cents"], disbursed=x["disbursed_cents"])
    assert set(sums) == {x["first_tier_entity"] for x in first}
    # Independently recompute the entity-level reference columns from underlying rows.
    for x in first:
        totals = sums[x["first_tier_entity"]]
        assert x["obligated_cents"] - totals["obligated"] == x["uncategorized_cents"] == 0
        assert totals["disbursed"] == x["total_disbursed_cents"] == x["retained_disbursed_cents"]
        balance = x["obligated_cents"] - x["total_disbursed_cents"]
        assert balance == x["unliquidated_cents"] == x["net_available_unliquidated_cents"]
        assert x["downstream_disbursed_cents"] == x["unpaid_downstream_commitments_cents"] == 0
    assert sum(x["obligation_cents"] for x in lines) == 12_308_143_559  # CMS obligated-funds release
    positives = [(x["obligation_id"], x["workbook_row"], x["disbursed_cents"])
                 for x in lines if x["disbursed_cents"] > 0]
    assert positives == [("PA1", 4, 38_967_809)]
    assert sum(x["disbursed_cents"] == 0 for x in lines) == 136




def public_work_labels():
    # Keys refer only to the numbered lines of the hash-pinned PA workbook.
    # Repeated scopes are expected where a single activity appears in several categories.
    groups = [
        (1, 1, "DHS program staffing, benefits, supplies and travel"),
        (2, 2, "Osteopathic medical school administration"),
        (3, 3, "Osteopathic medical school building retrofit"),
        (4, 4, "Osteopathic medical student financial awards"),
        (5, 5, "Department of Health program administration"),
        (6, 6, "Equipment for rural ambulance crews"),
        (7, 7, "Long-term care Quality Investment Program"),
        (8, 8, "Home follow-up visits by paramedics after hospitalization"),
        (9, 9, "Peripartum depression screening and patient support"),
        (10, 10, "Expansion of perinatal TiPS consultation and referral services"),
        (11, 11, "University program administration"),
        (12, 12, "Facility retrofits for regional dental training"),
        (13, 13, "Regional dental training center operations"),
        (14, 14, "Integration of rural behavioral health services"),
        (15, 15, "Evaluation of the state transformation program"),
        (16, 16, "Tamaqua dental education and patient care"),
        (17, 17, "Guthrie Pulse Center pilot administration"),
        (18, 18, "Guthrie Pulse Center pilot operations"),
        (19, 20, "Statewide bridge clinic operations for substance use treatment"),
        (21, 34, "Rural 988 crisis line operations"),
        (35, 35, "Rural outreach for the 988 crisis line"),
        (36, 36, "Facility alterations for rural LIFE/PACE expansion"),
        (37, 37, "Behavioral care integration in rural LIFE/PACE services"),
        (38, 38, "Redesign of the aging and disability resource center"),
        (39, 39, "IT systems for PC Medic training, field and telehealth workflows"),
        (40, 40, "Doula apprenticeship training"),
        (41, 41, "Virtual health career exploration for students"),
        (42, 42, "Central region Rural Care Collaborative administration"),
        (43, 43, "Northeast region Rural Care Collaborative administration"),
        (44, 44, "Northwest region Rural Care Collaborative administration"),
        (45, 45, "North Central region Rural Care Collaborative administration"),
        (46, 46, "Northern Tier Rural Care Collaborative administration"),
        (47, 47, "Southwest region Rural Care Collaborative administration"),
        (48, 48, "Southern Alleghenies Rural Care Collaborative administration"),
        (49, 49, "South Central region Rural Care Collaborative administration"),
        (50, 50, "Review of rural health information systems and data flows"),
        (51, 52, "Mammography, breast ultrasound and medical vacuum equipment"),
        (53, 53, "Operating room ventilation replacement"),
        (54, 55, "Replacement fluoroscopy equipment"),
        (56, 57, "Farrell treatment center van, flooring and painting"),
        (58, 59, "Cranberry Township treatment center van and security cameras"),
        (60, 61, "Greensboro health center dental operatory and floor plan"),
        (62, 63, "Mount Morris pharmacy dispensing and vending equipment"),
        (64, 65, "Rogersville health center building, access and equipment upgrades"),
        (66, 67, "Corry counseling facilities, video calls and clinical documentation"),
        (68, 69, "New Castle treatment center van and facility improvements"),
        (70, 71, "Duncansville treatment center van and interior renovation"),
        (72, 73, "Pharmacy renovation, telehealth and prescription packaging"),
        (74, 75, "Parking, concrete and boiler upgrades at LaFayette Manor"),
        (76, 77, "Pocono behavioral unit and clinical imaging and telehealth equipment"),
        (78, 79, "Hospital sewer repair and network paging system"),
        (80, 81, "Nursing facility lighting, floors, laundry, security and vehicles"),
        (82, 83, "Carbon Campus surgical equipment and sterile storage"),
        (84, 85, "Pike and Wayne County clinic renovations and digital technology"),
        (86, 87, "Shared wound and infusion clinic space and replacement imaging equipment"),
        (88, 89, "Care home roof, flooring, cooling and communications systems"),
        (90, 90, "Mini-split cooling at Bucktail Medical Center"),
        (91, 91, "Behavioral health patient bathrooms and other facility upgrades"),
        (92, 92, "Darway resident, therapy and common-area renovations"),
        (93, 93, "Epworth resident care area renovations"),
        (94, 94, "Medical center heating and cooling replacement"),
        (95, 95, "Pharmacy compounding suite and related upgrades"),
        (96, 96, "Air handling, refrigeration, elevator and chiller replacements"),
        (97, 97, "Accessible entrance route for behavioral health treatment"),
        (98, 98, "Meadow View resident care area renovations"),
        (99, 99, "Rooftop air handling unit and supporting systems"),
        (100, 100, "Hospital cogeneration engine upgrade"),
        (101, 101, "Lehighton hospital roof replacement"),
        (102, 102, "Weatherwood resident care area renovations"),
        (103, 103, "Ten electrical transfer switches for backup generation"),
        (104, 104, "Hospital elevator repairs and modernization"),
        (105, 105, "Uniontown hospital roof replacement"),
        (106, 106, "Wyoming County healthcare center electrical upgrades"),
        (107, 107, "Low-profile beds for skilled nursing residents"),
        (108, 108, "Clarion hospital CT scanner replacement"),
        (109, 109, "Replacement IT equipment for field staff"),
        (110, 110, "Radiology and intensive care equipment upgrades"),
        (111, 111, "Hospital and rural clinic telecommunications replacement"),
        (112, 112, "Bloomsburg hospital X-ray replacement"),
        (113, 113, "Portable CT imaging at Jersey Shore hospital"),
        (114, 114, "CT imaging installation at Lewistown hospital"),
        (115, 115, "Equipment for a fourth operating room at Geisinger St. Luke's"),
        (116, 116, "Ultrasound, telehealth, retinal screening and inpatient equipment"),
        (117, 117, "Digital platform for rapid psychiatric and community treatment"),
        (118, 118, "Equipment for a sixth operating room at Monroe Campus"),
        (119, 119, "VoIP telephone installation for the nursing facility"),
        (120, 120, "Neurosurgical navigation and 3D imaging equipment"),
        (121, 121, "Lawrence County LIFE transportation bus"),
        (122, 123, "Prenatal imaging, diagnostics, home monitoring and IV infusion"),
        (124, 124, "Ambulance service training and conference space expansion"),
        (125, 125, "Lewistown treatment center passenger van"),
        (126, 126, "Clearfield treatment center passenger van"),
        (127, 127, "Watsontown treatment center passenger van"),
        (128, 129, "Generator, brain stimulation equipment, flooring and computers"),
        (130, 130, "Wheelchair-accessible patient transportation van"),
        (131, 131, "Fire sprinkler expansion into assisted living"),
        (132, 132, "Four vehicles for patient transportation"),
        (133, 133, "Nurse aide training facility"),
        (134, 134, "Nonemergency transport van with a stretcher chair"),
        (135, 135, "Armstrong County LIFE transportation bus"),
        (136, 136, "Butler County LIFE transportation bus"),
        (137, 137, "Ambulance purchase"),
    ]
    return {f"PA{n}": label for start, end, label in groups for n in range(start, end + 1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--source-text-dir", type=Path, help="Optional separate local folder for the verbatim use-of-funds schedule")
    args = parser.parse_args()
    records = read_workbook(args.workbook)
    check(records)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    labels = public_work_labels()
    use_rows = records["use_of_funds"]
    assert set(labels) == {row["obligation_id"] for row in use_rows}
    if args.source_text_dir is not None:
        if args.source_text_dir.resolve() == args.output_dir.resolve():
            parser.error("Use a separate local folder for source text")
        args.source_text_dir.mkdir(parents=True, exist_ok=True)
        with (args.source_text_dir / "use_of_funds_source.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=use_rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(use_rows)
    for row in use_rows:
        del row["description"]
        row["work_label"] = labels[row["obligation_id"]]
    for stem, _, _, names in SCHEDULES.values():
        names = ["work_label" if name == "description" else name for name in names]
        with (args.output_dir / (stem + ".csv")).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["workbook_row", *names], lineterminator="\n")
            writer.writeheader()
            writer.writerows(records[stem])
    print("Annual return verified and exported: 103 first-tier, 137 use-of-funds, 0 downstream rows.")


if __name__ == "__main__":
    main()
