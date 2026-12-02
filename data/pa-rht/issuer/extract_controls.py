"""Extract the November/December 2026 source freeze. Run with PyMuPDF."""
import argparse
import csv
import datetime as dt
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile

import pymupdf


ACCOUNTS = {
    '71175': ('Human Services', 'Rural Health Transformation'),
    '71180': ('Human Services', 'Rural Health Transformation Program RA-Admin'),
    '80940': ('Health', 'Rural Health Transformation Program Restricted Account'),
    '80941': ('Aging', 'Rural Health Transformation Program Restricted Account'),
}
BUDGET_COLS = ['appropriation_cents', 'estimated_augmentation_cents', 'actual_augmentation_revenue_cents',
               'lapses_cents', 'commitments_cents', 'expenditure_cents', 'available_cents']
TREASURY_COLS = ['appropriation_cents', 'augmentation_cents', 'payments_cents', 'lapses_cents', 'balance_cents']
MONEY = re.compile(r'-?[\d,]+\.\d{2}')
BASE_KEYS = ['agency', 'fund_symbol', 'appropriation_year', 'account_title']


def cents(cell):
    if not MONEY.fullmatch(cell):
        raise ValueError('Unexpected currency format: ' + cell)
    return int(Decimal(cell.replace(',', '')) * 100)


def save(out, name, fields, rows):
    with (out / name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def treasury(path):
    date = path.stem.removeprefix('SOA')
    if path.suffix == '.zip':
        with ZipFile(path) as z:
            [member] = z.namelist()
            blob = z.read(member)
    else:
        blob = path.read_bytes()
    doc = pymupdf.open(stream=blob, filetype='pdf')
    head = doc[0].get_text()
    period, fiscal_year = re.search(r'Accounting Period (\d+) and Fiscal Year (\d+)', head).groups()
    assert 'PAT_GL000294' in head and dt.date.fromisoformat(date).strftime('%m/%d/%Y') in head
    rows = {}
    for page in doc:
        lines = [l.strip() for l in page.get_text().splitlines()]
        for i, code in enumerate(lines):
            if code not in ACCOUNTS:
                continue
            assert 'Payments' in lines
            values = lines[i + 1:i + 24]
            j = next(k for k,v in enumerate(values) if re.fullmatch(r'20\d{2}',v))
            year = values[j]
            agency, name = ACCOUNTS[code]
            key = code, year
            assert key not in rows
            amounts = dict(zip(TREASURY_COLS, map(cents, values[j+1:j+6]), strict=True))
            rows[key] = dict(snapshot_date=date, accounting_period=period, report_fiscal_year=fiscal_year,
                             agency=agency, fund_symbol=code, appropriation_year=year, account_title=name,
                             **amounts, source_id=path.name, pdf_page=page.number + 1)
    assert ('71175', '2025') in rows
    return rows, sha256(blob).hexdigest()


def budget(path):
    date = path.name[:10]
    month = date[:7]
    # July is only labelled to the month on the publisher's index and in the document.
    day = '' if month == '2026-07' else date
    rows = {}
    agency = ''
    for page in pymupdf.open(path):
        text = page.get_text(sort=True)
        words = page.get_text('words')
        for line in text.splitlines():
            if m := re.search(r'^\s*BA \d+ - (.*)',line):
                agency = m[1].strip()
            m = re.match(r'\s*(71175|71180|80940|80941)\s+(20\d{2})\s+', line)
            if not m:
                continue
            code, year = m.groups()
            assert agency == ACCOUNTS[code][0], (agency, code)
            [label] = [w for w in words if w[4]==code and w[0]<65]
            # PDF uses right-aligned monetary columns; missing printed amounts stay missing.
            amounts = {}
            for w in words:
                if 8 < w[1]-label[1] < 20 and MONEY.fullmatch(w[4]):
                    edges = [180, 282, 381, 476, 575, 673, 767]
                    nearest = min(range(len(edges)), key=lambda i: abs(edges[i]-w[2]))
                    assert abs(edges[nearest]-w[2])<8, (path.name,page.number,w)
                    fld = BUDGET_COLS[nearest]
                    assert fld not in amounts
                    amounts[fld] = cents(w[4])
            assert 'appropriation_cents' in amounts and 'available_cents' in amounts
            key = code,year
            assert key not in rows
            rows[key] = dict(snapshot_month=month, snapshot_date=day, agency=agency, fund_symbol=code,
                             appropriation_year=year, account_title=ACCOUNTS[code][1], **amounts,
                             source_id=path.name, pdf_page=page.number+1)
    assert ('71175','2025') in rows
    return rows


def main(raw, out):
    budget_rows, treasury_rows = [], []
    for f in sorted(raw.glob('*-general-fund-status.pdf')):
        budget_rows.extend(budget(f).values())
    by_day = {}
    for f in sorted(raw.glob('SOA*'), key=lambda p:(p.stem, p.suffix!='.zip')):
        if f.suffix not in {'.zip','.pdf'}:
            continue
        rows, checksum = treasury(f)
        if f.stem in by_day:
            assert by_day[f.stem]==checksum, 'Different daily and monthly PDF versions for '+f.stem
            continue
        by_day[f.stem]=checksum
        treasury_rows.extend(rows.values())
    assert budget_rows and treasury_rows
    save(out,'fiscal-controls.csv',['snapshot_month','snapshot_date']+BASE_KEYS+BUDGET_COLS+['source_id','pdf_page'],budget_rows)
    save(out,'treasury-controls.csv',['snapshot_date','accounting_period','report_fiscal_year']+BASE_KEYS+TREASURY_COLS+['source_id','pdf_page'],treasury_rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw',type=Path)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args()
    main(args.raw,args.out)
