# GridBrew

[![ci](https://github.com/RGPeart/gridbrew/actions/workflows/ci.yml/badge.svg)](https://github.com/RGPeart/gridbrew/actions/workflows/ci.yml)

**When is the cleanest hour to run an espresso machine, in London vs New York?**

GridBrew pulls Great Britain's half-hourly grid carbon intensity and US hourly
generation mix, models them with dbt on DuckDB, and finds the lowest-carbon
windows to run power-hungry kit.

**Stack:** Python download scripts, dbt-core + dbt-duckdb (staging views, mart
tables, generic and singular tests, source freshness, docs), pytest, GitHub
Actions CI that lints, tests and builds the dbt project on a committed sample.

> Status: Milestone 1 (offline dbt core) in progress. Streaming (Kafka), Spark
> and Airflow come in later milestones. Headline numbers will go here once
> `cleanest_windows` is done.

## Run it (Milestone 1, no Docker)

```bash
make setup           # venv + pinned deps (Python 3.10+)
make download-neso   # ~90 days of GB data into data/raw/ (no key)
make test            # pytest for the download parsing
make build           # dbt build (skips unfinished `stub` models)
make docs-serve      # dbt docs at http://localhost:8080
```

US data needs a free EIA key: copy `.env.example` to `.env`, set `EIA_API_KEY`,
then `make download-eia`. `make build-fixtures` runs dbt on the small committed
sample in `data/fixtures/` without downloading anything.

## Layout

```
producers/   download scripts (neso.py, eia.py) + tests/
dbt/         dbt project: models/staging, models/marts, macros (generic tests), tests
data/        raw/ (downloads, gitignored), fixtures/ (small committed sample)
LEARNING.md  guided exercises
```

## Data sources and attribution

- GB: [NESO Carbon Intensity API](https://carbonintensity.org.uk/), CC BY 4.0.
- US: Source: U.S. Energy Information Administration (EIA API v2), public domain.
