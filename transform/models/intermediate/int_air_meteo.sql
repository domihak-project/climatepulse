select
    zone_id,
    ts_utc,
    m.temperature_2m,
    m.relative_humidity_2m,
    m.wind_speed_10m,
    m.precipitation,
    a.pm10,
    a.pm2_5,
    a.nitrogen_dioxide,
    a.ozone,
    a.sulphur_dioxide,
    a.modele
from {{ ref('stg_meteo') }} as m
full outer join {{ ref('stg_air') }} as a
    using (zone_id, ts_utc)