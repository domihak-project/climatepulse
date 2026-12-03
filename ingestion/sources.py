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
        
        
# AirParif
@dlt.resource(name="indices_airparif", write_disposition="merge",
              primary_key=("insee", "date"))
def indices_airparif(insee_codes: tuple=("75056",), airparif_api_key: str = dlt.secrets.value,):
    headers = {"X-Api-Key": airparif_api_key}
    url= "https://api.airparif.fr/indices/prevision/commune"
    #l'API accepte au maximum 20 communes par requête
    for i in range(0, len(insee_codes),20):
        batch = list(insee_codes[i:i +20])
        r = dlt_requests.get(url, headers=headers, params={"insee": batch})
        r.raise_for_status()
        for insee, jours in r.json().items():
            for jour in jours:
                yield {"insee":insee, **jour}
 
        
@dlt.source
def air_meteo_source():
    return indices_airparif(), meteo_horaire()