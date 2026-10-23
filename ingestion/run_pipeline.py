import dlt
from sources import air_meteo_source

pipeline = dlt.pipeline(
    pipeline_name="air_meteo",
    destination=dlt.destination.duckdb("../data/warehouse.duckdb"),
    dataset_name="raw"
)

if __name__ == "__main__":
    info = pipeline.run(air_meteo_source())
    print(info)