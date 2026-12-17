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


# de-zoomcamp-nyc-taxi

End-to-end data engineering and analytics pipeline using **Python**, **DuckDB**, **Streamlit**, and **Evidence.dev** to ingest, transform, and visualize 2026 NYC Yellow Taxi trip records, taxi zone metadata, and HTTP API weather data.

## Project Structure

- `ingest_taxi.py` — Loads raw 2026 NYC Taxi trip data and TLC zone lookup metadata into `nyc_taxi.duckdb`.
- `ingest_api.py` — Fetches paginated JSON weather records from an HTTP API with retries and idempotent upserts into DuckDB.
- `query_trips.py` — Joins pickup/dropoff zones and ranks top routes per borough using CTEs and `DENSE_RANK()`.
- `time_series_analysis.py` — Computes daily zone aggregations and time-series window functions (`RANK`, `SUM() OVER`, `LAG`).
- `export_dashboard_data.py` — Exports aggregated metrics to Parquet and CSV for BI tools.
- `streamlit_app/app.py` — Interactive Python + DuckDB analytics dashboard.

---

## 1. Setup & Data Ingestion

1. **Install Python dependencies:**
   ```bash
   pip install duckdb requests streamlit
   ```

2. **Load NYC Taxi trips & zones into DuckDB:**
   ```bash
   python ingest_taxi.py
   ```

3. **Load paginated HTTP API weather data (idempotent):**
   ```bash
   python ingest_api.py
   ```

---

## 2. Running Analytical SQL Scripts

- **Top routes per borough (`JOIN` + `DENSE_RANK`):**
  ```bash
  python query_trips.py --limit 15
  ```

- **Daily zone trends & cumulative revenue (`DATE_TRUNC` + `SUM() OVER` + `LAG`):**
  ```bash
  python time_series_analysis.py --zone "JFK Airport" --limit 15
  ```

- **Export metrics to Parquet & CSV:**
  ```bash
  python export_dashboard_data.py
  ```

---

## 3. Creating & Connecting Dashboards

### Option A: Streamlit (Python + DuckDB — Local & Login-Free)
Streamlit connects directly to the local `nyc_taxi.duckdb` file in read-only mode with zero login or cloud account required.

1. **Launch the dashboard:**
   ```bash
   streamlit run streamlit_app/app.py
   ```
2. **View in browser:** Open port `8501` in GitHub Codespaces (or visit `http://localhost:8501` locally) to filter by pickup zone and explore daily revenue trends and borough route rankings.

### Option B: Evidence.dev (SQL + Markdown BI)
Evidence.dev builds SQL-driven BI reports using Markdown files and declarative chart components.

> **Authentication & Auto-Login Note:**
> - **Evidence CLI (`0.13.1+` / Evidence Studio):** Requires running `evidence login` (browser sign-in) to execute queries against an Evidence Studio workspace, or configuring a supported warehouse `connection.yaml` (such as MotherDuck, Postgres, Snowflake, or BigQuery). For automated/headless environments like Codespaces or GitHub Actions, set your workspace API key (`export EVIDENCE_API_KEY="your_token"`) so the CLI authenticates automatically without interactive prompts.
> - **Classic Open-Source Evidence (Local DuckDB):** Uses local `sources/nyc_taxi/connection.yaml` with `type: duckdb` and requires no login.

1. **Install the Evidence CLI & initialize a project:**
   ```bash
   curl -fsSL https://evidence.studio | sh
   npx degit evidence-dev/template evidence_app
   cd evidence_app
   ```
2. **Authenticate (if using Evidence Studio CLI):**
   ```bash
   # Interactive login:
   evidence login

   # Or non-interactive auto-login via environment variable:
   export EVIDENCE_API_KEY="your_evidence_api_key"
   ```
3. **Start the development server:**
   ```bash
   evidence dev
   ```
4. **Query & visualize in `pages/index.md`:**
   Write named SQL blocks querying your CTE and window function tables, then bind them to chart components (`{% line_chart ... /%}`, `{% area_chart ... /%}`, `{% table ... /%}`).

---

## Key Concepts Demonstrated

- **Multi-table Joins & Window Functions:** Double `LEFT JOIN` against `taxi_zones`, CTE pipelines (`WITH`), partitioned rankings (`RANK`, `DENSE_RANK`), cumulative totals (`SUM() OVER`), and day-over-day comparisons (`LAG`).
- **Resilient API Ingestion:** Session-based HTTP requests with automatic retries, timeouts, JSON normalization, explicit DuckDB schemas, and idempotent upserts (`INSERT OR REPLACE`).


# de-zoomcamp-nyc-taxi

End-to-end data engineering and analytics pipeline using **Python**, **uv**, **DuckDB**, **Streamlit**, and **Evidence.dev** to ingest, validate, transform, and visualize 2026 NYC Yellow Taxi trip records, taxi zone metadata, and HTTP API weather data.

## Project Structure

- `pyproject.toml` & `uv.lock` — Reproducible Python dependency lockfile managed via `uv`.
- `run_pipeline.py` — End-to-end pipeline orchestrator that runs ingestion, validation, and SQL analytics in sequence.
- `ingest_taxi.py` — Loads raw 2026 NYC Taxi trip data and TLC zone lookup metadata into `nyc_taxi.duckdb`.
- `ingest_api.py` — Fetches paginated JSON weather records from an HTTP API with retries, timeouts, and idempotent upserts into DuckDB.
- `check_data.py` — Automated raw data quality checks (row counts, null checks, date ranges, negative fares, and duplicate keys).
- `query_trips.py` — Joins pickup/dropoff zones and ranks top routes per borough using CTEs and `DENSE_RANK()`.
- `time_series_analysis.py` — Computes daily zone aggregations and time-series window functions (`RANK`, `SUM() OVER`, `LAG`).
- `export_dashboard_data.py` — Exports aggregated metrics to Parquet and CSV for BI tools.
- `streamlit_app/app.py` — Interactive Python + DuckDB analytics dashboard.

---

## 1. Reproducible Setup & Pipeline Runner (`uv`)

This repository uses **`uv`** so dependencies and Python versions are locked and reproducible across any machine.

1. **Install `uv` (if not already installed):**
   ```bash
   pip install uv
   ```

2. **Run the complete end-to-end pipeline in one command:**
   ```bash
   # Full run (downloads NYC Taxi Parquet files + API weather + validation + queries):
   uv run run_pipeline.py

   # Incremental run (skips re-downloading Parquet files if already loaded):
   uv run run_pipeline.py --skip-taxi-download
   ```

---

## 2. Running Individual Scripts

- **Ingest NYC Taxi trips & zones:**
  ```bash
  uv run ingest_taxi.py
  ```

- **Ingest paginated HTTP API weather data (idempotent):**
  ```bash
  uv run ingest_api.py
  ```

- **Run raw data quality validation checks:**
  ```bash
  uv run check_data.py
  ```

- **Top routes per borough (`JOIN` + `DENSE_RANK`):**
  ```bash
  uv run query_trips.py --limit 15
  ```

- **Daily zone trends & cumulative revenue (`DATE_TRUNC` + `SUM() OVER` + `LAG`):**
  ```bash
  uv run time_series_analysis.py --zone "JFK Airport" --limit 15
  ```

- **Export metrics to Parquet & CSV:**
  ```bash
  uv run export_dashboard_data.py
  ```

---

## 3. Creating & Connecting Dashboards

### Option A: Streamlit (Python + DuckDB — Local & Login-Free)
Streamlit connects directly to the local `nyc_taxi.duckdb` file in read-only mode with zero login or cloud account required.

1. **Launch the dashboard:**
   ```bash
   uv run streamlit run streamlit_app/app.py
   ```
2. **View in browser:** Open port `8501` in GitHub Codespaces (or visit `http://localhost:8501` locally) to filter by pickup zone and explore daily revenue trends and borough route rankings.

### Option B: Evidence.dev (SQL + Markdown BI)
Evidence.dev builds SQL-driven BI reports using Markdown files and declarative chart components.

> **Authentication & Auto-Login Note:**
> - **Evidence CLI (`0.13.1+` / Evidence Studio):** Requires running `evidence login` (browser sign-in) to execute queries against an Evidence Studio workspace, or configuring a supported warehouse `connection.yaml` (such as MotherDuck, Postgres, Snowflake, or BigQuery). For automated/headless environments like Codespaces or GitHub Actions, set your workspace API key (`export EVIDENCE_API_KEY="your_token"`) so the CLI authenticates automatically without interactive prompts.
> - **Classic Open-Source Evidence (Local DuckDB):** Uses local `sources/nyc_taxi/connection.yaml` with `type: duckdb` and requires no login.

1. **Install the Evidence CLI & initialize a project:**
   ```bash
   curl -fsSL https://evidence.studio | sh
   npx degit evidence-dev/template evidence_app
   cd evidence_app
   ```
2. **Authenticate (if using Evidence Studio CLI):**
   ```bash
   # Interactive login:
   evidence login

   # Or non-interactive auto-login via environment variable:
   export EVIDENCE_API_KEY="your_evidence_api_key"
   ```
3. **Start the development server:**
   ```bash
   evidence dev
   ```
4. **Query & visualize in `pages/index.md`:**
   Write named SQL blocks querying your CTE and window function tables, then bind them to chart components (`{% line_chart ... /%}`, `{% area_chart ... /%}`, `{% table ... /%}`).

---

## Key Concepts Demonstrated

- **Multi-table Joins & Window Functions:** Double `LEFT JOIN` against `taxi_zones`, CTE pipelines (`WITH`), partitioned rankings (`RANK`, `DENSE_RANK`), cumulative totals (`SUM() OVER`), and day-over-day comparisons (`LAG`).
- **Resilient API Ingestion:** Session-based HTTP requests with automatic retries, timeouts, JSON normalization, explicit DuckDB schemas, and idempotent upserts (`INSERT OR REPLACE`).
- **Automated Data Quality Checks:** Pre-analytics validation for row counts, null keys, domain anomalies, referential integrity, and primary key uniqueness.
- **Reproducible Pipelines:** Locked `uv` environment (`pyproject.toml` + `uv.lock`) with a parameterized CLI orchestrator (`run_pipeline.py`).


   
