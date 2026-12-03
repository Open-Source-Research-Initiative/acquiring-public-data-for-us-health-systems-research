"""Detect changes in selected open sources before the January 2027 evidence cutoff."""

import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
from html import escape, unescape
from http.cookiejar import CookieJar
import io
import json
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin, urlparse
from urllib.request import HTTPCookieProcessor, Request, build_opener, urlopen
from zoneinfo import ZoneInfo


EASTERN = ZoneInfo("America/New_York")
CUTOFF = datetime(2027, 1, 29, 17, tzinfo=EASTERN)
DHS = "https://www.pa.gov/agencies/dhs/programs-services/healthcare/rural-health"
CMS = "https://www.medicaid.gov/resources-for-states/rural-health/rhtp-resources"
CMS_FACT_SHEET = "https://www.cms.gov/newsroom/fact-sheets/rural-health-transformation-program-year-2-awards"
CMS_FILES = (
    ("https://www.medicaid.gov/resources-for-states/downloads/state-scorecard.pdf", "State Scorecards"),
    (CMS + "/RHTP-Obligated-Funds-20261014.pdf", "RHTP Obligated Funds Report"),
)
IUP = "https://www.iup.edu/trustees/"
KFF = "https://kffhealthnews.org/rural-health/tracking-state-rural-health-transformation-plans/"
PENNWATCH = "https://www.pennwatch.pa.gov/Spending/PaymentAgencyAppropriation"
MEADVILLE = "https://www.mmchs.org/news/"
CHART = "https://datawrapper.dwcdn.net/ZMuS2/"
PLANS = "https://apps.health.pa.gov/facbuilding/default.aspx"
SURVEYS = (
    "https://sais.health.pa.gov/commonpoc/content/publiccommonpoc/"
    "QAsurvey.asp?COUNTY=&FACID=197101&NAME=MEADVILLE+MEDICAL+CENTER&PAGE=1&SurveyType=L"
)
LIMIT = 25 * 1024 * 1024
REPORT_PATTERN = r"quarterly (?:report|filing)|quarterly.report|obligated.funds|spent.funds|scorecard|rht[^ ]*\.xlsx"
MEDICAID_KEY = "quarterly.cms"
DOCUMENT_KEY = "quarterly.file."
MEDICAID_HOST = "www.medicaid.gov"
MEDICAID_PAYLOAD_LIMIT = 48_000


def digest(content):
    return sha256(content).hexdigest()


def read(url, *, opener=urlopen, data=None, referer=None, document=False):
    headers = {"Accept": "*/*", "User-Agent": "Mozilla/5.0"}
    if referer:
        headers["Referer"] = referer
    with opener(Request(url, data=data, headers=headers), timeout=35) as response:
        content = response.read(LIMIT + 1)
        if not content or len(content) > LIMIT:
            raise ValueError("empty or oversized response")
        if document and not content.startswith((b"%PDF-", b"PK\x03\x04")):
            raise ValueError("response is not the expected PDF or Office document")
        return content


def text(content):
    return content.decode("utf-8-sig", errors="replace")


def visible(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def region(html, element):
    match = re.search(rf"<{element}\b[^>]*>(.*?)</{element}>", html, re.I | re.S)
    if not match:
        raise ValueError(f"missing {element} content")
    return match[1]


def links(html, url, pattern):
    records = set()
    for href, label in re.findall(r"""<a\b[^>]*\bhref=["']([^"']+)["'][^>]*>(.*?)</a>""", html, re.I | re.S):
        label = visible(label)
        target = urljoin(url, unescape(href))
        if urlparse(target).scheme == "https" and re.search(pattern, f"{label} {target}", re.I):
            records.add((target, label))
    return sorted(records)


def find_meadville_plans(html):
    blocks = re.split(r"<strong\b[^>]*>", html, flags=re.I)
    plans = [visible(block.split("</TABLE></TD></TR></TABLE>", 1)[0]) for block in blocks
             if block.startswith("Meadville Medical Center - Meadville")]
    if not plans or not all("197101-" in plan for plan in plans):
        raise ValueError("Meadville facility records not found")
    return plans


def find_meadville_surveys(html):
    options = [visible(item) for item in re.findall(r"<option\b[^>]*>(.*?)</option>", html, re.I | re.S)]
    entries = [option for option in options if re.search(r"\d{1,2}/\d{1,2}/\d{2,4}", option)]
    if not entries or "Initial Comments:" not in html:
        raise ValueError("facility survey index not found")
    current = visible(html.split("Initial Comments:", 1)[1].split("Plan of Correction:", 1)[0])
    return [f"{len(entries)} dated entries", current[:500], *entries]


def find_payee_rows(html):
    table = re.search(r'<table\b[^>]*\bid="tblPaymentDetails"[^>]*>(.*?)</table>', html, re.I | re.S)
    if not table:
        raise ValueError("PennWATCH payee detail table not returned")
    caption = visible(html[:table.start()])
    if not all(label in caption for label in ("Agency: Human Services", "Appropriation: Rural Health Transformation")):
        raise ValueError("PennWATCH response is outside the expected appropriation")
    columns = [visible(cell) for cell in re.findall(r"<th\b[^>]*>(.*?)</th>", table[1], re.I | re.S)]
    if not {"Payee Name", "Fund Source", "Payment Date", "Amount Paid"} <= set(columns):
        raise ValueError("PennWATCH detail fields changed")
    payee = columns.index("Payee Name")
    fund = columns.index("Fund Source")
    rows = []
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", region(table[1], "tbody"), re.I | re.S):
        cells = [visible(cell) for cell in re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.I | re.S)]
        if len(cells) != len(columns) or cells[fund] != "Federal":
            raise ValueError("PennWATCH detail row has unexpected scope or shape")
        if re.search(r"MEADVILLE MEDICAL CENTER|\bMMCHS\b", cells[payee], re.I):
            targets = [url for url, _ in links(row, PENNWATCH, ".")]
            rows.append(" | ".join(cells + targets))
    return sorted(rows)


def meadville_payee():
    browser = build_opener(HTTPCookieProcessor(CookieJar())).open
    entry = text(read(PENNWATCH, opener=browser))
    token = re.search(r'name="__RequestVerificationToken"[^>]*\bvalue="([^"]+)"', entry)
    if not token:
        raise ValueError("PennWATCH appropriation form not found")
    query = urlencode({"SelectedFiscalYear": "2026-2027", "__RequestVerificationToken": token[1]})
    search = PENNWATCH + "?handler=ExecuteSearch"
    index = text(read(search, opener=browser, data=query.encode(), referer=PENNWATCH))
    rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", index, re.I | re.S)
    if not any(all(term in row for term in ('data-appropriation="Rural Health Transformation"',
                                           'data-fund-source="Federal"', 'data-agency="Human Services"'))
               for row in rows):
        raise ValueError("DHS federal RHT appropriation missing from PennWATCH search")
    detail = PENNWATCH + "?" + urlencode({"handler": "PaymentDetails", "appropriation": "Rural Health Transformation",
                                        "fundSource": "Federal", "agency": "Human Services"})
    return detail, find_payee_rows(text(read(detail, opener=browser, referer=search)))


def pennsylvania_reports(chart_home):
    if chart_home.rstrip("/") not in text(read(KFF)):
        raise ValueError("KFF tracker no longer links the monitored table")
    versions = set(re.findall(r"ZMuS2/(\d+)/", text(read(chart_home))))
    if len(versions) != 1:
        raise ValueError("KFF tracker edition could not be identified")
    version, = versions
    url = f"{chart_home}{version}/dataset.csv"
    rows = csv.DictReader(io.StringIO(text(read(url))))
    states = [row for row in rows if row.get("Abbrv") == "PA"]
    if len(states) != 1:
        raise ValueError("expected one Pennsylvania tracker row")
    row, = states
    report_links = set()
    for field, value in row.items():
        if not value or not re.search(r"annual|quarter|outlay|spent|disburs|financial", field, re.I):
            continue
        report_links.update((target, label) for target, label in links(value, KFF, "."))
        if value.startswith("https://") and not any(ch.isspace() for ch in value):
            report_links.add((value, field))
    if not report_links:
        raise ValueError("Pennsylvania report links missing from KFF tracker")
    return url, sorted(report_links)


class Watch:
    def __init__(self):
        self.observations = {}

    def record(self, key, url, collect):
        try:
            url, signals = collect(url)
            completed_at = datetime.now(timezone.utc)
            if completed_at > CUTOFF:
                raise ValueError("retrieval finished after the January evidence cutoff")
            self.observations[key] = {"url": url, "checked_at": completed_at.isoformat(timespec="seconds"),
                                      "signals": signals}
            return signals
        except (URLError, TimeoutError, OSError, ValueError) as exc:
            error = f"HTTP {exc.code}" if isinstance(exc, HTTPError) else str(exc)
            self.observations[key] = {"url": url, "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                      "error": error}
            return []

    def page(self, key, url, pattern, marker, element="main", *, heading=False):
        def collect(address):
            html = text(read(address))
            contents = region(html, element)
            if not re.search(marker, visible(contents), re.I):
                raise ValueError("expected source content absent")
            found = links(contents, address, pattern)
            if heading:
                found.insert(0, (address, visible(region(contents, "h1"))))
            return address, found

        return self.record(key, url, collect)

    def documents(self, key, records, hosts):
        urls = {url for url, _ in records if urlparse(url).hostname in hosts
                and urlparse(url).path.lower().endswith((".pdf", ".xlsx", ".docx"))}
        for url in sorted(urls):
            self.record(f"{key}.file.{url}", url, lambda address: (
                address, [digest(read(address, document=True))]
            ))


def collect_medicaid():
    watch = Watch()
    urls = watch.page(MEDICAID_KEY, CMS, REPORT_PATTERN, r"rural health transformation")
    watch.documents("quarterly", urls + list(CMS_FILES), {MEDICAID_HOST})
    return watch.observations


def read_medicaid_bundle(payload):
    """Validate BuilderBob's capture before applying it to the shared watch state."""
    if len(payload.encode()) > MEDICAID_PAYLOAD_LIMIT:
        raise ValueError("Medicaid capture exceeds the workflow input limit")
    bundle = json.loads(payload)
    if not isinstance(bundle, dict) or not isinstance(bundle.get("observations"), dict):
        raise ValueError("Medicaid capture is missing its observation mapping")
    observations = bundle["observations"]
    if bundle.get("collector") != "BuilderBob" or not observations:
        raise ValueError("expected a BuilderBob Medicaid capture")
    index = observations.get(MEDICAID_KEY, {})
    if not isinstance(index, dict) or not isinstance(index.get("signals", []), list):
        raise ValueError("invalid Medicaid index observation")
    allowed_urls = {url for url, _ in CMS_FILES}
    for link in index.get("signals", []):
        if (not isinstance(link, list) or len(link) != 2 or not all(isinstance(x, str) for x in link)
                or urlparse(link[0]).scheme != "https"):
            raise ValueError("invalid Medicaid index link")
        if urlparse(link[0]).netloc == MEDICAID_HOST:
            allowed_urls.add(link[0])

    valid = {}
    for key, record in observations.items():
        if not isinstance(record, dict) or not isinstance(record.get("url"), str):
            raise ValueError("invalid Medicaid observation")
        url = record["url"]
        if key == MEDICAID_KEY:
            if url != CMS:
                raise ValueError("unexpected Medicaid index URL")
        elif key != DOCUMENT_KEY + url or url not in allowed_urls:
            raise ValueError("unexpected Medicaid document")
        if record.keys() not in ({"url", "checked_at", "signals"}, {"url", "checked_at", "error"}):
            raise ValueError("invalid Medicaid observation fields")
        if not isinstance(record["checked_at"], str):
            raise ValueError("invalid Medicaid capture timestamp")
        checked_at = datetime.fromisoformat(record["checked_at"])
        if checked_at.tzinfo is None or checked_at > datetime.now(timezone.utc):
            raise ValueError("invalid Medicaid capture timestamp")
        if checked_at > CUTOFF:
            continue
        if "error" in record and not isinstance(record["error"], str):
            raise ValueError("invalid Medicaid access error")
        if "signals" in record and key != MEDICAID_KEY:
            signals = record["signals"]
            if (not isinstance(signals, list) or len(signals) != 1 or not isinstance(signals[0], str)
                    or not re.fullmatch(r"[0-9a-f]{64}", signals[0])):
                raise ValueError("invalid Medicaid document hash")
        valid[key] = {**record, "checked_at": checked_at.astimezone(timezone.utc).isoformat(timespec="seconds"),
                      "collector": "BuilderBob"}
    return valid


def collect_sources():
    watch = Watch()
    watch.record("meadville.pennwatch", PENNWATCH, lambda _: meadville_payee())
    watch.record("meadville.approved-plans", PLANS, lambda u: (u, find_meadville_plans(text(read(u)))))
    watch.record("meadville.facility-surveys", SURVEYS, lambda u: (u, find_meadville_surveys(text(read(u)))))
    watch.page("meadville.hospital-news", MEADVILLE,
               r"ahu[- ]?18|air.handl|crane|rural.health.transformation|hvac", r"news", element="body")
    meadville_register = DHS + "/rural-health-eligible-projects"

    def award(address):
        html = text(read(address))
        rows = [visible(row) for row in re.findall(r"<tr\b[^>]*>.*?</tr>", html, re.I | re.S)]
        matches = [row for row in rows if "Meadville Medical Center" in row]
        if not matches:
            raise ValueError("Meadville not found in the DHS award register")
        return address, matches

    watch.record("meadville.dhs-register", meadville_register, award)
    iup_pattern = r"2026[-/]12[-/]10|(?:december|dec)[.\s-]+10[\s,-]+2026|finance|audit|osteopathic|4100102730"
    iup_docs = []
    for key, tail in (("agenda", "public-meeting/index.html"), ("minutes", "minutes/index.html"),
                      ("schedule", "index.html")):
        iup_docs.extend(watch.page(f"iup.{key}", IUP + tail, iup_pattern, r"trustees|meeting minutes",
                                  heading=key == "agenda"))
    for address, _ in sorted(set(iup_docs)):
        if (urlparse(address).hostname == "www.iup.edu" and
                re.search(r"public-meeting/december-10[^/]*\.html$", address, re.I)):
            iup_docs.extend(watch.page(f"iup.packet.{address}", address, iup_pattern, r"trustees"))
    watch.documents("iup", iup_docs, {"www.iup.edu"})

    dhs_docs = watch.page("quarterly.dhs", DHS, REPORT_PATTERN, r"rural health")
    cms_docs = watch.page("quarterly.cms-fact-sheet", CMS_FACT_SHEET, REPORT_PATTERN,
                          r"rural health transformation")
    dhs_docs += watch.page("quarterly.dhs-news", "https://www.pa.gov/agencies/dhs/newsroom",
                           r"rural.health.transformation|rhtp|obligated.funds|spent.funds",
                           r"newsroom|news")
    watch.page("quarterly.kff-news", KFF, REPORT_PATTERN, r"rural health transformation")
    report_links = watch.record("quarterly.kff-pa", CHART, pennsylvania_reports)
    watch.documents("quarterly", dhs_docs + cms_docs + report_links,
                    {"www.pa.gov", "www.cms.gov", "kffhealthnews.org"})
    return watch.observations


def compare(observations, previous):
    """Carry forward the last successful fingerprint across access failures."""
    state = previous.copy()
    results = []
    for key, record in observations.items():
        before = previous.get(key, {})
        checked_at = record.get("checked_at")
        if checked_at and before.get("checked_at", "") >= checked_at:
            results.append({"source": key, "result": "Already captured", **record})
            continue
        if "error" in record:
            reason = "Unavailable" if before.get("error") != record["error"] else "Still unavailable"
            current = {**before, "error": record["error"]}
        else:
            fingerprint = digest(json.dumps(record["signals"], sort_keys=True).encode())
            reason = "Changed" if before.get("fingerprint") else "First capture"
            if before.get("fingerprint") == fingerprint:
                reason = "Access restored" if "error" in before else "Unchanged"
            current = {"fingerprint": fingerprint}
        if checked_at:
            current["checked_at"] = checked_at
        state[key] = current
        results.append({"source": key, "result": reason, **record})
    return results, state


def markdown(results):
    lines = ["# Pennsylvania January public evidence watch", "",
             f"Runbook evidence cutoff is {CUTOFF:%B %d, %Y at %I:%M %p %Z}.",
             "Changes and first captures are leads for manual review. Source checks do not score projects.", ""]
    for item in results:
        key = escape(item["source"].split(".file.", 1)[0])
        url = escape(item["url"], quote=True)
        collector = escape(item.get("collector", "GitHub Actions"))
        lines.append(f'- **{item["result"]}** <a href="{url}">{key}</a> ({collector}, {item["checked_at"]})')
        if "error" in item:
            lines.append(f'  - Access or parsing: <code>{escape(item["error"])}</code>')
        elif item["result"] in {"Changed", "First capture"}:
            for value in item["signals"][:8]:
                detail = " | ".join(value) if isinstance(value, (tuple, list)) else value
                lines.append(f"  - <code>{escape(detail[:320])}</code>")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    event_input = parser.add_mutually_exclusive_group()
    event_input.add_argument("--event", type=Path)
    event_input.add_argument("--medicaid-capture", type=Path)
    args = parser.parse_args()
    payload = None
    if args.event:
        event = json.loads(args.event.read_text(encoding="utf-8"))
        payload = (event.get("inputs") or {}).get("medicaid_capture") or None
    if args.medicaid_capture:
        payload = args.medicaid_capture.read_text(encoding="utf-8")
    if not payload and datetime.now(EASTERN) > CUTOFF:
        print(f"January monitoring window closed at {CUTOFF.isoformat()}.")
        return 0
    previous = {}
    if args.previous and args.previous.is_file():
        previous = json.loads(args.previous.read_text(encoding="utf-8"))
    observations = read_medicaid_bundle(payload) if payload else collect_sources()
    results, state = compare(observations, previous)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in (("observations.json", results), ("state.json", state)):
        (args.output / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    (args.output / "summary.md").write_text(markdown(results), encoding="utf-8")
    changes = sum(item["result"] in {"Changed", "First capture"} for item in results)
    access = sum(item["result"] == "Unavailable" for item in results)
    print(f"{changes} source updates or first captures, {access} new access or parsing gaps.")
    return 2 if changes or access else 0


if __name__ == "__main__":
    raise SystemExit(main())
