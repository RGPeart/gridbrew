-- Singular test: each half-hour's fuel shares should add up to about 100%.
-- Returns the bad half-hours (a passing test returns no rows).
-- NESO rounds each share to 0.1, so allow +/- 1.

select
    period_start_utc,
    sum(generation_pct) as total_pct
from {{ ref('stg_gb_generation') }}
group by period_start_utc
having abs(sum(generation_pct) - 100) > 1
