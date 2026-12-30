from datetime import date, datetime, timezone
from typing import Any

import dlt
from dlt.sources.helpers import requests as dlt_requests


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
           # "latitude": zone["latitude"],
           # "longitude": zone["longitude"],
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
            # Avec timezone=UTC, Open-Meteo retourne généralement
            # une valeur comme "2024-01-01T00:00", sans offset.
            ts_utc = (
                datetime.fromisoformat(ts)
                .replace(tzinfo=timezone.utc)
                .isoformat()
            )

            yield {
                "zone_id": zone["id"],
            #    "latitude": zone["latitude"],
            #    "longitude": zone["longitude"],
                "ts_utc": ts_utc,
                "temperature_2m": hourly["temperature_2m"][i],
                "relative_humidity_2m": hourly["relative_humidity_2m"][i],
                "wind_speed_10m": hourly["wind_speed_10m"][i],
                "precipitation": hourly["precipitation"][i],
            }


@dlt.source
def air_meteo_source(
    zones: list[dict[str, Any]],
    start_date: date,
    end_date: date,
):
    return [
        meteo_horaire(
            zones=zones,
            start_date=start_date,
            end_date=end_date,
        )
    ]