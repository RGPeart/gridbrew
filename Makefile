PY      := .venv/bin/python
DBT     := DBT_PROFILES_DIR=. ../.venv/bin/dbt
DAYS    ?= 90

# Load EIA_API_KEY etc. from .env if it exists.
ifneq (,$(wildcard .env))
include .env
export
endif

.PHONY: setup download download-neso download-eia test build build-fixtures stubs docs docs-serve freshness clean

setup:            ## create the venv and install pinned dependencies
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt

download: download-neso download-eia

download-neso:    ## ~90 days of GB intensity + generation mix (no key, ~14 calls)
	$(PY) -m producers.neso --days $(DAYS)

download-eia:     ## US hourly generation by fuel (needs EIA_API_KEY in .env)
	$(PY) -m producers.eia --days $(DAYS) --respondent NYIS

test:             ## pytest for the download parsing
	$(PY) -m pytest -q

build:            ## dbt build, default selector (skips models tagged stub)
	cd dbt && $(DBT) build

build-fixtures:   ## dbt build on the small committed sample (no download needed)
	cd dbt && GRIDBREW_DUCKDB_PATH=../data/fixtures.duckdb $(DBT) build --vars '{raw_path: ../data/fixtures}'

stubs:            ## build only the unfinished stubs: their tests fail until done
	cd dbt && $(DBT) build --selector stubs

freshness:        ## dbt source freshness (expect warnings on a one-off download)
	cd dbt && $(DBT) source freshness --select "source:*"

docs:             ## generate the dbt docs site into dbt/target
	cd dbt && $(DBT) docs generate

docs-serve: docs  ## open the docs at http://localhost:8080
	cd dbt && $(DBT) docs serve --port 8080

clean:
	cd dbt && $(DBT) clean
	rm -f data/*.duckdb data/*.duckdb.wal
