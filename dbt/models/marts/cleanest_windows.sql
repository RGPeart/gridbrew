{{ config(tags=['stub']) }}
-- depends_on: {{ ref('hourly_carbon') }}

-- =============================================================================
-- TODO (Ryan, exercise 3): STUB. The question the project answers:
-- "When is the cleanest time to run an espresso machine?"
--
-- Should output: for each region and each local calendar day, the best
-- (lowest average intensity) contiguous block of 1, 2 and 3 hours.
-- So 3 rows per region per day.
--
-- Expected columns:
--   region                  varchar
--   date_local              date       local calendar day of the window start
--   window_hours            integer    1, 2 or 3
--   window_start_local      timestamp
--   window_end_local        timestamp  window_start_local + window_hours hours
--   avg_intensity_g_per_kwh double     average of hourly_carbon.intensity_g_per_kwh over the block
--
-- Copy: models/marts/hourly_carbon.sql (CTE layout, ref() not source()).
-- Hints:
--   * Rolling average over the next N hours:
--       avg(intensity_g_per_kwh) over (partition by region order by hour_start_utc
--                                      rows between current row and 2 following)
--   * Also count rows in that frame and keep only full windows (count = N),
--     so a window never runs off the end of the data.
--   * Cross join with (values (1), (2), (3)) or write three CTEs and union them.
--   * Pick the best per day with qualify row_number() over (...) = 1.
--
-- Check: dbt build --select cleanest_windows
--   When green, delete the config line at the top.
-- =============================================================================

select
    cast(null as varchar)   as region,
    cast(null as date)      as date_local,
    cast(null as integer)   as window_hours,
    cast(null as timestamp) as window_start_local,
    cast(null as timestamp) as window_end_local,
    cast(null as double)    as avg_intensity_g_per_kwh
limit 0
