from datetime import date, timezone

import pytest
from ingestion import sources

ZONES = [
    {"id": 'paris', "latitude": 48.8566, "longitude": 2.3522},
]

class FakeResponse:
    def __init__(self, variables):
        self.variables = variables

    def raise_for_status(self):
        pass

    def json(self):
        hourly = {name: [1.0, 2.0] for name in self.variables}
        hourly["time"]=["2024-01-01T00:00", "2024-01-01T01:00"]
        return {"hourly": hourly}


def fake_get(url, params, **kwargs):
    variables = params["hourly"]
    if isinstance(variables, str):
        variables = variables.split(",")
    return FakeResponse(variables)

@pytest.mark.parametrize(
    "resource", [sources.meteo_horaire, sources.air_horaire]
)
def test_resource(monkeypatch, resource):
    monkeypatch.setattr(sources.dlt_requests, "get", fake_get)

    rows = list(resource(ZONES, date(2024, 1, 1), date(2024, 1, 2)))

    assert len(rows) == 2  # 2 hours * 1 zone
    assert {row["zone_id"] for row in rows} == {"paris"}
    assert all(row["ts_utc"].tzinfo == timezone.utc for row in rows)
    assert len({row["ts_utc"]for row in rows}) == 2 


def test_zones_reference():
    zones = [{"id": "paris", "latitude": 48.85, "longitude": 2.35}]

    rows = list(sources.zones_reference(zones=zones))

    assert rows == [{"zone_id": "paris", "latitude": 48.85, "longitude": 2.35}]
