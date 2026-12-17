import argparse
import duckdb


def run_time_series_analysis(
    db_path: str = "nyc_taxi.duckdb",
    trips_table: str = "yellow_trips_2026_01",
    zone_filter: str = "JFK Airport",
    limit: int = 15,
) -> None:
    con = duckdb.connect(db_path, read_only=True)
    try:
        query = f"""
        WITH daily_zone_metrics AS (
            SELECT
                DATE_TRUNC('day', t.tpep_pickup_datetime)::DATE AS trip_date,
                COALESCE(pu.Borough, 'Unknown') AS pickup_borough,
                COALESCE(pu.Zone, 'Unknown') AS pickup_zone,
                COUNT(*) AS trip_count,
                ROUND(SUM(t.trip_distance), 2) AS total_distance,
                ROUND(SUM(t.total_amount), 2) AS daily_revenue
            FROM {trips_table} AS t
            LEFT JOIN taxi_zones AS pu
                ON t.PULocationID = pu.LocationID
            WHERE t.tpep_pickup_datetime >= '2026-01-01'
              AND t.tpep_pickup_datetime < '2026-02-01'
            GROUP BY 1, 2, 3
        ),
        windowed_metrics AS (
            SELECT
                trip_date,
                pickup_borough,
                pickup_zone,
                trip_count,
                total_distance,
                daily_revenue,
                ROW_NUMBER() OVER (
                    PARTITION BY trip_date
                    ORDER BY daily_revenue DESC
                ) AS daily_row_num,
                RANK() OVER (
                    PARTITION BY trip_date
                    ORDER BY daily_revenue DESC
                ) AS daily_revenue_rank,
                ROUND(
                    SUM(daily_revenue) OVER (
                        PARTITION BY pickup_zone
                        ORDER BY trip_date
                    ),
                    2
                ) AS cumulative_revenue,
                LAG(daily_revenue) OVER (
                    PARTITION BY pickup_zone
                    ORDER BY trip_date
                ) AS prev_day_revenue
            FROM daily_zone_metrics
        )
        SELECT
            trip_date,
            pickup_zone,
            trip_count,
            total_distance,
            daily_revenue,
            daily_revenue_rank,
            cumulative_revenue,
            ROUND(daily_revenue - prev_day_revenue, 2) AS day_over_day_change
        FROM windowed_metrics
        WHERE pickup_zone = '{zone_filter}'
        ORDER BY trip_date
        LIMIT {int(limit)};
        """
        rows = con.execute(query).fetchall()
        print(f"Daily time-series & window metrics for '{zone_filter}' in {trips_table}:")
        for (
            trip_date,
            zone,
            trips,
            distance,
            revenue,
            rank,
            cum_rev,
            dod_change,
        ) in rows:
            dod_str = f"${dod_change:+,.2f}" if dod_change is not None else "N/A"
            print(
                f"  {trip_date} | Rank #{rank:<3} | {trips:,} trips | "
                f"{distance:,.1f} mi | Rev: ${revenue:,.2f} | "
                f"Running Total: ${cum_rev:,.2f} | DoD: {dod_str}"
            )
    finally:
        con.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run daily NYC Taxi aggregations and window functions (ROW_NUMBER, RANK, SUM OVER, LAG)."
    )
    parser.add_argument("--db-path", default="nyc_taxi.duckdb")
    parser.add_argument("--table", default="yellow_trips_2026_01")
    parser.add_argument(
        "--zone",
        default="JFK Airport",
        help="Pickup zone to inspect over time (default: JFK Airport)",
    )
    parser.add_argument("--limit", type=int, default=15)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_time_series_analysis(
        db_path=args.db_path,
        trips_table=args.table,
        zone_filter=args.zone,
        limit=args.limit,
    )
