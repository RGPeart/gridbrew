"""Download hourly US generation by fuel type from the EIA API v2.

Needs a free API key (register at https://www.eia.gov/opendata/register.php)
in the EIA_API_KEY environment variable (see .env.example).
Route: /v2/electricity/rto/fuel-type-data (hourly, UTC). Max 5,000 rows per
request, so we page with offset/length. Data is public domain; attribution:
"Source: U.S. Energy Information Administration".

Output: data/raw/us_gen_mix/<respondent>_<start>.ndjson, one row per hour per fuel.

Usage: python -m producers.eia --days 90 --respondent NYIS
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from producers.polite_http import get_json

URL = "https://api.eia.gov/v2/electricity/rto/fuel-type-data/data/"
PAGE_SIZE = 5000


def parse_fuel_type(payload, fetched_at):
    """Flatten an EIA fuel-type-data response into one dict per hour per fuel."""
    rows = []
    for item in payload.get("response", {}).get("data", []):
        value = item.get("value")
        rows.append(
            {
                "period": item["period"],  # e.g. "2026-09-01T05" (UTC hour start)
                "respondent": item["respondent"],
                "fueltype": item["fueltype"],
                "type_name": item.get("type-name"),
                "value_mwh": float(value) if value not in (None, "") else None,
                "fetched_at": fetched_at,
            }
        )
    return rows


def total_rows(payload):
    return int(payload.get("response", {}).get("total", 0))


def build_params(api_key, respondent, start, end, offset):
    return {
        "api_key": api_key,
        "frequency": "hourly",
        "data[0]": "value",
        "facets[respondent][]": respondent,
        "start": start.strftime("%Y-%m-%dT%H"),
        "end": end.strftime("%Y-%m-%dT%H"),
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "offset": offset,
        "length": PAGE_SIZE,
    }


def download(days, respondent, out_dir, api_key):
    end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = end - timedelta(days=days)
    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows, offset = [], 0
    while True:
        payload = get_json(URL, params=build_params(api_key, respondent, start, end, offset))
        page = parse_fuel_type(payload, fetched_at)
        rows.extend(page)
        offset += PAGE_SIZE
        print(f"{respondent} offset {offset - PAGE_SIZE}: {len(page)} rows")
        if not page or offset >= total_rows(payload):
            break
    path = out_dir / "us_gen_mix" / f"{respondent}_{start:%Y-%m-%d}.ndjson"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    print(f"wrote {len(rows)} rows to {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--respondent", default="NYIS", help="balancing authority, e.g. NYIS")
    parser.add_argument("--out", type=Path, default=Path("data/raw"))
    args = parser.parse_args()
    api_key = os.environ.get("EIA_API_KEY")
    if not api_key:
        sys.exit("EIA_API_KEY is not set; register for a free key and put it in .env")
    download(args.days, args.respondent, args.out, api_key)


if __name__ == "__main__":
    main()
