{{ config(tags=['stub']) }}
-- depends_on: {{ source('eia', 'us_gen_mix') }}

-- =============================================================================
-- TODO (Ryan, exercise 4): STUB. Needs EIA data first (EIA_API_KEY, `make download-eia`).
--
-- Should output: one row per US balancing authority per UTC hour per fuel type,
-- from source('eia', 'us_gen_mix').
--
-- Expected columns:
--   region            varchar    'US-' || respondent, e.g. 'US-NYIS'
--   period_start_utc  timestamp  parsed from period ('2026-12-01T05' = 05:00 UTC)
--   period_end_utc    timestamp  period_start_utc + interval 1 hour
--   fuel_type         varchar    EIA code: COL, NG, NUC, OIL, OTH, SUN, WAT, WND, ...
--   generation_mwh    double     source column value_mwh (can be negative, e.g. pumped storage)
--   fetched_at_utc    timestamp
--
-- Copy: models/staging/stg_gb_intensity.sql. Hints: strptime(period, '%Y-%m-%dT%H');
-- de-duplicate on region + period + fuel type.
--
-- Check: dbt build --select stg_us_gen_mix
--   When green, delete the config line at the top.
-- =============================================================================

select
    cast(null as varchar)   as region,
    cast(null as timestamp) as period_start_utc,
    cast(null as timestamp) as period_end_utc,
    cast(null as varchar)   as fuel_type,
    cast(null as double)    as generation_mwh,
    cast(null as timestamp) as fetched_at_utc
limit 0
