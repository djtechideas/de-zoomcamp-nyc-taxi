# de-zoomcamp-nyc-taxi
Local NYC Taxi data ingestion with Python and DuckDB for Data Engineering Zoomcamp  LEARINING Module 1

Local-first NYC Taxi data ingestion using Python and [DuckDB](https://duckdb.org) for [Data Engineering Zoomcamp](https://datatalks.club/courses/de-zoomcamp) ([Python, SQL, and Ingestion](https://datatalks.club/courses/de-zoomcamp/01-python-sql-ingestion)).

## Overview

This project ingests NYC Taxi trip records (Parquet) and the taxi zone lookup table (CSV) directly into a persistent local DuckDB database (`nyc_taxi.duckdb`) without requiring cloud infrastructure.

A. ## Setup (GitHub Codespaces)

1. Open the repository in **GitHub Codespaces**.
2. Install DuckDB:
   ```bash
   pip install duckdb


## Usage
Run the parameterized ingestion script from the terminal:

```bash
python3 ingest_taxi.py --service yellow --year 2026 --month 1
```

B. ## Querying NYC Taxi Data with SQL (`query_trips.py`)

Once `nyc_taxi.duckdb` is populated with `taxi_zones` and your trip tables (such as `yellow_trips_2026_01` and `green_trips_2026_01`), use `query_trips.py` to run read-only SQL joins, aggregations, and window rankings.

### What the Query Does
- **Joins trip records to zone lookups:** Joins `PULocationID` (`pu`) and `DOLocationID` (`dz`) against `taxi_zones` to resolve pickup and dropoff zone names and boroughs.
- **Aggregates route metrics:** Groups trips by pickup borough, pickup zone, and dropoff zone to compute `trip_count` and `avg_fare`.
- **Applies a SQL window function:** Uses `DENSE_RANK() OVER (PARTITION BY pickup_borough ORDER BY trip_count DESC)` to rank top routes within each pickup borough.

### Run the SQL Query
Query `yellow_trips_2026_01`:

```bash
python3 query_trips.py --table yellow_trips_2026_01 --limit 15
```

Query `green_trips_2026_01`:

```bash
python3 query_trips.py --table green_trips_2026_01 --limit 15
```

   
