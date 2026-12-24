{% docs __overview__ %}
# GridBrew

**Question:** when is the cleanest hour to run power-hungry kit (an espresso
machine, an EV charger) in London vs New York?

Data: NESO Carbon Intensity API (GB, half-hourly, CC BY 4.0) and EIA API v2
(US, hourly; "Source: U.S. Energy Information Administration").

Layers: `staging` (one model per source table: rename, cast, de-duplicate) ->
`marts` (models that answer questions). Models tagged `stub` are unfinished
and excluded from the default build.
{% enddocs %}

{% docs intensity_g_per_kwh %}
Grid carbon intensity in grams of CO2 per kilowatt-hour of electricity
consumed. Lower is cleaner. In the first 90-day download (Sep-Dec 2026),
GB hourly values ran from 28 to 278.
{% enddocs %}
