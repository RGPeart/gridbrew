import itertools
import json
from datetime import datetime, timezone
from pathlib import Path

from producers import eia, neso

FIXTURES = Path(__file__).parent / "fixtures"
FETCHED_AT = "2026-12-05T10:00:00Z"


def load(name):
    return json.loads((FIXTURES / name).read_text())


def test_parse_intensity_flattens_each_half_hour():
    rows = neso.parse_intensity(load("neso_intensity.json"), FETCHED_AT)
    # The API returns the half-hour before `from` too: 00:00-01:00 gives 3 rows.
    assert len(rows) == 3
    assert rows[0]["period_from"] == "2026-11-30T23:30Z"
    assert set(rows[0]) == {
        "period_from", "period_to", "forecast", "actual", "intensity_index", "fetched_at",
    }
    assert all(r["intensity_index"] in {"very low", "low", "moderate", "high", "very high"} for r in rows)
    assert all(r["fetched_at"] == FETCHED_AT for r in rows)


def test_parse_intensity_tolerates_missing_actual():
    payload = {"data": [{"from": "a", "to": "b", "intensity": {"forecast": 100, "actual": None, "index": "low"}}]}
    assert neso.parse_intensity(payload, FETCHED_AT)[0]["actual"] is None


def test_parse_generation_one_row_per_fuel_and_shares_sum_to_100():
    rows = neso.parse_generation(load("neso_generation.json"), FETCHED_AT)
    periods = {r["period_from"] for r in rows}
    assert len(rows) == 9 * len(periods)  # nine fuels per half-hour
    for p in periods:
        total = sum(r["perc"] for r in rows if r["period_from"] == p)
        assert abs(total - 100) < 1.0


def test_chunks_cover_range_without_gaps():
    start = datetime(2026, 9, 1, tzinfo=timezone.utc)
    end = datetime(2026, 11, 30, tzinfo=timezone.utc)
    parts = list(neso.chunks(start, end))
    assert parts[0][0] == start and parts[-1][1] == end
    assert all(a[1] == b[0] for a, b in itertools.pairwise(parts))
    assert all((e - s).days <= 31 for s, e in parts)  # API limit


def test_parse_eia_casts_values_and_keeps_nulls():
    payload = load("eia_fuel_type.json")
    rows = eia.parse_fuel_type(payload, FETCHED_AT)
    assert [r["value_mwh"] for r in rows] == [8123.0, 3311.0, None]
    assert rows[0]["period"] == "2026-12-01T00"
    assert eia.total_rows(payload) == 3


def test_eia_params_page_and_filter():
    s = datetime(2026, 9, 1, tzinfo=timezone.utc)
    p = eia.build_params("KEY", "NYIS", s, s, 5000)
    assert p["facets[respondent][]"] == "NYIS"
    assert p["start"] == "2026-09-01T00"
    assert p["offset"] == 5000 and p["length"] == eia.PAGE_SIZE
