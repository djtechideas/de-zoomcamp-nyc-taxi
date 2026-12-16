# de-zoomcamp-nyc-taxi
Local NYC Taxi data ingestion with Python and DuckDB for Data Engineering Zoomcamp  LEARINING Module 1

# de-zoomcamp-nyc-taxi

Local-first NYC Taxi data ingestion using Python and [DuckDB](https://duckdb.org) for [Data Engineering Zoomcamp](https://datatalks.club/courses/de-zoomcamp) ([Python, SQL, and Ingestion](https://datatalks.club/courses/de-zoomcamp/01-python-sql-ingestion)).

## Overview

This project ingests NYC Taxi trip records (Parquet) and the taxi zone lookup table (CSV) directly into a persistent local DuckDB database (`nyc_taxi.duckdb`) without requiring cloud infrastructure.

## Setup (GitHub Codespaces)

1. Open the repository in **GitHub Codespaces**.
2. Install DuckDB:
   ```bash
   pip install duckdb

   ## Usage

Run the parameterized ingestion script from the terminal:

```bash
python3 ingest_taxi.py --service yellow --year 2026 --month 1
