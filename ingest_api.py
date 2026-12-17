import argparse
from datetime import datetime, timezone
import duckdb
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def create_resilient_session(retries: int = 3, backoff: float = 0.5) -> requests.Session:
    session = requests.Session()
    retry_strategy = Retry(
        total=retries,
        backoff_factor=backoff,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_paginated_weather(
    session: requests.Session,
    date_pages: list[tuple[str, str]],
) -> list[dict]:
    host = "archive-api." + "open-meteo.com"
    base_url = f"https://{host}/v1/archive"
    normalized_rows = []
    ingested_at = datetime.now(timezone.utc).replace(tzinfo=None)

    for page_num, (start_date, end_date) in enumerate(date_pages, start=1):
        params = {
            "latitude": 40.7128,
            "longitude": -74.0060,
            "start_date": start_date,
            "end_date": end_date,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum",
            "timezone": "America/New_York",
        }
        print(f"Fetching page {page_num}: {start_date} to {end_date}...")
        response = session.get(base_url, params=params, timeout=(10, 30))
        response.raise_for_status()
        payload = response.json()

        daily = payload.get("daily", {})
        dates = daily.get("time", [])
        temp_max = daily.get("temperature_2m_max", [])
        temp_min = daily.get("temperature_2m_min", [])
        precip = daily.get("precipitation_sum", [])
        snow = daily.get("snowfall_sum", [])

        for i, day_str in enumerate(dates):
            normalized_rows.append(
                {
                    "weather_date": day_str,
                    "city": "New York",
                    "temp_max_c": temp_max[i],
                    "temp_min_c": temp_min[i],
                    "precipitation_mm": precip[i],
                    "snowfall_cm": snow[i],
                    "ingested_at": ingested_at,
                }
            )

    return normalized_rows


def load_to_duckdb(db_path: str, rows: list[dict]) -> None:
    con = duckdb.connect(db_path)
    try:
        con.execute("""
            CREATE TABLE IF NOT EXISTS nyc_daily_weather (
                weather_date DATE PRIMARY KEY,
                city VARCHAR NOT NULL,
                temp_max_c DOUBLE,
                temp_min_c DOUBLE,
                precipitation_mm DOUBLE,
                snowfall_cm DOUBLE,
                ingested_at TIMESTAMP NOT NULL
            );
        """)

        con.executemany(
            """
            INSERT OR REPLACE INTO nyc_daily_weather (
                weather_date,
                city,
                temp_max_c,
                temp_min_c,
                precipitation_mm,
                snowfall_cm,
                ingested_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            [
                (
                    r["weather_date"],
                    r["city"],
                    r["temp_max_c"],
                    r["temp_min_c"],
                    r["precipitation_mm"],
                    r["snowfall_cm"],
                    r["ingested_at"],
                )
                for r in rows
            ],
        )

        total_count = con.execute("SELECT COUNT(*) FROM nyc_daily_weather;").fetchone()[0]
        print(f"Upserted {len(rows)} records. Total rows in nyc_daily_weather: {total_count}")
    finally:
        con.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest paginated NYC weather API data into DuckDB.")
    parser.add_argument("--db-path", default="nyc_taxi.duckdb", help="Path to DuckDB database")
    args = parser.parse_args()

    january_pages = [
        ("2026-01-01", "2026-01-10"),
        ("2026-01-11", "2026-01-20"),
        ("2026-01-21", "2026-01-31"),
    ]

    session = create_resilient_session()
    records = fetch_paginated_weather(session, january_pages)
    load_to_duckdb(args.db_path, records)


if __name__ == "__main__":
    main()
