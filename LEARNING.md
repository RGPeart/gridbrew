# Learning GridBrew: guided exercises (Milestone 1)

Two models are fully built as templates; the rest are stubs for you. Each stub
already has its tests, so dbt tells you when you are right.

| Built (read these first) | Stubs (yours) |
|---|---|
| `dbt/models/staging/stg_gb_intensity.sql` | `dbt/models/staging/stg_gb_generation.sql` |
| `dbt/models/marts/hourly_carbon.sql` | `dbt/models/marts/cleanest_windows.sql` |
| `dbt/macros/generic_tests.sql` | `dbt/models/staging/stg_us_gen_mix.sql` (needs EIA key) |

**How stubs work.** A stub has `{{ config(tags=['stub']) }}` at the top and
returns zero rows with the right columns. `make build` uses the default
selector in `dbt/selectors.yml`, which skips anything tagged `stub`, so it
stays green. `make stubs` builds only the stubs: their `not_empty` test fails
until you write them. When one passes, delete its `config(tags=['stub'])` line
and it joins the normal build.

## Run it on your M1 MacBook (8 GB)

No Docker needed for Milestone 1. Everything uses well under 1 GB of RAM.

```bash
xcode-select --install                 # once, if `make` or `git` is missing
brew install python@3.12               # or use the macOS python3 if it is 3.10+
cd gridbrew
make setup                             # creates .venv, installs pinned deps
make download-neso                     # needs internet once (~15 s); then offline is fine
make test && make build                # both should be green
make docs-serve                        # Ctrl+C to stop
```

Offline (on a plane): everything except the two `download-*` targets works
from the files in `data/raw/`. Editor: VS Code with the "dbt Power User"
extension is optional but helpful. To poke at the data directly:
`.venv/bin/python -c "import duckdb; print(duckdb.connect('data/gridbrew.duckdb').sql('select * from hourly_carbon limit 5'))"`,
or install the DuckDB CLI (`brew install duckdb`) and run `duckdb data/gridbrew.duckdb`.

## Exercises

### 1. Read the templates and break a test on purpose
- **Goal:** see how sources, staging, marts and tests fit together.
- **Files:** `dbt/models/staging/_sources.yml`, `stg_gb_intensity.sql`, `_staging.yml`, `hourly_carbon.sql`, `_marts.yml`.
- **Hint:** in `_staging.yml`, change the `value_between` max for `intensity_forecast_g_per_kwh` from 1000 to 100, then build. Put it back after.
- **Check:** `make build` shows a FAIL for that test, with the number of bad rows; `make docs-serve` and click the lineage graph (bottom-right button) to see source -> staging -> mart.

### 2. Write `stg_gb_generation`
- **Goal:** your first staging model: one row per half-hour per fuel.
- **File:** `dbt/models/staging/stg_gb_generation.sql` (the TODO header lists the columns).
- **Copy:** `stg_gb_intensity.sql`. Same three CTEs: source -> renamed -> deduplicated.
- **Hint:** the source column `perc` becomes `generation_pct`; dedupe partitions by period **and** fuel.
- **Check:** `cd dbt && DBT_PROFILES_DIR=. ../.venv/bin/dbt build --select stg_gb_generation` is all PASS, including `assert_gb_generation_sums_to_100` (a "singular" test in `dbt/tests/`). Then remove the stub tag.

### 3. Write `cleanest_windows` (the project's answer)
- **Goal:** best 1, 2 and 3 hour windows per region per local day.
- **File:** `dbt/models/marts/cleanest_windows.sql`; hints on window functions are in the header.
- **Copy:** `hourly_carbon.sql` for layout. Use `ref('hourly_carbon')`.
- **Check:** `dbt build --select cleanest_windows` all PASS: 3 rows per day, unique per region/day/window size. Then ask it a question: what local hour do the best 3-hour windows usually start?

### 4. Write `stg_us_gen_mix` (after you have an EIA key)
- **Goal:** stage US hourly generation by fuel for New York (NYIS).
- **Before:** register at https://www.eia.gov/opendata/register.php, put the key in `.env` as `EIA_API_KEY=...`, run `make download-eia`. Then save one real API response over `producers/tests/fixtures/eia_fuel_type.json` (it is hand-written today) and re-run `make test`.
- **File:** `dbt/models/staging/stg_us_gen_mix.sql`. **Copy:** `stg_gb_intensity.sql`.
- **Hint:** EIA's `period` looks like `2026-12-01T05`: `strptime(period, '%Y-%m-%dT%H')`. Add tests to the `us_gen_mix` source in `_sources.yml` the way `gb_intensity` has them.
- **Check:** `dbt build --select stg_us_gen_mix` all PASS.

### 5. Put New York into `hourly_carbon`
- **Goal:** compare London and New York in one table.
- **Problem:** EIA gives MWh by fuel, not gCO2/kWh. You need an emission factor per fuel.
- **Hint:** add a seed `dbt/seeds/emission_factors.csv` (fuel_type, g_co2_per_kwh; cite your source in its yml description), `dbt seed`, then an intermediate model `int_us_hourly_intensity` = sum(mwh * factor) / sum(mwh) per hour. Union it into `hourly_carbon` and give it the right local time zone (America/New_York).
- **Check:** `make build` green; `accepted_values` on `hourly_carbon.region` already allows `US-NYIS`.

### 6. Source freshness
- **Goal:** understand freshness checks before data goes live in Milestone 2.
- **Hint:** `make freshness`. On a one-off download it warns after 12 h and errors after 48 h (set in `_sources.yml`). `eia.us_gen_mix` shows ERROR until you have downloaded EIA data (no files to read). Re-download and run again.
- **Check:** you can explain why M2 will tighten it to warn 2 h / error 6 h.

Done with M1 when: `make build` green with no stubs left, 10+ tests (there are 28 already), docs render, README states the answer with numbers.

## Next: Milestone 2 (Kafka), planned split

Not built yet. Kafka runs on your Mac in Docker (one Compose profile, Docker
Desktop capped at about 5-6 GB); the VPS has no Docker. The plan:
- **I build templates:** one producer (NESO GB intensity -> topic `gb_intensity`, keyed by region + period, retry/backoff) and one consumer (topic -> Parquet, offsets committed after write).
- **You build the second pair:** the EIA producer (`us_gen_mix` topic) and its consumer, copying the templates, plus the dead-letter topic for bad records.
- pytest for parsing reuses the saved API responses in `producers/tests/fixtures/`.
