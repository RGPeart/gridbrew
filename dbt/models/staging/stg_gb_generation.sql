{{ config(tags=['stub']) }}
-- depends_on: {{ source('neso', 'gb_generation') }}

-- =============================================================================
-- TODO (Ryan, exercise 2): STUB. Replace the placeholder select below.
--
-- Should output: one row per GB half-hour per fuel, from source('neso', 'gb_generation').
--
-- Expected columns:
--   region            varchar    always 'GB'
--   period_start_utc  timestamp  parsed from period_from ('2026-12-01T00:00Z')
--   period_end_utc    timestamp  parsed from period_to
--   fuel              varchar    biomass, coal, imports, gas, nuclear, other, hydro, solar, wind
--   generation_pct    double     share of generation, 0-100 (source column: perc)
--   fetched_at_utc    timestamp
--
-- Copy: models/staging/stg_gb_intensity.sql (same CTE shape: source -> renamed
-- -> deduplicated). Hint: the de-duplication key here is period + fuel.
--
-- Check: dbt build --select stg_gb_generation
--   Tests in _staging.yml (and tests/assert_gb_generation_sums_to_100.sql)
--   fail until this is right. When green, delete the config line at the top so
--   the model joins the default build.
-- =============================================================================

select
    cast(null as varchar)   as region,
    cast(null as timestamp) as period_start_utc,
    cast(null as timestamp) as period_end_utc,
    cast(null as varchar)   as fuel,
    cast(null as double)    as generation_pct,
    cast(null as timestamp) as fetched_at_utc
limit 0
