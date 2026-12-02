"""Rebuild the two frame views for the content-pinned December 2026 DHS register."""
import argparse
import csv
import hashlib
import json
import re
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = ["Name", "Total", "Project Description", "Region", "Initiative", "Funding Opportunity"]
SOURCE = json.loads((HERE / "register-source.json").read_text())
FIELDS = ["record_key", "source_row", "recipient_label", "work_label", "amount_as_published",
          "listed_amount_usd_cents", "region_as_published", "initiative_as_published",
          "funding_round_as_published", "source_id"]


class SourceTable(HTMLParser):
    """Replicate the November project's whitespace normalization across inline HTML tags."""
    def __init__(self):
        super().__init__()
        self.tables = []
        self.table = None
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            if self.table is not None:
                raise ValueError("Unexpected nested table")
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in ("th", "td") and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("th", "td") and self.cell is not None:
            self.row.append(" ".join(" ".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None


def extract(source_bytes, labels):
    if hashlib.sha256(source_bytes).hexdigest() != SOURCE["sha256"]:
        raise ValueError("Wrong source edition. Retain the new capture and reconcile it separately.")
    parser = SourceTable()
    parser.feed(source_bytes.decode("utf-8"))
    parser.close()
    table, = [t for t in parser.tables if t and t[0] == HEADER]
    projects = []
    for loc, cells in enumerate(table[1:], 1):
        if not any(cells):
            continue
        recipient, amount, description, region, initiative, route = cells
        if not re.fullmatch(r"\$?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{2})?", amount):
            raise ValueError(f"Unexpected amount syntax at DHS row {loc}: {amount!r}")
        cents = int(Decimal(amount.lstrip("$").replace(",", "")) * 100)
        key = "PA:" + hashlib.sha256(json.dumps(cells, ensure_ascii=False).encode("utf-8")).hexdigest()[:20]
        projects.append(dict(zip(FIELDS, [key, loc, recipient, labels[key], amount, cents, region,
                                         initiative, route, SOURCE["source_id"]], strict=True),
                             project_description_as_published=description))
    keys = {r["record_key"] for r in projects}
    if len(projects) != 179 or len(keys) != 179 or keys != set(labels):
        raise ValueError("Wrong frame keys, duplicated records, or incomplete work labels")
    if sum(r["listed_amount_usd_cents"] for r in projects) != 12010676067:
        raise ValueError("Frame cents do not reconcile to the frozen row total")
    return projects


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_html", type=Path, help="Path to the retained or re-downloaded register HTML")
    p.add_argument("--output", type=Path, required=True, help="Destination for cleaned public metadata CSV")
    p.add_argument("--full-output", type=Path, help="Local companion CSV, including normalized source descriptions")
    args = p.parse_args()
    with (HERE / "work-labels.csv").open(newline="", encoding="utf-8") as infile:
        label_rows = list(csv.DictReader(infile))
    labels = {r["record_key"]: r["work_label"] for r in label_rows}
    if len(labels) != len(label_rows) or not all(labels.values()):
        raise ValueError("Duplicate or empty curated work label")
    rows = extract(args.source_html.read_bytes(), labels)
    if args.full_output and args.full_output.resolve() == args.output.resolve():
        raise ValueError("The full-text companion requires a separate path")
    write_csv(args.output, FIELDS, rows)
    if args.full_output:
        write_csv(args.full_output, FIELDS + ["project_description_as_published"], rows)


if __name__ == "__main__":
    main()
