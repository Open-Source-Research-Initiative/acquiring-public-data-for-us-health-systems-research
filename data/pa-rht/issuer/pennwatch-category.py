"""Extract PA RHT lines from the two captured PennWATCH payee-detail tables."""
import argparse
import csv
from datetime import datetime
import hashlib
import json
from html import unescape
from pathlib import Path
import re

CATEGORIES = {
    "pennwatch-category-details.html": "Federal Payments - Institution Higher Ed-Non-State",
    "pennwatch-category-specialized.html": "Other Specialized Services",
}
HEADINGS = ["Sub Category", "Payee", "Appropriation", "Approp Year", "Fund Source",
            "Payment Date", "Expenditure Amount"]
OUTPUT = ["source_id", "source_row", "report_fiscal_year", "category", "payee",
          "appropriation", "appropriation_year", "fund_source", "payment_date", "displayed_amount_usd"]


def visible(markup):
    return " ".join(unescape(re.sub("<[^>]+>", " ", markup)).split())


def select(raw, source, category):
    markup = raw.decode("utf-8-sig")
    tables = re.findall(r'<table\b[^>]*\bid="tblPayeeDetails"[^>]*>(.*?)</table>', markup, re.I | re.S)
    if len(tables) != 1:
        raise ValueError(f"{source}: detail table absent or ambiguous")
    headings = [visible(x) for x in re.findall(r"<th\b[^>]*>(.*?)</th>", tables[0], re.I | re.S)]
    if headings != HEADINGS:
        raise ValueError(f"{source}: source table headings changed")
    body, = re.findall(r"<tbody\b[^>]*>(.*?)</tbody>", tables[0], re.I | re.S)
    for i, tr in enumerate(re.findall(r"<tr\b[^>]*>(.*?)</tr>", body, re.I | re.S), 1):
        cells = [visible(x) for x in re.findall(r"<td\b[^>]*>(.*?)</td>", tr, re.I | re.S)]
        if len(cells) == 1 and not any("Rural Health Transformation" in c for c in cells):
            continue
        if len(cells) != 7 or cells[0] != category or cells[4] != "Federal":
            raise ValueError(f"{source} row {i}: scope or shape changed")
        if cells[2] != "Rural Health Transformation":
            continue
        amt = cells[6].replace("$", "").replace(",", "").replace("(", "-").replace(")", "")
        if not re.fullmatch("-?[0-9]+", amt):
            raise ValueError(f"{source} row {i}: check source currency precision")
        date = datetime.strptime(cells[5], "%m/%d/%Y").date().isoformat()
        yield [source, i, "2026-27", *cells[:5], date, int(amt)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    receipt = json.loads(Path(__file__).with_name("pennwatch-category-source.json").read_text())
    results = []
    for source, category in CATEGORIES.items():
        raw = (args.source_dir / source).read_bytes()
        if hashlib.sha256(raw).hexdigest() != receipt["files"][source]["sha256"]:
            raise ValueError(f"{source}: unexpected source edition")
        results.extend(select(raw, source, category))
    with args.output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(OUTPUT)
        writer.writerows(results)
