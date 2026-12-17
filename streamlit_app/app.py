import duckdb
import streamlit as st

st.set_page_config(page_title="NYC Taxi 2026 Analytics", layout="wide")
st.title("NYC Yellow Taxi 2026 — Zone & Route Dashboard")

@st.cache_resource
def get_connection():
    return duckdb.connect("nyc_taxi.duckdb", read_only=True)

con = get_connection()

zones = con.execute("""
    SELECT DISTINCT COALESCE(pu.Zone, 'Unknown') AS zone
    FROM yellow_trips_2026_01 t
    LEFT JOIN taxi_zones pu ON t.PULocationID = pu.LocationID
    ORDER BY 1
""").fetchall()
zone_list = [z[0] for z in zones]
selected_zone = st.sidebar.selectbox(
    "Select Pickup Zone",
    zone_list,
    index=zone_list.index("JFK Airport") if "JFK Airport" in zone_list else 0
)

query = f"""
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
"""

df = con.execute(query).df()

col1, col2, col3 = st.columns(3)
col1.metric("Total Trips", f"{df['trip_count'].sum():,}")
col2.metric("Total Revenue", f"${df['daily_revenue'].sum():,.2f}")
col3.metric("Total Distance", f"{df['total_distance'].sum():,.1f} mi")

st.subheader(f"Daily Revenue Trend — {selected_zone}")
st.line_chart(df.set_index("trip_date")[["daily_revenue", "cumulative_revenue"]])

st.subheader("Daily Window Function Breakdown")
st.dataframe(df, use_container_width=True)
