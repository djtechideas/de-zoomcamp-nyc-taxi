import argparse
import duckdb


def run_zone_summary(
    db_path: str = "nyc_taxi.duckdb",
    trips_table: str = "yellow_trips_2026_01",
    limit: int = 10,
) -> None:
    con = duckdb.connect(db_path, read_only=True)
    try:
        query = f"""
        SELECT
            COALESCE(pu.Zone, 'Unknown') AS pickup_zone,
            COALESCE(pu.Borough, 'Unknown') AS pickup_borough,
            COUNT(*) AS trip_count,
            ROUND(AVG(t.fare_amount), 2) AS avg_fare
        FROM {trips_table} AS t
        LEFT JOIN taxi_zones AS pu
            ON t.PULocationID = pu.LocationID
        GROUP BY
            COALESCE(pu.Zone, 'Unknown'),
            COALESCE(pu.Borough, 'Unknown')
        ORDER BY trip_count DESC
        LIMIT {int(limit)};
        """
        rows = con.execute(query).fetchall()
        print(f"Top {limit} pickup zones in {trips_table}:")
        for zone, borough, count, avg_fare in rows:
            print(f"  {zone} ({borough}): {count:,} trips | avg fare: ${avg_fare}")
    finally:
        con.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Query NYC Taxi trip tables joined with taxi_zones in DuckDB."
    )
    parser.add_argument(
        "--db-path",
        default="nyc_taxi.duckdb",
        help="Path to the DuckDB database file (default: nyc_taxi.duckdb)",
    )
    parser.add_argument(
        "--table",
        default="yellow_trips_2026_01",
        help="Trips table name to query (default: yellow_trips_2026_01)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Number of top pickup zones to display (default: 10)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_zone_summary(db_path=args.db_path, trips_table=args.table, limit=args.limit)