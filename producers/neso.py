"""Download GB carbon intensity and generation mix from the NESO Carbon Intensity API.

API docs: https://carbon-intensity.github.io/api-definitions/ (no key, CC BY 4.0).
The API rejects ranges over 31 days, so we fetch in 14-day chunks. Each response
also includes the half-hour *before* `from`, so chunks overlap by one row; the
dbt staging models de-duplicate on the period start.

Output: newline-delimited JSON (one flat record per line) under data/raw/:
  gb_intensity/<chunk_start>.ndjson   one row per half-hour
  gb_generation/<chunk_start>.ndjson  one row per half-hour per fuel

Usage: python -m producers.neso --days 90
"""

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from producers.polite_http import get_json

BASE_URL = "https://api.carbonintensity.org.uk"
CHUNK_DAYS = 14
API_TIME_FMT = "%Y-%m-%dT%H:%MZ"


def parse_intensity(payload, fetched_at):
    """Flatten an /intensity/{from}/{to} response into one dict per half-hour."""
    rows = []
    for item in payload.get("data", []):
        intensity = item.get("intensity") or {}
        rows.append(
            {
                "period_from": item["from"],
                "period_to": item["to"],
                "forecast": intensity.get("forecast"),
                "actual": intensity.get("actual"),
                "intensity_index": intensity.get("index"),
                "fetched_at": fetched_at,
            }
        )
    return rows


def parse_generation(payload, fetched_at):
    """Flatten a /generation/{from}/{to} response into one dict per half-hour per fuel."""
    rows = []
    for item in payload.get("data", []):
        for mix in item.get("generationmix", []):
            rows.append(
                {
                    "period_from": item["from"],
                    "period_to": item["to"],
                    "fuel": mix["fuel"],
                    "perc": mix["perc"],
                    "fetched_at": fetched_at,
                }
            )
    return rows


def chunks(start, end, days=CHUNK_DAYS):
    """Yield (chunk_start, chunk_end) pairs covering [start, end)."""
    cur = start
    while cur < end:
        nxt = min(cur + timedelta(days=days), end)
        yield cur, nxt
        cur = nxt


def write_ndjson(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")


def download(days, out_dir):
    end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = end - timedelta(days=days)
    for c_start, c_end in chunks(start, end):
        span = f"{c_start.strftime(API_TIME_FMT)}/{c_end.strftime(API_TIME_FMT)}"
        name = f"{c_start:%Y-%m-%d}.ndjson"
        fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        rows = parse_intensity(get_json(f"{BASE_URL}/intensity/{span}"), fetched_at)
        write_ndjson(rows, out_dir / "gb_intensity" / name)
        print(f"intensity  {span}: {len(rows)} rows")

        rows = parse_generation(get_json(f"{BASE_URL}/generation/{span}"), fetched_at)
        write_ndjson(rows, out_dir / "gb_generation" / name)
        print(f"generation {span}: {len(rows)} rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--out", type=Path, default=Path("data/raw"))
    args = parser.parse_args()
    download(args.days, args.out)


if __name__ == "__main__":
    main()
