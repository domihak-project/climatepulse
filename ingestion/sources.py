from datetime import date, datetime, timezone
from typing import Any

import dlt
from dlt.sources.helpers import requests as dlt_requests

#Weather Data Sources
@dlt.resource(
    name="meteo_horaire",
    write_disposition="merge",
    primary_key=("zone_id", "ts_utc"),
)
def meteo_horaire(
    zones: list[dict[str, Any]],
    start_date: date,
    end_date: date,
):
    """Charge la météo horaire historique pour chaque zone configurée."""
    url = "https://archive-api.open-meteo.com/v1/archive"

    for zone in zones:
        params = {
           "latitude": zone["latitude"],
           "longitude": zone["longitude"],
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "hourly": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "wind_speed_10m,"
                "precipitation"
            ),
            "timezone": "UTC",
        }

        response = dlt_requests.get(
            url,
            params=params,
            timeout=60,
        )
        response.raise_for_status()

        hourly = response.json()["hourly"]

        for i, ts in enumerate(hourly["time"]): 
            #    "latitude": zone["latitude"],
            #    "longitude": zone["longitude"], enumerate(hourly["time"]):
            # Avec timezone=UTC, Open-Meteo retourne généralement
            # une valeur comme "2024-01-01T00:00", sans offset.
            ts_utc = (
                datetime.fromisoformat(ts)
                .replace(tzinfo=timezone.utc)
            )

            yield {
                "zone_id": zone["id"],
                "ts_utc": ts_utc,
                "temperature_2m": hourly["temperature_2m"][i],
                "relative_humidity_2m": hourly["relative_humidity_2m"][i],
                "wind_speed_10m": hourly["wind_speed_10m"][i],
                "precipitation": hourly["precipitation"][i],
            }


#Air Quality Data Sources
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
AIR_VARS = ("pm10", "pm2_5", "nitrogen_dioxide", "ozone", "sulphur_dioxide")


@dlt.resource(name="air_horaire", write_disposition="merge",
              primary_key=("zone_id", "ts_utc"),
              columns={v: {"data_type": "double"} for v in AIR_VARS})
def air_horaire(zones, start_date: date, end_date: date):
    for zone in zones:
        response = dlt_requests.get(AIR_URL, params={
            "latitude": zone["latitude"],
            "longitude": zone["longitude"],
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "hourly": ",".join(AIR_VARS),
            "timezone": "UTC",
            "domains": "cams_europe",
        }, timeout=60)
        response.raise_for_status()
        hourly = response.json()["hourly"]
        for i, ts in enumerate(hourly["time"]):
            yield {
                "zone_id": zone["id"],
                "ts_utc": datetime.fromisoformat(ts).replace(tzinfo=timezone.utc),
                **{v: hourly[v][i] for v in AIR_VARS},
                "modele": "cams_europe",
            }


@dlt.resource(name="zones", write_disposition="replace", primary_key="zone_id")
def zones_reference(zones: list[dict[str, Any]]):
    """Charge le référentiel des zones de config/zones.yaml."""
    for zone in zones:
        attributes = {key: value for key, value in zone.items() if key != "id"}
        yield {"zone_id": zone["id"], **attributes}

@dlt.source(name="air_meteo_source")
def air_meteo_source(
    zones: list[dict[str, Any]],
    start_date: date,
    end_date: date,
):
    return [
        zones_reference(zones=zones),
        meteo_horaire(zones=zones, start_date=start_date, end_date=end_date),
        air_horaire(zones=zones, start_date=start_date, end_date=end_date),
    ]