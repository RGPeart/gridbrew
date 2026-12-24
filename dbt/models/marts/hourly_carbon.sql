-- TEMPLATE (fully built). A mart answers a question; this one is the hourly
-- carbon series every later model (cleanest_windows, shot_carbon_estimate)
-- builds on. Output: one row per region per UTC hour.
--
-- Exercise 5 extends this with US regions (union a second CTE in `hourly`).

with half_hours as (

    select * from {{ ref('stg_gb_intensity') }}

),

hourly as (

    select
        region,
        date_trunc('hour', period_start_utc)                     as hour_start_utc,
        -- Prefer the measured value; fall back to the forecast when it is missing.
        avg(coalesce(intensity_actual_g_per_kwh,
                     intensity_forecast_g_per_kwh))              as intensity_g_per_kwh,
        avg(intensity_forecast_g_per_kwh)                        as intensity_forecast_g_per_kwh,
        count(*)                                                 as half_hours_in_hour,
        count(intensity_actual_g_per_kwh) = count(*)             as is_fully_measured
    from half_hours
    group by 1, 2

),

final as (

    select
        region,
        hour_start_utc,
        hour_start_utc + interval 1 hour                         as hour_end_utc,
        -- Local clock time, so "cleanest hour" means something to a person in London.
        -- timezone('UTC', ts) reads the naive timestamp as UTC (not your laptop's zone).
        timezone('Europe/London', timezone('UTC', hour_start_utc)) as hour_start_local,
        round(intensity_g_per_kwh, 1)                            as intensity_g_per_kwh,
        round(intensity_forecast_g_per_kwh, 1)                   as intensity_forecast_g_per_kwh,
        half_hours_in_hour,
        is_fully_measured
    from hourly

)

select * from final
