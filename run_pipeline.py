import argparse
import subprocess
import sys

def run_step(description: str, cmd: list[str]) -> None:
    print(f"\n{'=' * 60}")
    print(f"STEP: {description}")
    print(f"CMD : {' '.join(cmd)}")
    print(f"{'=' * 60}\n")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print(f"\n[ERROR] Step failed: {description}")
        sys.exit(result.returncode)

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the full reproducible NYC Taxi & Weather DuckDB ingestion pipeline."
    )
    parser.add_argument(
        "--db-path",
        default="nyc_taxi.duckdb",
        help="Path to the DuckDB database file (default: nyc_taxi.duckdb)",
    )
    parser.add_argument(
        "--skip-taxi-download",
        action="store_true",
        help="Skip re-downloading raw NYC Taxi Parquet files if already loaded",
    )
    args = parser.parse_args()

    py = sys.executable

    if not args.skip_taxi_download:
        run_step("1. Ingest NYC Taxi Trips & Zone Metadata", [py, "ingest_taxi.py"])

    run_step("2. Ingest Paginated NYC Weather API Data", [py, "ingest_api.py", "--db-path", args.db_path])
    run_step("3. Validate Raw Data Quality", [py, "check_data.py", "--db-path", args.db_path])
    run_step("4. Run Top Borough Route Rankings", [py, "query_trips.py", "--db-path", args.db_path, "--limit", "10"])
    run_step("5. Run Daily Time-Series Window Analysis", [py, "time_series_analysis.py", "--db-path", args.db_path, "--limit", "10"])

    print("\nPipeline completed successfully!")

if __name__ == "__main__":
    main()
