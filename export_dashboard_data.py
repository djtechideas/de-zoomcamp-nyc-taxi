import os
import duckdb


def export_metrics(
    db_path: str = "nyc_taxi.duckdb",
    trips_table: str = "yellow_trips_2026_01",
    out_dir: str = "exports",
) -> None:
    os.makedirs(out_dir, exist_ok=True)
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
                ROUND(SUM(t.total_amount), 2) AS daily_revenue,
                ROUND(AVG(t.fare_amount), 2) AS avg_fare
            FROM {trips_table} AS t
            LEFT JOIN taxi_zones AS pu
                ON t.PULocationID = pu.LocationID
            WHERE t.tpep_pickup_datetime >= '2026-01-01'
              AND t.tpep_pickup_datetime < '2026-02-01'
            GROUP BY 1, 2, 3
        )
        SELECT
            trip_date,
            pickup_borough,
            pickup_zone,
            trip_count,
            total_distance,
            daily_revenue,
            avg_fare,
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
        ORDER BY trip_date, daily_revenue_rank
        """

        parquet_path = os.path.join(out_dir, "daily_zone_metrics.parquet")
        csv_path = os.path.join(out_dir, "daily_zone_metrics.csv")

        con.execute(f"COPY ({query}) TO '{parquet_path}' (FORMAT PARQUET);")
        con.execute(f"COPY ({query}) TO '{csv_path}' (HEADER, DELIMITER ',');")

        print(f"Exported dashboard data to:\n  - {parquet_path}\n  - {csv_path}")
    finally:
        con.close()


if __name__ == "__main__":
    export_metrics()

