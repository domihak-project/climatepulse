select zone_id, ts_utc
from {{ ref('stg_air') }}
group by zone_id, ts_utc
having count(*) > 1