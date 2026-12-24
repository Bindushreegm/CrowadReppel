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
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.block-container {
    padding-top: 1.4rem;
    max-width: 1280px;
}
.dash-header {
    background: linear-gradient(135deg, #132038 0%, #1a2d4d 60%, #142642 100%);
    border: 1px solid #294066;
    border-radius: 16px;
    padding: 20px 26px;
    margin-bottom: 18px;
}
.dash-title {
    margin: 0;
    font-size: 1.75rem;
    font-weight: 800;
    color: #ffffff;
}
.dash-subtitle {
    margin: 4px 0 0 0;
    font-size: 0.92rem;
    color: #94a3b8;
}
[data-testid="stMetric"] {
    background: linear-gradient(180deg, #162238 0%, #111b2e 100%);
    border: 1px solid #263854;
    border-radius: 14px;
    padding: 16px 18px;
}
[data-testid="stMetricLabel"] {
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    color: #94a3b8 !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
[data-testid="stMetricValue"] {
    font-size: 1.65rem !important;
    font-weight: 700 !important;
    color: #f8fafc !important;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: #111b2e;
    padding: 6px;
    border-radius: 14px;
    border: 1px solid #24344f;
    margin-bottom: 16px;
}
.stTabs [data-baseweb="tab"] {
    height: 42px;
    border-radius: 10px;
    padding: 0 18px;
    font-weight: 600;
    color: #94a3b8;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(56, 189, 248, 0.22), rgba(59, 130, 246, 0.18)) !important;
    color: #ffffff !important;
    border: 1px solid rgba(56, 189, 248, 0.55) !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none;
}
</style>
""", unsafe_allow_html=True)

if "datasets" not in st.session_state:
    datasets, source_label = load_initial_datasets()
    st.session_state["datasets"] = datasets
    st.session_state["data_source_label"] = source_label

datasets = st.session_state["datasets"]
source_label = st.session_state.get("data_source_label", "Simulated demonstration dataset")

with st.sidebar:
    st.markdown("### 🚌 CrowdRipple")
    st.caption("Passenger Information Portal")
    st.divider()
    st.page_link("app.py", label="Home", icon="🏠", width="stretch")
    st.page_link("pages/passenger.py", label="Passenger Portal", icon="👥", width="stretch")
    st.page_link("pages/authority.py", label="Authority Dashboard", icon="📊", width="stretch")
    st.divider()
    st.caption(f"Dataset: {source_label}")

st.markdown("""
<div class="dash-header">
    <h1 class="dash-title">👥 Passenger Portal</h1>
    <p class="dash-subtitle">Check bus crowding levels, stop details, and estimated arrival delays before travelling</p>
</div>
""", unsafe_allow_html=True)

routes_df = datasets["routes"]
stops_df = datasets["stops"]

if routes_df.empty:
    st.warning("No routes are currently loaded. Please load or upload datasets in the Authority Dashboard.")
    st.stop()

f1, f2 = st.columns([2, 1])
route_options = {
    f"{row['route_id']} — {row.get('route_name', row['route_id'])}": str(row["route_id"])
    for _, row in routes_df.iterrows()
}
selected_label = f1.selectbox("Select Route", list(route_options.keys()))
selected_route_id = route_options[selected_label]

summary_df = get_route_passenger_summary(datasets, selected_route_id)
if summary_df.empty:
    st.info("No bus observations found for this route.")
    st.stop()

stop_choices = ["All Stops on Route"] + sorted(summary_df["stop_id"].astype(str).unique().tolist())
selected_stop = f2.selectbox("Boarding Stop", stop_choices)

view_df = (
    summary_df
    if selected_stop == "All Stops on Route"
    else summary_df[summary_df["stop_id"].astype(str) == selected_stop]
)

avg_occ_pct = view_df["crowding_percentage"].mean()
worst_level = view_df.sort_values("crowding_percentage", ascending=False)["crowding_level"].iloc[0]
est_delay = (
    view_df["observed_delay_min"].dropna().mean()
    if "observed_delay_min" in view_df.columns and view_df["observed_delay_min"].notna().any()
    else view_df["propagated_delay"].mean()
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Buses on Route", int(view_df["bus_id"].nunique()))
c2.metric("Avg Occupancy", f"{avg_occ_pct:.1f}%")
c3.metric("Peak Crowding", worst_level)
c4.metric("Est. Delay", f"{est_delay:.1f} min")

st.info(f"**Travel Guidance:** {travel_advice(worst_level, est_delay)}")

tab_charts, tab_schedule, tab_stops = st.tabs([
    "📈 Crowding & Delay Outlook",
    "🕒 Bus & Stop Schedule",
    "📍 Stop Directory",
])

with tab_charts:
    left, right = st.columns(2, gap="medium")
    with left:
        st.plotly_chart(plot_bus_occupancy(view_df), theme=None, width="stretch")
    with right:
        first_bus = view_df["bus_id"].iloc[0]
        bus_seq = summary_df[summary_df["bus_id"] == first_bus].copy()
        if "name" in bus_seq.columns:
            bus_seq["stop_label"] = bus_seq["stop_id"].astype(str) + " (" + bus_seq["name"].fillna("").astype(str).str.slice(0, 14) + ")"
        st.plotly_chart(plot_delay_propagation(bus_seq), theme=None, width="stretch")

with tab_schedule:
    cols = [
        c for c in [
            "bus_id", "stop_id", "name", "scheduled_arrival", "actual_arrival",
            "observed_delay_min", "occupancy", "capacity",
            "crowding_percentage", "crowding_level", "propagated_delay",
        ] if c in view_df.columns
    ]
    st.dataframe(view_df[cols], width="stretch", hide_index=True)

with tab_stops:
    if not stops_df.empty:
        st.dataframe(stops_df, width="stretch", hide_index=True)
    else:
        st.info("No stop directory records loaded.")

st.divider()
st.caption("CrowdRipple | Passenger Information Portal")
