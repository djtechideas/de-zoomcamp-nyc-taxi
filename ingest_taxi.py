import argparse
from urllib.error import HTTPError, URLError
import duckdb

BASE_URL = "https://d37ci6vzurychx.cloudfront.net"
ZONES_URL = f"{BASE_URL}/misc/taxi_zone_lookup.csv"


def build_trip_url(service: str, year: int, month: int) -> str:
    return f"{BASE_URL}/trip-data/{service}_tripdata_{year:04d}-{month:02d}.parquet"


def ingest_taxi_data(
    service: str = "yellow",
    year: int = 2026,
    month: int = 1,
    db_path: str = "nyc_taxi.duckdb",
) -> None:
    service = service.lower().strip()
    if service not in {"yellow", "green", "fhv", "fhvhv"}:
        raise ValueError(
            f"Unsupported taxi service '{service}'. Choose from: yellow, green, fhv, fhvhv."
        )
    if not 1 <= month <= 12:
        raise ValueError(f"Month must be between 1 and 12, got {month}.")

    trip_url = build_trip_url(service, year, month)
    trips_table = f"{service}_trips_{year:04d}_{month:02d}"

    con = duckdb.connect(db_path)
    try:
        con.execute("INSTALL httpfs; LOAD httpfs;")

        print(f"Ingesting taxi zones from {ZONES_URL} ...")
        con.execute(
            f"""
            CREATE OR REPLACE TABLE taxi_zones AS
            SELECT *
            FROM read_csv_auto('{ZONES_URL}', header = TRUE);
            """
        )

        print(f"Ingesting {service} trip data from {trip_url} ...")
        con.execute(
            f"""
            CREATE OR REPLACE TABLE {trips_table} AS
            SELECT *
            FROM read_parquet('{trip_url}');
            """
        )

        zone_count = con.execute("SELECT COUNT(*) FROM taxi_zones").fetchone()[0]
        trip_count = con.execute(f"SELECT COUNT(*) FROM {trips_table}").fetchone()[0]
        print(f"Done. 'taxi_zones': {zone_count:,} rows | '{trips_table}': {trip_count:,} rows.")
    except duckdb.IOException as exc:
        raise RuntimeError(
            f"Failed to read remote data for {service} {year}-{month:02d}. "
            "Check that the dataset exists on the NYC TLC endpoint and your network is reachable."
        ) from exc
    except (HTTPError, URLError) as exc:
        raise RuntimeError(f"Network error while accessing NYC Taxi data: {exc}") from exc
    finally:
        con.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Ingest NYC Taxi Parquet trip data and zone lookup CSV into DuckDB."
    )
    parser.add_argument(
        "--service",
        default="yellow",
        help="Taxi service type (default: yellow; e.g., yellow, green, fhv, fhvhv)",
    )
    parser.add_argument(
        "--year",
        type=int,
        default=2026,
        help="Four-digit dataset year (default: 2026)",
    )
    parser.add_argument(
        "--month",
        type=int,
        default=1,
        help="Dataset month from 1 to 12 (default: 1)",
    )
    parser.add_argument(
        "--db-path",
        default="nyc_taxi.duckdb",
        help="Path to the persistent DuckDB database file (default: nyc_taxi.duckdb)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    ingest_taxi_data(
        service=args.service,
        year=args.year,
        month=args.month,
        db_path=args.db_path,
    )