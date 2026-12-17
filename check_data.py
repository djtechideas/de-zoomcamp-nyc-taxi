import argparse
import sys
import duckdb


def run_data_checks(
    db_path: str = "nyc_taxi.duckdb",
    trips_table: str = "yellow_trips_2026_01",
) -> bool:
    con = duckdb.connect(db_path, read_only=True)
    all_passed = True

    try:
        print(f"=== Running Raw Data Quality Checks on {db_path} ===\n")

        # 1. Row Count & Completeness Checks
        tables = [trips_table, "taxi_zones", "nyc_daily_weather"]
        for tbl in tables:
            count = con.execute(f"SELECT COUNT(*) FROM {tbl};").fetchone()[0]
            status = "PASS" if count > 0 else "FAIL"
            if count == 0:
                all_passed = False
            print(f"[{status}] Table '{tbl}' row count: {count:,}")

        print()

        # 2. Null & Missing Key Checks on Trips
        null_checks = con.execute(f"""
            SELECT
                COUNT(*) FILTER (WHERE tpep_pickup_datetime IS NULL) AS null_pickup_ts,
                COUNT(*) FILTER (WHERE tpep_dropoff_datetime IS NULL) AS null_dropoff_ts,
                COUNT(*) FILTER (WHERE PULocationID IS NULL) AS null_pu_id,
                COUNT(*) FILTER (WHERE DOLocationID IS NULL) AS null_do_id,
                COUNT(*) FILTER (WHERE total_amount IS NULL) AS null_amount
            FROM {trips_table};
        """).fetchone()

        labels = [
            "tpep_pickup_datetime",
            "tpep_dropoff_datetime",
            "PULocationID",
            "DOLocationID",
            "total_amount",
        ]
        for col_name, null_cnt in zip(labels, null_checks):
            status = "PASS" if null_cnt == 0 else "WARN"
            print(f"[{status}] Null check on {trips_table}.{col_name}: {null_cnt:,} nulls")

        print()

        # 3. Domain & Range Anomalies
        anomalies = con.execute(f"""
            SELECT
                COUNT(*) FILTER (WHERE trip_distance <= 0) AS zero_or_neg_distance,
                COUNT(*) FILTER (WHERE fare_amount < 0) AS negative_fares,
                COUNT(*) FILTER (WHERE tpep_dropoff_datetime < tpep_pickup_datetime) AS dropoff_before_pickup,
                COUNT(*) FILTER (
                    WHERE tpep_pickup_datetime < '2026-01-01'
                       OR tpep_pickup_datetime >= '2026-02-01'
                ) AS out_of_month_trips
            FROM {trips_table};
        """).fetchone()

        anomaly_labels = [
            "Zero or negative trip_distance (<= 0)",
            "Negative fare_amount (< 0)",
            "Dropoff timestamp earlier than pickup",
            "Out-of-range dates (outside Jan 2026)",
        ]
        for desc, cnt in zip(anomaly_labels, anomalies):
            print(f"[INFO] {desc}: {cnt:,} rows")

        print()

        # 4. Referential Integrity (Orphan Location IDs)
        orphan_zones = con.execute(f"""
            SELECT COUNT(*)
            FROM {trips_table} t
            LEFT JOIN taxi_zones z ON t.PULocationID = z.LocationID
            WHERE z.LocationID IS NULL;
        """).fetchone()[0]
        print(f"[INFO] Trips with unmapped PULocationID: {orphan_zones:,} rows")

        # 5. Primary Key Uniqueness on API Weather Table
        dup_weather = con.execute("""
            SELECT COUNT(*) - COUNT(DISTINCT weather_date)
            FROM nyc_daily_weather;
        """).fetchone()[0]
        w_status = "PASS" if dup_weather == 0 else "FAIL"
        if dup_weather > 0:
            all_passed = False
        print(f"[{w_status}] Duplicate dates in nyc_daily_weather: {dup_weather}")

        summary = "ALL CRITICAL CHECKS PASSED" if all_passed else "CRITICAL CHECKS FAILED"
        print(f"\n=== Summary: {summary} ===")
        return all_passed

    finally:
        con.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validate raw DuckDB tables for data quality.")
    parser.add_argument("--db-path", default="nyc_taxi.duckdb")
    parser.add_argument("--table", default="yellow_trips_2026_01")
    args = parser.parse_args()

    passed = run_data_checks(db_path=args.db_path, trips_table=args.table)
    sys.exit(0 if passed else 1)
