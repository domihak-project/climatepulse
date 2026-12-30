import argparse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
import dlt
import yaml

from .sources import air_meteo_source


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Load zones and weather data into DuckDB."
    )
    parser.add_argument(
        "--start-date",
        type=date.fromisoformat,
        required=True,
        help="Start date, inclusive, in YYYY-MM-DD format.",
    )
    parser.add_argument(
        "--end-date",
        type=date.fromisoformat,
        required=True,
        help="End date, inclusive, in YYYY-MM-DD format.",
    )

    args = parser.parse_args()

    if args.start_date > args.end_date:
        parser.error("--start-date must be earlier or equal to --end-date.")

    # ERA5 is published with a delay : we avoid requesting
    # dates for which the data is not yet available.
    latest_safe_date = (
        datetime.now(timezone.utc).date() - timedelta(days=6)
    )

    if args.end_date > latest_safe_date:
        parser.error(
            f"--end-date is too recent for ERA5. "
            f"Use at most {latest_safe_date.isoformat()}."
        )

    return args


def load_zones() -> list[dict[str, Any]]:
    config_path = ROOT_DIR / "config" / "zones.yaml"

    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}"
        )

    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    zones = config.get("zones")

    if not zones:
        raise ValueError("zones.yaml must contain at least one zone.")

    zone_ids = [zone["id"] for zone in zones]

    if len(zone_ids) != len(set(zone_ids)):
        raise ValueError("Some zone IDs are duplicated.")

    return zones


def main() -> None:
    args = parse_args()
    zones = load_zones()

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # The pipeline is created in main(), and not at import time:
    # this makes testing easier.
    pipeline = dlt.pipeline(
        pipeline_name="air_meteo",
        destination=dlt.destinations.duckdb(
            str(DATA_DIR / "warehouse.duckdb")
        ),
        dataset_name="raw",
    )

    source = air_meteo_source(
        zones=zones,
        start_date=args.start_date,
        end_date=args.end_date,
    )

    load_info = pipeline.run(source)
    print(load_info)


if __name__ == "__main__":
    main()