# ClimatePulse
ClimatePulse is a **data engineering** project designed to centralize and analyze weather and air quality data by geographic area.

The ultimate goal is to build a platform capable of:
·	collecting data from public APIs;
·	storing it in a DuckDB warehouse;
·	transforming and validating it with dbt;
·	exposing it through a Streamlit dashboard.


## Project Status

### Available Features

[x]        Area reference dataset in config/zones.yaml \
[x]        Open-Meteo weather data extraction \
[x]        Open-Meteo air quality data extraction (CAMS Europe) \
[x]        Air quality connector validated against real API responses \
[x]        Loading into DuckDB with dlt \
[x]        Measurement identification using zone_id \
[x]        Measurement timestamps in UTC with ts_utc \
[x]        Idempotent loading using the (zone_id, ts_utc) key \
[x]        Date and area identifier validation

### Upcoming Features

[ ]        Automated tests with pytest (in progress) \
[ ]        Transformations and data quality tests with dbt \
[ ]        Area reference table loaded into DuckDB \
[ ]        Analysis of correlations between weather and pollution \
[ ]        Streamlit dashboard \
[ ]        Continuous integration and scheduled data loading


## Architecture

```
config/zones.yaml
        │
        ▼
ingestion/run_pipeline.py
        │
        ▼
ingestion/sources.py
        │
        ├── Open-Meteo (weather)
        ├── Open-Meteo (air quality, CAMS Europe)
        │
        ▼
      dlt
        │
        ▼
data/warehouse.duckdb
        │
        ▼
dbt ──► Analytics ──► Streamlit
```

The dbt, analytics, and Streamlit stages represent the project roadmap and are not all implemented yet.

### Project Structure

```
climatepulse/
├── config/
│   └── zones.yaml
├── data/
│   └── warehouse.duckdb          # Local file, not versioned
├── ingestion/
│   ├── run_pipeline.py           # Pipeline entry point
│   └── sources.py                # dlt resources and connectors
├── tests/
│   └── test_sources.py           # Tests with mocked API responses
├── .gitignore
├── README.md
├── requirements-dev.txt
└── requirements.txt
```


## Prerequisites
·	Git \
·	Python 3.11 or higher \
·	An internet connection to call the APIs\ 

Open-Meteo does not require an API key for the use cases documented here.


## Installation
Clone the repository:

```bash
git clone https://github.com/domihak-project/climatepulse.git
cd climatepulse
```

Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:
```bash
.venv\Scripts\Activate.ps1
```


Install the dependencies:
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Area Configuration
The config/zones.yaml file contains the area reference dataset:
```yaml
zones:
  - id: paris
    name: Paris
    insee: "75056"
    latitude: 48.8534
    longitude: 2.3488

  - id: lyon
    name: Lyon
    insee: "69123"
    latitude: 45.7640
    longitude: 4.8357
```

Each area must contain:

|Field	| Description| 
|---|---|
|'id'|	Unique identifier used in the measurement tables|
|'name'	|Human-readable area name|
|'insee'	|INSEE code, stored as a string|
|'latitude'	|Latitude used for API requests|
|'longitude'|	Longitude used for API requests|

The 'id' values must be unique.

Coordinates remain in this reference dataset and are no longer duplicated in each weather measurement. Measurements are linked to areas through zone_id.

## Running the Pipeline

From the project root, with the virtual environment activated:

```bash
python ingestion/run_pipeline.py \\
  --start-date 2024-01-01 \
  --end-date 2024-01-02
``` 

Both dates are inclusive and must use the 'YYYY-MM-DD' format.

For historical ERA5 data, the end date must account for the data publication delay. The script rejects overly recent periods and displays the latest usable date when an error occurs.

The load process creates or updates:
```text
data/warehouse.duckdb
```

Data is loaded into the following schema:
```text
raw
```

## Data Model

### Weather Measurements
The raw.meteo_horaire table contains, among other columns:
|Column	|Description|
|---|---|
|'zone_id'|	Area identifier, corresponding to id in zones.yaml|
|'ts_utc'	|Measurement timestamp in UTC|
|'temperature_2m'	|Temperature at 2 meters|
|'relative_humidity_2m'	|Relative humidity at 2 meters|
|'wind_speed_10m'	|Wind speed at 10 meters|
|'precipitation'	|Precipitation|

### Air Quality Measurements

The raw.air_horaire table contains, among other columns:

| Column | Description |
|---|---|
| `zone_id` | Area identifier, corresponding to id in zones.yaml |
| `ts_utc` | Timestamp in UTC |
| `pm10` | Particulate matter below 10 µm (µg/m³) |
| `pm2_5` | Particulate matter below 2.5 µm (µg/m³) |
| `nitrogen_dioxide` | Nitrogen dioxide (µg/m³) |
| `ozone` | Ozone (µg/m³) |
| `sulphur_dioxide` | Sulphur dioxide (µg/m³) |
| `modele` | Model used (cams_europe) |

These values are modelled by CAMS; they are not measurements from monitoring stations.

The logical table key of both tables is:
```text
(zone_id, ts_utc)
``` 

The load process uses 'merge' mode: rerunning the pipeline for the same period updates existing measurements instead of creating duplicates.

### Area Reference Dataset
In the current state, the reference dataset is stored in config/zones.yaml.

A dedicated dlt resource can subsequently be added to load this dataset into a raw.zones table, including coordinates and other area attributes.

## Querying Data with DuckDB
It is recommended to use Python within the same virtual environment as the pipeline. This helps avoid compatibility issues between different DuckDB versions.

```bash 
python - <<'PY'
import duckdb

con = duckdb.connect(
    "data/warehouse.duckdb",
    read_only=True,
)

print("=== Tables in the raw schema ===")
con.sql("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'raw'
    ORDER BY table_name
""").show()

print("=== Structure of meteo_horaire ===")
con.sql("""
    DESCRIBE raw.meteo_horaire
""").show()

print("=== First measurements ===")
con.sql("""
    SELECT *
    FROM raw.meteo_horaire
    ORDER BY zone_id, ts_utc
    LIMIT 10
""").show()

print("=== Number of measurements per area ===")
con.sql("""
    SELECT
        zone_id,
        COUNT(*) AS nb_lignes,
        MIN(ts_utc) AS first_measurement,
        MAX(ts_utc) AS last_measurement
    FROM raw.meteo_horaire
    GROUP BY zone_id
    ORDER BY zone_id
""").show()

con.close()
PY
```

### Checking for Duplicates

```bash 
python - <<'PY'
import duckdb

con = duckdb.connect(
    "data/warehouse.duckdb",
    read_only=True,
)

con.sql("""
    SELECT
        zone_id,
        ts_utc,
        COUNT(*) AS nb_lignes
    FROM raw.meteo_horaire
    GROUP BY zone_id, ts_utc
    HAVING COUNT(*) > 1
""").show()

con.close()
PY
```

This query should return no rows.


### Verifying Idempotence
1.	Run the pipeline for a given period.
2.	Record the number of rows using:
```sql 
SELECT COUNT(*)
FROM raw.meteo_horaire;
```
3.	Run the exact same command again.
4.	Check the number of rows again.

The total number of rows should not increase if the source data has not changed.

## Secrets and Local Files
Secrets must be kept outside the Git repository.

If a connector requiring an API key is added, its local configuration can be placed in:
```text 
ingestion/.dlt/secrets.toml
```

Never commit:
·	API keys;
·	'ingestion/.dlt/secrets.toml';
·	the .env file;
·	'.venv/';
·	'*.duckdb' databases;
·	local content in data/.

## Roadmap
The recommended next steps are:
1. Finish 'pytest' tests using mocked API responses.
2. Load the area reference dataset into DuckDB.
3. Add dbt `staging`, `intermediate`, and `marts` models.
4. Add data quality tests: uniqueness, non-nullability, and relationships between tables.
5. Build the analyses and Streamlit dashboard.
6. Add CI, then distinguish between scheduling historical backfills and incremental recent-data loads.
7. Optionally, integrate Airparif station data after validating its endpoint and response format.
