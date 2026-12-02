"""Rebuild the three previously exposed Pennsylvania cases from frozen public-source HTML."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal
from html import unescape
from pathlib import Path
import re


CASES = {
    'cameron': ('Cameron County Ambulance Service', 'CAMERON COUNTY AMBULANCE'),
    'packer': ('Robert Packer Hospital', 'ROBERT PACKER HOSPITAL ROBERT'),
    'birth-care': ('Birth Care and Family Health Services, Harvest Drive Location', 'BIRTH CARE & FAM HEALTH SERVICE'),
}


def table(html):
    for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>', html, re.I | re.S):
        cells = re.findall(r'<td\b[^>]*>(.*?)</td>', row, re.I | re.S)
        if cells:
            yield [' '.join(unescape(re.sub(r'<[^>]*>', ' ', cell)).split()) for cell in cells]


def main(raw, out):
    source_id = 'pennwatch-category-details.html'
    register = list(table((raw / 'pa-project-register.html').read_text()))
    issues = list(table((raw / source_id).read_text()))
    with (out / 'development-payees.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['case_id','payee','agency','fund_source','appropriation_title','appropriation_year',
                         'payment_date','displayed_dollars','authorized_cents','matched_project_payment_cents',
                         'status','source_id'])
        for case, (project, payee) in CASES.items():
            [authority] = [r for r in register if r[0] == project]
            [payment] = [r for r in issues if len(r)==7 and r[0]=='Federal Payments - Institution Higher Ed-Non-State'
                         and r[1].startswith(payee+' ') and r[2]=='Rural Health Transformation' and r[4]=='Federal']
            _, _, program, year, fund, when, amount = payment
            amount = amount.replace('$','').replace(',','')
            assert amount.isdigit()
            if case=='cameron':
                [independent_route] = [r for r in table((raw / 'pennwatch-cameron.html').read_text()) if r[1]==program]
                assert independent_route[3:] == [year, fund, when, payment[-1]]
            writer.writerow([case,payee,'Human Services',fund,program,year,
                             datetime.strptime(when,'%m/%d/%Y').date(),int(amount),
                             int(100*Decimal(authority[1].replace(',','').replace('$',''))),'',
                             'payee_paid_project_allocation_unresolved',source_id])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw',type=Path)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args()
    main(args.raw,args.out)
