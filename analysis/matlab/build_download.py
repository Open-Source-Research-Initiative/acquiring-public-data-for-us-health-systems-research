"""Build a portable MATLAB input package from one committed study revision."""
import argparse
import csv
import hashlib
import io
import json
import posixpath
import re
import subprocess
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

REPOSITORY = Path(__file__).resolve().parents[2]
REPOSITORY_URL = "https://github.com/Open-Source-Research-Initiative/acquiring-public-data-for-us-health-systems-research"
PACKAGE = "pa-rht-2026-12-02"
INPUTS = "analysis/matlab/inputs.csv"
DOCUMENTS = {
    "LICENSE.md", "LICENSES/MIT.txt", "LICENSES/CC-BY-4.0.txt",
    "research/pa-rht/README.md", "research/pa-rht/protocol.md",
    "research/pa-rht/literature-and-methods.md", "research/pa-rht/comparison-form.md",
    "research/pa-rht/reporting-evidence.md", "research/pa-rht/cameron.md",
    "research/pa-rht/annual-report-source.json", "research/pa-rht/development-cases.csv",
    "research/pa-rht/calibration.md", "research/pa-rht/records-to-search.md", "references/pa-rht.bib",
}
SUPPORT = {
    INPUTS, "analysis/matlab/loadPaRht.m", "data/pa-rht/README.md",
    "data/pa-rht/frame/README.md", "data/pa-rht/frame/register-source.json",
    "data/pa-rht/issuer/README.md", "data/pa-rht/reports/README.md",
    "data/pa-rht/federal/README.md", "data/pa-rht/federal/source.json",
    "data/pa-rht/frame/announcement-sources.csv", "data/pa-rht/frame/nachc-crosswalk.csv",
    "data/pa-rht/frame/work-labels.csv", "data/pa-rht/frame/extract_frame.py",
    "data/pa-rht/frame/compare_report_authority.py", "data/pa-rht/issuer/sources.csv",
    "data/pa-rht/issuer/extract_controls.py", "data/pa-rht/issuer/extract_payees.py",
    "data/pa-rht/issuer/pennwatch-category.md", "data/pa-rht/issuer/pennwatch-category.py",
    "data/pa-rht/issuer/pennwatch-category-source.json", "data/pa-rht/issuer/payee-candidates.py",
    "data/pa-rht/issuer/payee-candidates.md", "data/pa-rht/issuer/recipient-checks.md",
    "data/pa-rht/reports/sources.csv", "data/pa-rht/reports/extract_report.py", "data/pa-rht/federal/extract.py",
    "research/related-work/2026-12-02/pa-gap-europepmc-queries.json",
    "research/related-work/2026-12-02/pa-gap-openalex-queries.json",
    "research/related-work/2026-12-02/pa-gap-pubmed-queries.json",
    "research/related-work/2026-12-02/pa-gap-scholarly-screen.tsv",
}


def git(*args):
    return subprocess.check_output(["git", "-C", str(REPOSITORY), *args])


def resolve_markdown(data, path, files, revision):
    # The focused archive omits the old feasibility study. Link its records to
    # the same source revision so citations remain usable in the extracted zip.
    def rewrite(match):
        target = match.group(1)
        if target.startswith(("#", "/")) or ":" in target:
            return match.group(0)
        target_path, marker, anchor = target.partition("#")
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), target_path))
        if resolved in files or any(name.startswith(resolved.rstrip("/") + "/") for name in files):
            return match.group(0)
        return "](" + REPOSITORY_URL + "/blob/" + revision + "/" + resolved + marker + anchor + ")"

    return re.sub(r"\]\(([^()\s]+)\)", rewrite, data.decode("utf-8")).encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--ref", default="HEAD")
    args = parser.parse_args()
    revision = git("rev-parse", "--verify", args.ref + "^{commit}").decode().strip()
    paths = set(git("ls-tree", "-r", "--name-only", "-z", revision).decode().split("\0"))
    manifest = list(csv.DictReader(io.StringIO(git("show", revision + ":" + INPUTS).decode())))
    tables = set()
    names = set()
    for row in manifest:
        path = PurePosixPath(row["relative_csv"])
        name = row["matlab_table"]
        if path.is_absolute() or ".." in path.parts or path.suffix != ".csv" or not name:
            raise ValueError(f"Invalid manifest entry: {name}, {path}")
        if path in tables or name in names:
            raise ValueError(f"Duplicate table or file: {name}, {path}")
        tables.add(path)
        names.add(name)
    required_tables = {"projects", "annualCrosswalk", "useOfFunds", "payeeCandidates", "categoryPayees", "nachcCrosswalk"}
    if required_tables - names:
        raise ValueError("Missing tables required by loadPaRht: " + ", ".join(sorted(required_tables - names)))
    selected = SUPPORT | DOCUMENTS | {"data/pa-rht/" + str(path) for path in tables}
    selected |= paths & {"analysis/matlab/readPaRhtCsv.m"}
    if selected - paths:
        raise SystemExit("Missing committed package inputs: " + ", ".join(sorted(selected - paths)))
    guidance = f"""# Pennsylvania Rural Health Transformation data for MATLAB

Collection edition December 2, 2026. Extract the entire ZIP, open the extracted folder in MATLAB and run

```matlab
addpath(fullfile(pwd, 'analysis', 'matlab'))
data = loadPaRht();
disp(data.inventory)
```

The [data guide](data/pa-rht/README.md) lists the source tables, their units, time periods and limitations. The [study protocol](research/pa-rht/protocol.md) defines when evidence supports a payment for named work. This public package contains derived data. The separate local source archive retains original documents. Source locators in the guides allow an analyst to obtain them independently. The import checks prepare the December snapshot. The statewide payment count and dollar reconciliation require subsequent source linkage and adjudication.

[Source revision]({REPOSITORY_URL}/tree/{revision}) · [Collection issues]({REPOSITORY_URL}/issues) · [Source and code terms](LICENSE.md)
"""
    archive = {"README.md": guidance.encode("utf-8")}
    for path in sorted(selected):
        content = git("show", revision + ":" + path)
        archive[path] = resolve_markdown(content, path, selected, revision) if path.endswith(".md") else content

    checksums = {path: hashlib.sha256(body).hexdigest() for path, body in sorted(archive.items())}
    archive["MANIFEST.json"] = (json.dumps({"source_commit": revision, "sha256": checksums}, indent=2) + "\n").encode()
    args.destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.destination, "w") as output:
        for path, content in sorted(archive.items()):
            info = ZipInfo(PACKAGE + "/" + path, date_time=(2026, 12, 2, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            output.writestr(info, content)
    print(f"{len(archive)} files, source revision {revision}, {args.destination}")


if __name__ == "__main__":
    main()
