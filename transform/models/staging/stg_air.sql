select zone_id, ts_utc, pm10, pm2_5, nitrogen_dioxide, ozone, sulphur_dioxide, modele
from {{ source('raw', 'air_horaire') }}