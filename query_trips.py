import argparse
import duckdb


def run_route_rankings(
    db_path: str = "nyc_taxi.duckdb",
    trips_table: str = "yellow_trips_2026_01",
    limit: int = 15,
) -> None:
    con = duckdb.connect(db_path, read_only=True)
    try:
        query = f"""
        WITH route_counts AS (
            SELECT
                COALESCE(pu.Borough, 'Unknown') AS pickup_borough,
                COALESCE(pu.Zone, 'Unknown') AS pickup_zone,
                COALESCE(dz.Zone, 'Unknown') AS dropoff_zone,
                COUNT(*) AS trip_count,
                ROUND(AVG(t.fare_amount), 2) AS avg_fare
            FROM {trips_table} AS t
            LEFT JOIN taxi_zones AS pu
                ON t.PULocationID = pu.LocationID
            LEFT JOIN taxi_zones AS dz
                ON t.DOLocationID = dz.LocationID
            GROUP BY
                COALESCE(pu.Borough, 'Unknown'),
                COALESCE(pu.Zone, 'Unknown'),
                COALESCE(dz.Zone, 'Unknown')
        ),
        ranked_routes AS (
            SELECT
                pickup_borough,
                pickup_zone,
                dropoff_zone,
                trip_count,
                avg_fare,
                DENSE_RANK() OVER (
                    PARTITION BY pickup_borough
                    ORDER BY trip_count DESC
                ) AS borough_route_rank
            FROM route_counts
        )
        SELECT
            pickup_borough,
            pickup_zone,
            dropoff_zone,
            trip_count,
            avg_fare,
            borough_route_rank
        FROM ranked_routes
        WHERE borough_route_rank <= 3
        ORDER BY pickup_borough, borough_route_rank, trip_count DESC
        LIMIT {int(limit)};
        """
        rows = con.execute(query).fetchall()
        print(f"Top routes per pickup borough in {trips_table} (up to {limit} rows):")
        for borough, pu_zone, dz_zone, count, avg_fare, rank in rows:
            print(
                f"  [{borough}] #{rank}: {pu_zone} -> {dz_zone} "
                f"| {count:,} trips | avg fare: ${avg_fare}"
            )
    finally:
        con.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Query NYC Taxi routes with pickup/dropoff zone joins and SQL window rankings."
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
        default=15,
        help="Maximum number of rows to display (default: 15)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_route_rankings(db_path=args.db_path, trips_table=args.table, limit=args.limit)