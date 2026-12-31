select zone_id, name as zone_name, insee, latitude, longitude
from {{ source('raw', 'zones') }}