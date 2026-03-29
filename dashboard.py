import streamlit as st
import sqlite3
import pandas as pd
import folium
from streamlit_folium import folium_static
import matplotlib.pyplot as plt

st.set_page_config(page_title="Aircraft Monitoring - Perak", layout="wide")

st.title("Aircraft Monitoring Over Perak")

# ============================
# LOAD DATA
# ============================

conn = sqlite3.connect("flights.db")
df = pd.read_sql_query("SELECT * FROM flights", conn)
conn.close()

if not df.empty:
    # Convert timestamp to datetime
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df["hour"] = df["timestamp"].dt.hour
else:
    st.warning("No flight data available. Please upload or collect data.")

# ============================
# CREATE TABS
# ============================

tabs = st.tabs(["Summary", "Map", "Charts", "Data Table"])

# ============================
# SUMMARY TAB
# ============================

with tabs[0]:
    st.header("Flight Summary")

    if not df.empty:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Flights", len(df))
        with col2:
            st.metric("Highest Altitude", round(df["altitude"].max(), 2))
        with col3:
            st.metric("Average Altitude", round(df["altitude"].mean(), 2))

        st.info(
            "Higher average altitude usually indicates cruising aircraft, "
            "while extreme values show peak flight levels."
        )

# ============================
# MAP TAB
# ============================

with tabs[1]:
    st.header("Aircraft Locations Map")

    if not df.empty:
        # Add map
        map = folium.Map(location=[4.6, 101.1], zoom_start=7)
        for _, row in df.iterrows():
            folium.CircleMarker(
                location=[row["latitude"], row["longitude"]],
                radius=3,
                color='blue',
                fill=True,
                fill_opacity=0.7,
                popup=f"ICAO: {row['icao24']} | Altitude: {row['altitude']}"
            ).add_to(map)

        folium_static(map)
        st.info("Each marker shows the real-time location of an aircraft. Clusters of markers highlight regions with heavy air traffic. Clicking a marker shows the aircraft ID and altitude")
    else:
        st.warning("No flight location data to display.")

# ============================
# CHARTS TAB
# ============================

with tabs[2]:
    st.header("Flight Visualizations")

    if not df.empty:

        # Altitude Distribution
        st.subheader("Altitude Distribution")
        altitude_data = df["altitude"].dropna()
        bins = pd.cut(altitude_data, bins=20)
        altitude_counts = bins.value_counts().sort_index()

        plt.figure(figsize=(8, 4))
        plt.plot(range(len(altitude_counts)), altitude_counts.values, marker='o')
        plt.title("Aircraft Distribution by Altitude Height")
        plt.xlabel("Altitude Height Range")
        plt.ylabel("Number of Flights")
        st.pyplot(plt)
        st.info("The chart shows how flights are distributed across different altitude ranges. Peaks represent the most common cruising levels. Low or high extremes may indicate takeoff, landing, or special flight maneuvers.")

        # Flights per Hour
        st.subheader("Flights Per Hour")
        if "hour" in df.columns:
            flights_per_hour = df["hour"].value_counts().sort_index()
            plt.figure(figsize=(8, 4))
            plt.bar(flights_per_hour.index, flights_per_hour.values, color='orange')
            plt.title("Flights Per Hour")
            plt.xlabel("Hour of Day")
            plt.ylabel("Number of Flights")
            st.pyplot(plt)
            st.info("This bar chart shows when the airspace is most active during the day. Taller bars indicate hours with more flights, helping identify peak traffic times")

        # Top 10 Most Frequent Aircraft
        st.subheader("Top 10 Most Frequent Aircraft")
        if "icao24" in df.columns:
            top_aircraft = df.groupby("icao24").size().sort_values(ascending=False).head(10)
            plt.figure(figsize=(8, 4))
            plt.bar(top_aircraft.index, top_aircraft.values, color='green')
            plt.title("Top 10 Aircraft by Frequency")
            plt.xlabel("Aircraft ICAO")
            plt.ylabel("Number of Records")
            plt.xticks(rotation=45)
            st.pyplot(plt)
            st.info("This chart identifies the aircraft that appear most frequently in the region. Repeated appearances may indicate scheduled commercial flights or commonly monitored aircraft.")

    else:
        st.warning("No data available for visualization.")

# ============================
# DATA TABLE TAB
# ============================

with tabs[3]:
    st.header("Flight Data Table")

    if not df.empty:
        st.subheader("Filter Flights")
        st.info("Use the filters to focus on specific aircraft or times. This helps analyze patterns or identify unusual flights. You can also download the filtered data for deeper analysis.")
        # ICAO filter
        icao_filter = st.multiselect(
            "Select Aircraft ICAO",
            options=df["icao24"].unique(),
            default=df["icao24"].unique()
        )

        # Hour filter
        hour_filter = st.slider(
            "Select Hour Range",
            min_value=int(df["hour"].min()),
            max_value=int(df["hour"].max()),
            value=(int(df["hour"].min()), int(df["hour"].max()))
        )

        df_filtered = df[
            (df["icao24"].isin(icao_filter)) &
            (df["hour"] >= hour_filter[0]) &
            (df["hour"] <= hour_filter[1])
        ]

        st.dataframe(df_filtered)

        # Download button
        csv = df_filtered.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Filtered Data as CSV",
            data=csv,
            file_name='flight_data_filtered.csv',
            mime='text/csv'
        )
    else:
        st.warning("No flight data available to display.")