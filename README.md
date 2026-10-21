# Climate Pulse projet
Technology used : dlt, dbt, python
## Description
This project aims to build a data platform that collects data on air quality and weather in Paris suburb and feed into a datalakehouse.

An example of business question that it aims to bring answer to can be : "Is air quality in Paris and its suburb correlated to wheater ?"


## Architecture
```mermaid
flowchart
A("AirParif Open Data - Air quality") --> B("Ingestion - Python & dlt")
C("Open-Meteo API - Weather forecasts") --> B
B --> D("Local datalake - Parquet files")
D --> E("Staging & datamarts - DuckDB & dbt")
```

## Data Sources

* AirParif

* Open Meteo

## Planned developements
- [ ] Add data visualisation 
- [ ] Add monitoring