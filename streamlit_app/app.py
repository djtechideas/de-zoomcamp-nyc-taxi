import duckdb
import streamlit as st

st.set_page_config(page_title="NYC Taxi 2026 Analytics", layout="wide")
st.title("NYC Yellow Taxi 2026 — SQL Analytics Dashboard")

@st.cache_resource
def get_connection():
    return duckdb.connect("nyc_taxi.duckdb", read_only=True)

con = get_connection()

tab1, tab2 = st.tabs(["Daily Zone Trends (Window Functions)", "Top Routes by Borough (Joins & Rank)"])

with tab1:
    zones = con.execute("""
        SELECT DISTINCT COALESCE(pu.Zone, 'Unknown') AS zone
        FROM yellow_trips_2026_01 t
        LEFT JOIN taxi_zones pu ON t.PULocationID = pu.LocationID
        ORDER BY 1
    """).fetchall()
    zone_list = [z[0] for z in zones]
    selected_zone = st.selectbox(
        "Select Pickup Zone",
        zone_list,
        index=zone_list.index("JFK Airport") if "JFK Airport" in zone_list else 0
    )

    df_zone = con.execute(f"""
        WITH daily_metrics AS (
            SELECT
                DATE_TRUNC('day', t.tpep_pickup_datetime)::DATE AS trip_date,
                COALESCE(pu.Zone, 'Unknown') AS pickup_zone,
                COUNT(*) AS trip_count,
                ROUND(SUM(t.trip_distance), 2) AS total_distance,
                ROUND(SUM(t.total_amount), 2) AS daily_revenue
            FROM yellow_trips_2026_01 t
            LEFT JOIN taxi_zones pu ON t.PULocationID = pu.LocationID
            WHERE t.tpep_pickup_datetime >= '2026-01-01'
              AND t.tpep_pickup_datetime < '2026-02-01'
            GROUP BY 1, 2
        ),
        windowed AS (
            SELECT
                trip_date,
                pickup_zone,
                trip_count,
                total_distance,
                daily_revenue,
                RANK() OVER (PARTITION BY trip_date ORDER BY daily_revenue DESC) AS daily_rank,
                SUM(daily_revenue) OVER (PARTITION BY pickup_zone ORDER BY trip_date) AS cumulative_revenue,
                LAG(daily_revenue) OVER (PARTITION BY pickup_zone ORDER BY trip_date) AS prev_day_revenue
            FROM daily_metrics
        )
        SELECT * FROM windowed
        WHERE pickup_zone = '{selected_zone.replace("'", "''")}'
        ORDER BY trip_date
    """).df()

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Trips", f"{df_zone['trip_count'].sum():,}")
    c2.metric("Total Revenue", f"${df_zone['daily_revenue'].sum():,.2f}")
    c3.metric("Total Distance", f"{df_zone['total_distance'].sum():,.1f} mi")

    st.line_chart(df_zone.set_index("trip_date")[["daily_revenue", "cumulative_revenue"]])
    st.dataframe(df_zone, use_container_width=True)

with tab2:
    df_routes = con.execute("""
        WITH route_counts AS (
            SELECT
                COALESCE(pu.Borough, 'Unknown') AS pickup_borough,
                COALESCE(pu.Zone, 'Unknown') AS pickup_zone,
                COALESCE(dz.Zone, 'Unknown') AS dropoff_zone,
                COUNT(*) AS trip_count,
                ROUND(AVG(t.fare_amount), 2) AS avg_fare
            FROM yellow_trips_2026_01 t
            LEFT JOIN taxi_zones pu ON t.PULocationID = pu.LocationID
            LEFT JOIN taxi_zones dz ON t.DOLocationID = dz.LocationID
            GROUP BY 1, 2, 3
        ),
        ranked AS (
            SELECT *, DENSE_RANK() OVER (PARTITION BY pickup_borough ORDER BY trip_count DESC) AS rank
            FROM route_counts
        )
        SELECT pickup_borough, rank, pickup_zone, dropoff_zone, trip_count, avg_fare
        FROM ranked
        WHERE rank <= 3
        ORDER BY pickup_borough, rank
    """).df()
    st.dataframe(df_routes, use_container_width=True)
