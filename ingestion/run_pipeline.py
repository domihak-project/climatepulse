from pathlib import Path
import dlt
from sources import air_meteo_source

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

pipeline = dlt.pipeline(
    pipeline_name="air_meteo",
    destination=dlt.destinations.duckdb(str(DATA_DIR / "warehouse.duckdb")),
    dataset_name="raw",
)

if __name__ == "__main__":
    info = pipeline.run(air_meteo_source())
    print(info)