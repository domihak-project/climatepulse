select zone_id, ts_utc
from {{ ref('stg_meteo') }}
group by zone_id, ts_utc
having count(*) > 1