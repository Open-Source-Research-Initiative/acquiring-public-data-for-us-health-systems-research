"""Reproduce the announcement-only, pinned July-report to DHS-register crosswalk.

B/C/E/F of 'Use of Funds' identify the source line, obligation, entity and scope.
Internal worksheet IDs locate the archived file. No payment attributes enter this comparison.
"""
import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import re
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
WORKBOOK_SHA256 = "2e10e15bdf5bc831668ef48039352b76783cfd6b5535e8e3ff672e2f8f7c9b89"

# Scope decisions fixed to the hash-pinned source editions. Each number on the right
# denotes a DHS row locator, which is resolved to its full content-derived key.
DIRECT = {2:176, 3:176, 4:176, 12:177, 13:177, 16:179, 17:178, 18:178, 19:164, 20:166,
          40:165, 41:175, 42:170, 43:167, 44:174, 45:171, 46:168, 47:172, 48:169, 49:173}
# Review notes for partially revised text in the Rapid Response scope matches.
EXCEPTIONS = {
    74:(42,"Paving, boiler, campus surfaces and accessible transportation match."),
    75:(42,"Paving, boiler, campus surfaces and accessible transportation match."),
    78:(28,"Sewer, drainage and facility communication work matches at the same hospital."),
    79:(28,"Sewer, drainage and facility communication work matches at the same hospital."),
    81:(37,"Lighting, flooring, laundry, access control and resident transport match."),
    83:(19,"Carbon campus sterile storage and equipment plans match."),
    102:(47,"The Weatherwood facility and the same six renovation areas are identified."),
    105:(13,"The issuer names WVU Medicine - Uniontown Hospital. Both scopes specify replacing its roof."),
    107:(63,"The Rouse Home and its purchase of 120 low-profile beds are identified."),
    122:(65,"Birth Care prenatal diagnostics, home monitoring and infusion form part of the Gordonville scope."),
    123:(65,"Birth Care prenatal diagnostics, home monitoring and infusion form part of the Gordonville scope."),
    124:(62,"The Cameron County Ambulance Service training-room expansion is identified."),
    127:(51,"Watsontown treatment center and its transportation van are identified under spelling variants."),
    133:(53,"The Lutheran Home at Kane and its nurse aide training center are identified."),
}

EXTERNAL = {
    1:("administrative_pool","DHS program administration","General program-level salaries, benefits, supplies and travel."),
    5:("administrative_pool","Health Department program administration","General Department of Health administrative costs."),
    6:("agency_program_scope","Ambulance equipment enhancement initiative","Agency-level initiative may cover other listed EMS work. Confirm contracts and participating agencies."),
    7:("agency_program_scope","Long-term care Quality Investment Program","Agency-level QIP funding. Identify selections under RFA 67-212 before adding facility projects."),
    8:("agency_program_scope","Hospital-to-home paramedicine program","Program work could encompass listed hospital-to-home vehicle activity. Determine delegated entities and scope."),
    9:("agency_program_scope","Peripartum depression screening and support","Named agency work. The downstream implementer and distinct selection require confirmation."),
    10:("agency_program_scope","Perinatal psychiatric consultation expansion","TiPS program work is named. Establish scope and downstream selection before counting one or more projects."),
    11:("administrative_pool","University administration for RHT programs","The entry does not allocate administrative costs among individual programs."),
    14:("outside_register_named_work","Rural behavioral health integration in primary care","University of Pittsburgh collaborative care work differs from its listed dental centers and the addiction bridge clinic."),
    15:("program_evaluation_scope","RHT program evaluation","Pittsburgh is the named evaluator. Decide treatment of program management and obtain scope before adding a project."),
    35:("agency_program_scope","Rural 988 public awareness campaign","The state names General Services separately from the 14 operating entities. Establish any executing contracts and overlap."),
    36:("outside_register_component","LIFE/PACE expansion and facility retrofits","LIFE Northwestern and its expansion appear outside the three listed LIFE bus purchases. Resolve common project with PA37."),
    37:("outside_register_component","Behavioral health integration for LIFE/PACE","Same named entity and broader scope as PA36. Count only after resolving program versus component identity."),
    38:("agency_program_scope","Redesign of PA Link aging and disability resource network","Publicly specified redevelopment by Aging. Identify operating instruments and the unit of selection."),
    39:("outside_register_named_work","IT and curriculum delivery for Primary Care Medics","Penn State College of Medicine and this work are absent from the frame. Separate the prior proof-of-concept funding."),
    50:("outside_register_named_work","Six-month audit of rural health information technology","For People LLC is named for service blueprints and an information exchange architecture audit. This is distinct from provider onboarding."),
}
for i in range(21,35):
    EXTERNAL[i] = ("outside_register_988_operating_line", "Operate rural 988 crisis services",
                   "State names this operating entity for the 988 initiative. The file does not resolve separate projects versus one multi-entity project.")

def words(s):
    return re.findall(r"[a-z0-9]+", str(s).casefold())

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("workbook", type=Path)
    p.add_argument("full_register_csv", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if sha256(args.workbook.read_bytes()).hexdigest() != WORKBOOK_SHA256:
        raise ValueError("Wrong annual return edition")
    with args.full_register_csv.open(newline="", encoding="utf-8") as f:
        projects = list(csv.DictReader(f))
    if len(projects) != 179 or {r["source_id"] for r in projects} != {"PA-DHS-REGISTER-20261202"}:
        raise ValueError("Wrong DHS frame")
    by_row = {int(r["source_row"]): r for r in projects}
    w = load_workbook(args.workbook, data_only=True, read_only=True)
    sh = w["Use of Funds"]
    # Discard unselected cells; never compare any value from the disbursement column.
    auth_rows = ((row[1], row[2], row[4], row[5]) for row in sh.iter_rows(min_row=3, max_col=6, values_only=True))
    headers = tuple(" ".join(str(v).split()) for v in next(auth_rows))
    if headers != ("Obligation ID","Obligation Amount","First-Tier Entity (Subrecipient or Contractor)","Description"):
        raise ValueError(f"Wrong authority headers: {headers}")
    out = []
    for locator,(line, amount, entity, scope) in enumerate(auth_rows,4):
        if amount is None and entity is None and scope is None:
            continue  # unused template lines can have a pre-populated Obligation ID
        ix = int(line.removeprefix("PA"))
        if not entity or not scope or amount is None:
            raise ValueError(f"Incomplete authority line: {line}")
        pr = None
        if ix in EXTERNAL:
            status, label, reason = EXTERNAL[ix]
        elif ix in DIRECT:
            pr = by_row[DIRECT[ix]]
            label = pr["work_label"]
            status = "register_work_overlap"
            if 42 <= ix <= 49:
                reason = "The register lists this region's individual collaborative. Compare the organization aliases and regional designation before any legal-party linkage."
            elif ix == 20:
                reason = "The Pittsburgh partner and the statewide bridge clinic overlap. UPMC and University of Pittsburgh Physicians are differently named entities."
            else:
                reason = "Named institution and program scope correspond. Several obligations can cover components of a single listed award."
        else:
            if not (51 <= ix <= 137 and re.match(r"^(?:RRS1|RRSI|RSS1)\s*:",str(scope),re.I)):
                raise ValueError(f"Unreviewed source line: {line}")
            desc = re.sub(r"^(?:RRS1|RRSI|RSS1)\s*:\s*", "", str(scope), flags=re.I)
            if ix in EXCEPTIONS:
                target,reason = EXCEPTIONS[ix]
                pr = by_row[target]
            else:
                # Match the substantive word sequence. Punctuation and spacing differ across releases.
                candidates = [r for r in projects if words(r["project_description_as_published"]) == words(desc)
                              and words(r["recipient_label"]) == words(entity)]
                if len(candidates) != 1:
                    raise ValueError(f"{line}: requires documented scope review, exact candidates {len(candidates)}")
                pr = candidates[0]
                reason = "Same normalized recipient and work text in the annual return and Rapid Response register."
            label = pr["work_label"]
            status = "register_work_overlap"
        cents = Decimal(str(amount))*100
        if cents != cents.to_integral_value():
            raise ValueError(f"Subcent precision in source obligation {line}")
        out.append({"report_worksheet":"Use of Funds","report_row":locator,"workbook_obligation_id":line,
                    "report_first_tier_entity":" ".join(entity.split()),"report_obligation_usd_cents":int(cents),
                    "work_label":label,"announcement_disposition":status,"register_record_key":pr["record_key"] if pr else "",
                    "basis_and_remaining_question":reason})
    if {r["workbook_obligation_id"] for r in out} != {f"PA{i}" for i in range(1,138)} or len(out) != 137:
        raise ValueError("Unexpected authority-line coverage")
    with args.output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f,fieldnames=list(out[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)

if __name__ == "__main__":
    main()
