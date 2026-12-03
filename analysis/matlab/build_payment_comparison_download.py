"""Package the frozen Pennsylvania comparison and editable follow-up review copies."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_download import DOCUMENTS, INPUTS, REPOSITORY, SUPPORT, git, resolve_markdown

PACKAGE = "pa-rht-payment-comparison-2026-12-03"
SNAPSHOTS = "data/pa-rht/snapshots"
STUDY = "research/pa-rht"
OBSERVATIONS = {
    "january": ("january_2027_as_observed", "2027-01-24", "2027-01-29T17:00:00-05:00"),
    "january-reassessed-in-april": ("january_2027_reassessed_with_april_evidence", "2027-01-24",
                                   "2027-04-16T17:00:00-04:00"),
    "april": ("april_2027_as_observed", "2027-04-11", "2027-04-16T17:00:00-04:00"),
}


def csv_bytes(fields, records=()):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return out.getvalue().encode("utf-8")


def review_copies(archive):
    decisions = csv.DictReader(io.StringIO(
        archive[f"{SNAPSHOTS}/january-2027-decisions.csv"].decode("utf-8")))
    rows = list(decisions)
    assert len(rows) == len({r["project_id"] for r in rows}) == 197
    assert all(r["review_status"] == "not_started" for r in rows)
    fields = decisions.fieldnames + ["matched_scope_id", "matched_report_edition"]
    evidence_fields = next(csv.reader(io.StringIO(
        archive[f"{SNAPSHOTS}/january-2027-evidence.csv"].decode("utf-8"))))
    for name, (observation, financial, evidence) in OBSERVATIONS.items():
        path = f"review-copies/{name}/"
        archive[path + "decisions.csv"] = csv_bytes(fields, [
            dict(r, observation_id=observation, financial_cutoff_date=financial,
                 evidence_cutoff_at=evidence) for r in rows
        ])
        archive[path + "evidence.csv"] = csv_bytes(evidence_fields + ["payment_support"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    revision = git("rev-parse", "HEAD").decode().strip()
    inputs = csv.DictReader((REPOSITORY / INPUTS).read_text().splitlines())
    files = SUPPORT | DOCUMENTS | {f"data/pa-rht/{r['relative_csv']}" for r in inputs}
    files |= {
        "analysis/matlab/README.md", "analysis/matlab/readPaRhtCsv.m",
        "analysis/matlab/comparePaRhtPaymentSources.m", "analysis/matlab/paRhtPeriodRelation.m",
        "analysis/matlab/checkPaRhtPaymentRules.m", "analysis/matlab/testPaRhtPaymentComparison.m",
        "analysis/matlab/runPaRhtPaperReplications.m",
        f"{SNAPSHOTS}/README.md", f"{SNAPSHOTS}/december-2026-scores.csv",
        f"{SNAPSHOTS}/december-2026-score-summary.json",
        f"{SNAPSHOTS}/january-2027-decisions.csv", f"{SNAPSHOTS}/january-2027-evidence.csv",
        f"{STUDY}/december-score-2026-12-03.md", f"{STUDY}/snapshot-runbook.md",
        f"{STUDY}/four-state-payment-audit-2026-12-03.md", f"{STUDY}/payment-rule-stress-test-2026-12-03.md",
        f"{STUDY}/cross-state-payments-2026-12-03.md", f"{STUDY}/cross-state-payment-screen-2026-12-03.csv",
        f"{STUDY}/replication-methods-2026-12-03.md",
    }
    for name in ("state-comparators", "replication", "payment-comparison"):
        for path in (REPOSITORY / "data" / "pa-rht" / name).iterdir():
            if path.is_file() and path.suffix in {".csv", ".md"}:
                files.add(path.relative_to(REPOSITORY).as_posix())
    archive = {
        f: (REPOSITORY / f).read_bytes()
        for f in files
    }
    for f in files:
        if f.endswith(".md"):
            archive[f] = resolve_markdown(archive[f], f, files, revision)
    review_copies(archive)
    archive["README.md"] = b"""# Pennsylvania payment evidence comparison

Extract the ZIP and set the MATLAB Current Folder to the extracted directory.

```matlab
addpath('analysis/matlab')
result = comparePaRhtPaymentSources();
disp(result.byWindow)
disp(result.decemberDiagnostics)
testPaRhtPaymentComparison
```

See the [MATLAB and worksheet instructions](analysis/matlab/README.md), the
[four-state stress test](research/pa-rht/payment-rule-stress-test-2026-12-03.md),
and the unscored worksheet copies under `review-copies`. File hashes are in
[MANIFEST.json](MANIFEST.json).
"""
    archive["MANIFEST.json"] = (json.dumps({
        "base_commit": revision,
        "source": "working tree, plus generated unscored review copies",
        "sha256": {f: hashlib.sha256(content).hexdigest() for f, content in sorted(archive.items())},
    }, indent=2) + "\n").encode()

    args.destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.destination, "w") as out:
        for filename, body in sorted(archive.items()):
            info = ZipInfo(f"{PACKAGE}/{filename}", date_time=(2026, 12, 3, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            out.writestr(info, body)
    print(f"{len(archive)} files, {args.destination}")


if __name__ == "__main__":
    main()
