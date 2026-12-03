"""Capture public Medicaid.gov observations on BuilderBob and optionally submit them."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

from watch_pa_rht_january import CUTOFF, collect_medicaid, read_medicaid_bundle


REPO = "Open-Source-Research-Initiative/acquiring-public-data-for-us-health-systems-research"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    instant = datetime.now(timezone.utc)
    if instant > CUTOFF:
        print("The January capture window is closed.")
        return
    args.output.mkdir(mode=0o700, parents=True, exist_ok=True)
    destination = args.output / f"{instant:%Y%m%dT%H%M%S%fZ}.json"
    observations = collect_medicaid()
    payload = json.dumps({"collector": "BuilderBob", "observations": observations}, ensure_ascii=False)
    in_window = read_medicaid_bundle(payload)
    with destination.open("x", encoding="utf-8") as output:
        output.write(payload + "\n")
    print(f"Saved {len(in_window)} in-window Medicaid.gov observations to {destination}", flush=True)
    if args.publish and in_window:
        subprocess.run(
            ["gh", "workflow", "run", "pa-rht-january-watch.yml", "--repo", REPO, "--ref", "main", "--json"],
            input=json.dumps({"medicaid_capture": payload}), text=True, check=True, timeout=60,
        )


if __name__ == "__main__":
    main()
