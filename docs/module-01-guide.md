# Module 01 Guide: Python & SQL Data Ingestion with DuckDB

This guide documents the end-to-end architecture, SQL patterns, data quality checks, and dashboard integrations built for the 2026 NYC Yellow Taxi & Weather pipeline.

---

## 1. Architecture & Pipeline Flow

1. **Parquet & Lookup Ingestion (`ingest_taxi.py`):** Loads 2026 NYC Yellow Taxi trip records and TLC Taxi Zone metadata into `nyc_taxi.duckdb`.
2. **Paginated API Ingestion (`ingest_api.py`):** Fetches daily NYC historical weather data from the Open-Meteo archive endpoint using retry sessions, explicit timeouts, JSON normalization, and idempotent upserts (`INSERT OR REPLACE`).
3. **Raw Data Quality Checks (`check_data.py`):** Validates table row counts, critical null fields, domain anomalies (negative fares, zero distances, out-of-month timestamps), referential integrity, and primary key uniqueness.
4. **Analytical SQL (`query_trips.py` & `time_series_analysis.py`):** Uses multi-step CTEs (`WITH`), double `LEFT JOIN`s on `taxi_zones`, `DATE_TRUNC` time buckets, and window functions (`DENSE_RANK`, `RANK`, `SUM() OVER`, `LAG`).
5. **Reproducible Orchestration (`run_pipeline.py` & `uv`):** Pins exact dependencies in `pyproject.toml` and `uv.lock` and executes all steps sequentially via `uv run run_pipeline.py`.

---

## 2. Reproducible Setup & Execution

```bash
# Install uv package manager
pip install uv

# Run the complete pipeline (downloads Parquet + API weather + validation + queries)
uv run run_pipeline.py

# Run incrementally (skips re-downloading Parquet files if already loaded)
uv run run_pipeline.py --skip-taxi-download
```

---

## 3. Connecting Dashboards

### Option A: Streamlit (Python + DuckDB — Local & Login-Free)
Streamlit connects directly to `nyc_taxi.duckdb` in read-only mode (`duckdb.connect("nyc_taxi.duckdb", read_only=True)`) with no cloud account or login required.

```bash
uv run streamlit run streamlit_app/app.py
```

### Option B: Evidence.dev (SQL + Markdown BI)
Evidence.dev renders SQL-driven BI reports from Markdown files and declarative chart tags.

> **Authentication & Auto-Login Note:**
> - **Evidence CLI (`0.13.1+` / Evidence Studio):** Requires running `evidence login` (browser sign-in) to execute queries against an Evidence Studio workspace, or configuring a supported warehouse `connection.yaml` (such as MotherDuck, Postgres, Snowflake, or BigQuery). For headless environments like Codespaces or GitHub Actions, set `export EVIDENCE_API_KEY="your_token"` for automatic authentication.
> - **Classic Open-Source Evidence (Local DuckDB):** Uses local `sources/nyc_taxi/connection.yaml` with `type: duckdb` and requires no login.

```bash
curl -fsSL https://evidence.studio | sh
npx degit evidence-dev/template evidence_app
cd evidence_app
evidence dev
```
