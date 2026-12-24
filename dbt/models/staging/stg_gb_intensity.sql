-- TEMPLATE (fully built). Copy this shape for the other staging models.
-- Staging = one model per source table: rename, cast, de-duplicate. No joins,
-- no business logic. Output: one row per GB half-hour.

with source as (

    select * from {{ source('neso', 'gb_intensity') }}

),

renamed as (

    select
        'GB'                                         as region,
        -- '2026-12-01T00:00Z' -> timestamp (UTC, stored without a time zone)
        strptime(period_from, '%Y-%m-%dT%H:%MZ')     as period_start_utc,
        strptime(period_to, '%Y-%m-%dT%H:%MZ')       as period_end_utc,
        cast(forecast as integer)                    as intensity_forecast_g_per_kwh,
        cast(actual as integer)                      as intensity_actual_g_per_kwh,
        intensity_index,
        cast(fetched_at as timestamp)                as fetched_at_utc

    from source

),

deduplicated as (

    -- Download chunks overlap by one half-hour; keep the most recent fetch.
    select *
    from renamed
    qualify row_number() over (
        partition by period_start_utc
        order by fetched_at_utc desc
    ) = 1

)

select * from deduplicated
