import dlt
import requests
from dlt.sources.helpers import requests as dlt_requests  # integrated retries

# Open-Meteo data 
@dlt.resource(name="meteo_horaire", write_disposition="merge",
              primary_key=("latitude", "longitude", "ts"))
def meteo_horaire(
    latitude: float = 48.8534,
    longitude: float = 2.3488,
):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
        "timezone": "Europe/Paris",
    }
    r = dlt_requests.get(url, params=params)
    r.raise_for_status()
    hourly = r.json()["hourly"]

    # dezipped lines
    for i, ts in enumerate(hourly["time"]):
        yield {
            "latitude": latitude,
            "longitude": longitude,
            "ts": ts,
            "temperature_2m": hourly["temperature_2m"][i],
            "relative_humidity_2m": hourly["relative_humidity_2m"][i],
            "wind_speed_10m": hourly["wind_speed_10m"][i],
            "precipitation": hourly["precipitation"][i],
        }