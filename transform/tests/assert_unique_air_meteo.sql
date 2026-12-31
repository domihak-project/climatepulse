select zone_id, ts_utc
from {{ ref('int_air_meteo') }}
group by zone_id, ts_utc
having count(*) > 1
