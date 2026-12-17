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


# de-zoomcamp-nyc-taxi

Analytical SQL pipeline using **Python** and **DuckDB** to ingest, enrich, and analyze 2026 NYC Yellow Taxi trip records alongside TLC Taxi Zone metadata.

## Project Structure

- `ingest_taxi.py` — Loads raw 2026 NYC Taxi trip data and the taxi zone lookup table into `nyc_taxi.duckdb`.
- `query_trips.py` — Joins pickup/dropoff zones, aggregates route metrics, and ranks top routes per borough using CTEs and `DENSE_RANK()`.
- `time_series_analysis.py` — Computes daily zone metrics (trip counts, distance, revenue) and time-series window functions (`ROW_NUMBER`, `RANK`, `SUM() OVER`, and `LAG`).
- `export_dashboard_data.py` — Exports aggregated daily zone metrics to Parquet and CSV for BI dashboards.

## Setup & Usage

1. **Install dependencies:**
   ```bash
   pip install duckdb
   ```

2. **Ingest data into DuckDB:**
   ```bash
   python ingest_taxi.py
   ```

3. **Run route rankings (Joins + `DENSE_RANK`):**
   ```bash
   python query_trips.py --limit 15
   ```

4. **Run daily time-series analysis (`RANK`, `SUM() OVER`, `LAG`):**
   ```bash
   python time_series_analysis.py --zone "JFK Airport" --limit 15
   ```

5. **Export metrics for dashboards:**
   ```bash
   python export_dashboard_data.py
   ```

## SQL Concepts Demonstrated

- **Multi-table Joins:** Double `LEFT JOIN` against `taxi_zones` (`pu` and `dz`) to enrich location IDs with Borough and Zone names.
- **Time & Zone Aggregations:** Grouping by `DATE_TRUNC('day', tpep_pickup_datetime)` and zone metadata using `COUNT`, `SUM`, and `AVG`.
- **Common Table Expressions (CTEs):** Multi-step `WITH` pipelines separating base aggregations from window calculations.
- **Window Functions:** Partitioned rankings (`ROW_NUMBER`, `RANK`, `DENSE_RANK`), cumulative running totals (`SUM() OVER`), and day-over-day comparisons (`LAG`).


   
