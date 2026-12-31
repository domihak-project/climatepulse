select zone_id, ts_utc, temperature_2m, relative_humidity_2m, wind_speed_10m, precipitation
from {{ source('raw', 'meteo_horaire') }}