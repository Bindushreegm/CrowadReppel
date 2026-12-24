"""CrowdRipple — Passenger Portal (Integrated with Members 1–3)."""
from __future__ import annotations

import streamlit as st

from src.demo_data import load_initial_datasets
from src.passenger_service import get_route_passenger_summary, travel_advice
from src.visualization import plot_bus_occupancy, plot_delay_propagation

st.set_page_config(
    page_title="CrowdRipple | Passenger Portal",
    page_icon="👥",
    layout="wide",
)

st.markdown("""
<style>
.stApp {
    background-color: #0b1220;
    color: #f1f5f9;
}
[data-testid="stMetric"] {
    background: #172338;
    padding: 16px;
    border-radius: 12px;
    border: 1px solid #293950;
}
</style>
""", unsafe_allow_html=True)

if "datasets" not in st.session_state:
    datasets, source_label = load_initial_datasets()
    st.session_state["datasets"] = datasets
    st.session_state["data_source_label"] = source_label

datasets = st.session_state["datasets"]
source_label = st.session_state.get("data_source_label", "Simulated demonstration dataset")

st.sidebar.title("PASSENGER PORTAL")
st.sidebar.page_link("app.py", label="Home", icon="🏠")
st.sidebar.page_link("pages/authority.py", label="Authority Dashboard", icon="📊")
st.sidebar.divider()
st.sidebar.caption(f"Dataset: {source_label}")

st.title("👥 CrowdRipple — Passenger Portal")
st.caption("Check bus crowding levels, stop details, and estimated delays before you travel.")

if "simulated" in source_label.lower():
    st.info("Showing simulated demonstration data. Upload verified CSVs in the Authority Dashboard to view live/survey data.")

routes_df = datasets["routes"]
stops_df = datasets["stops"]

if routes_df.empty:
    st.warning("No routes are currently loaded. Please load or upload datasets in the Authority Dashboard.")
    st.stop()

# Route selection
route_options = {
    f"{row['route_id']} — {row.get('route_name', row['route_id'])}": str(row["route_id"])
    for _, row in routes_df.iterrows()
}

selected_label = st.selectbox("Select Your Route", list(route_options.keys()))
selected_route_id = route_options[selected_label]

summary_df = get_route_passenger_summary(datasets, selected_route_id)

if summary_df.empty:
    st.info("No bus observations found for this route.")
    st.stop()

# Optional stop search / filter
stop_choices = ["All Stops on Route"] + sorted(
    summary_df["stop_id"].astype(str).unique().tolist()
)
selected_stop = st.selectbox("Filter by Boarding Stop", stop_choices)

view_df = (
    summary_df
    if selected_stop == "All Stops on Route"
    else summary_df[summary_df["stop_id"].astype(str) == selected_stop]
)

# Top passenger KPIs
avg_occ_pct = view_df["crowding_percentage"].mean()
worst_level = view_df.sort_values("crowding_percentage", ascending=False)["crowding_level"].iloc[0]
est_delay = (
    view_df["observed_delay_min"].dropna().mean()
    if "observed_delay_min" in view_df.columns and view_df["observed_delay_min"].notna().any()
    else view_df["propagated_delay"].mean()
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Buses on Route", int(view_df["bus_id"].nunique()))
c2.metric("Average Occupancy", f"{avg_occ_pct:.1f}%")
c3.metric("Peak Crowding Level", worst_level)
c4.metric("Estimated Delay", f"{est_delay:.1f} min")

st.success(f"**Travel Guidance:** {travel_advice(worst_level, est_delay)}")

st.divider()

left, right = st.columns(2)
with left:
    st.plotly_chart(plot_bus_occupancy(view_df), use_container_width=True)
with right:
    first_bus = view_df["bus_id"].iloc[0]
    bus_seq = summary_df[summary_df["bus_id"] == first_bus].copy()
    if "name" in bus_seq.columns:
        bus_seq["stop_label"] = bus_seq["stop_id"].astype(str) + " (" + bus_seq["name"].fillna("").astype(str) + ")"
    st.plotly_chart(plot_delay_propagation(bus_seq), use_container_width=True)

st.subheader("Bus & Stop Schedule Details")
cols = [
    c for c in [
        "bus_id", "stop_id", "name", "scheduled_arrival", "actual_arrival",
        "observed_delay_min", "occupancy", "capacity",
        "crowding_percentage", "crowding_level", "propagated_delay",
    ] if c in view_df.columns
]
st.dataframe(view_df[cols], use_container_width=True)

if not stops_df.empty:
    with st.expander("Stop Information Directory"):
        st.dataframe(stops_df, use_container_width=True)

st.divider()
st.caption("CrowdRipple | Passenger Information Portal")
