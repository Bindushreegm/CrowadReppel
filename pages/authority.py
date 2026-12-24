"""CrowdRipple — Authority Dashboard (Member 5 Integration)."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src.crowd_delay import (
    calculate_crowd_related_delays,
    compare_crowd_delay_scenarios,
)
from src.crowding import identify_crowded_buses, identify_crowded_stops
from src.data_loader import EXPECTED_COLUMNS, load_and_check_columns
from src.data_validation import validate_data
from src.delay_analysis import calculate_delay
from src.demo_data import (
    check_uploaded_columns,
    get_simulated_datasets,
    load_initial_datasets,
    passenger_counts_to_records,
)
from src.propagation import propagate_delay
from src.visualization import (
    plot_bus_occupancy,
    plot_crowded_stops,
    plot_crowding_distribution,
    plot_delay_by_stop,
    plot_delay_propagation,
    plot_intervention_comparison,
    plot_scenario_averages,
    plot_scheduled_vs_actual,
)

st.set_page_config(
    page_title="CrowdRipple | Authority Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- MODERN CONTROL-CENTRE STYLING ----------------

st.markdown("""
<style>
.block-container {
    padding-top: 1.4rem;
    padding-bottom: 2rem;
    max-width: 1320px;
}

/* Header Banner */
.dash-header {
    background: linear-gradient(135deg, #132038 0%, #1a2d4d 60%, #142642 100%);
    border: 1px solid #294066;
    border-radius: 16px;
    padding: 20px 26px;
    margin-bottom: 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
}
.dash-title {
    margin: 0;
    font-size: 1.75rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
}
.dash-subtitle {
    margin: 4px 0 0 0;
    font-size: 0.92rem;
    color: #94a3b8;
}
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.02em;
}
.status-demo {
    background: rgba(250, 204, 21, 0.14);
    border: 1px solid rgba(250, 204, 21, 0.45);
    color: #fde047;
}
.status-live {
    background: rgba(52, 211, 153, 0.14);
    border: 1px solid rgba(52, 211, 153, 0.45);
    color: #6ee7b7;
}

/* Metric Cards — clean sizing so labels/values never clip */
[data-testid="stMetric"] {
    background: linear-gradient(180deg, #162238 0%, #111b2e 100%);
    border: 1px solid #263854;
    border-radius: 14px;
    padding: 16px 18px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.22);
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

/* Sleek Pill-Style Horizontal Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: #111b2e;
    padding: 6px;
    border-radius: 14px;
    border: 1px solid #24344f;
    margin-bottom: 18px;
}
.stTabs [data-baseweb="tab"] {
    height: 44px;
    border-radius: 10px;
    padding: 0 18px;
    font-weight: 600;
    font-size: 0.92rem;
    color: #94a3b8;
    background-color: transparent;
    border: 1px solid transparent;
    transition: all 0.15s ease;
}
.stTabs [data-baseweb="tab"]:hover {
    color: #f8fafc;
    background-color: rgba(56, 189, 248, 0.08);
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(56, 189, 248, 0.22), rgba(59, 130, 246, 0.18)) !important;
    color: #ffffff !important;
    border: 1px solid rgba(56, 189, 248, 0.55) !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none;
}

/* Chart / Section Container Cards */
.section-card {
    background: #121d31;
    border: 1px solid #24344f;
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 14px;
}
.section-card h4 {
    margin: 0 0 6px 0;
    color: #f8fafc;
    font-size: 1.02rem;
}
.section-card p {
    margin: 0;
    color: #94a3b8;
    font-size: 0.88rem;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION DATA ----------------

if "datasets" not in st.session_state:
    datasets, source_label = load_initial_datasets()
    st.session_state["datasets"] = datasets
    st.session_state["data_source_label"] = source_label

datasets: dict[str, pd.DataFrame] = st.session_state["datasets"]
source_label: str = st.session_state.get("data_source_label", "Simulated demonstration dataset")
is_simulated = "simulated" in source_label.lower()

# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("### 🚌 CrowdRipple")
    st.caption("Ballari Smart Transport Intelligence")
    st.divider()

    st.markdown("**Navigation**")
    st.page_link("app.py", label="Home", icon="🏠", width="stretch")
    st.page_link("pages/passenger.py", label="Passenger Portal", icon="👥", width="stretch")
    st.page_link("pages/authority.py", label="Authority Dashboard", icon="📊", width="stretch")

    st.divider()
    st.markdown("**Global Filter**")
    all_route_ids = (
        sorted(datasets["routes"]["route_id"].dropna().astype(str).unique().tolist())
        if not datasets["routes"].empty and "route_id" in datasets["routes"].columns
        else []
    )
    global_route = st.selectbox("Route Scope", ["All Routes"] + all_route_ids)

    st.divider()
    st.markdown("**Active Dataset**")
    st.caption(source_label)
    st.caption(
        f"Stops: {len(datasets['stops'])} · Routes: {len(datasets['routes'])} · "
        f"Counts: {len(datasets['passenger_counts'])}"
    )

# ---------------- TOP BANNER ----------------

pill_class = "status-demo" if is_simulated else "status-live"
pill_text = "● DEMO MODE · SIMULATED DATA" if is_simulated else "● ACTIVE CSV DATASET"

st.markdown(
    f"""
    <div class="dash-header">
        <div>
            <h1 class="dash-title">📊 Transport Authority Control Centre</h1>
            <p class="dash-subtitle">Real-time crowding analytics, delay propagation modeling, and intervention simulation</p>
        </div>
        <span class="status-pill {pill_class}">{pill_text}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------- SHARED ANALYTICS PIPELINE ----------------

pc_df = datasets["passenger_counts"]
routes_df = datasets["routes"]
stops_df = datasets["stops"]
events_df = datasets["bus_events"]

if global_route != "All Routes":
    pc_df = pc_df[pc_df["route_id"].astype(str) == global_route] if "route_id" in pc_df.columns else pc_df
    events_df = events_df[events_df["route_id"].astype(str) == global_route] if "route_id" in events_df.columns else events_df

stop_name_map = (
    dict(zip(stops_df["stop_id"].astype(str), stops_df["name"].astype(str)))
    if not stops_df.empty and {"stop_id", "name"}.issubset(stops_df.columns)
    else {}
)

records = passenger_counts_to_records(pc_df)

# Member 2: Crowding & Occupancy
crowded_buses_df = pd.DataFrame()
crowded_stops_df = pd.DataFrame()
if records:
    try:
        crowded_buses_df = pd.DataFrame(identify_crowded_buses(records))
        crowded_stops_df = pd.DataFrame(identify_crowded_stops(records))
        if not crowded_stops_df.empty:
            crowded_stops_df["stop_name"] = crowded_stops_df["stop_id"].map(
                lambda sid: stop_name_map.get(str(sid), str(sid))
            )
            crowded_stops_df["stop_label"] = (
                crowded_stops_df["stop_id"].astype(str) + " · " + crowded_stops_df["stop_name"]
            )
    except Exception as exc:
        st.error(f"Crowding calculation error: {exc}")

# Member 3: Scheduled vs Actual Arrival Delay
events_with_delay = pd.DataFrame()
if not events_df.empty and {"scheduled_arrival", "actual_arrival"}.issubset(events_df.columns):
    events_with_delay = events_df.copy()
    delays = []
    for _, ev in events_with_delay.iterrows():
        try:
            delays.append(calculate_delay(str(ev["scheduled_arrival"]), str(ev["actual_arrival"])))
        except Exception:
            delays.append(None)
    events_with_delay["arrival_delay_min"] = delays

available_buses = (
    sorted(pc_df["bus_id"].dropna().astype(str).unique().tolist())
    if not pc_df.empty and "bus_id" in pc_df.columns
    else []
)

# ---------------- TOP-LEVEL HORIZONTAL TABS ----------------

tab_overview, tab_crowding, tab_delay, tab_sim, tab_data = st.tabs([
    "📊 Overview",
    "👥 Crowding Analysis",
    "⏱️ Delay Analysis",
    "⚡ Intervention Simulation",
    "🗂️ Data Management",
])


# ==============================================================================
# TAB 1: A. OVERVIEW
# ==============================================================================
with tab_overview:
    num_buses = len(available_buses)
    num_routes = (
        1 if global_route != "All Routes"
        else (
            int(routes_df["route_id"].nunique())
            if not routes_df.empty and "route_id" in routes_df.columns
            else (int(pc_df["route_id"].nunique()) if not pc_df.empty and "route_id" in pc_df.columns else 0)
        )
    )
    high_crowding_obs = (
        int(crowded_buses_df["crowding_level"].isin(["High", "Very high", "Over capacity"]).sum())
        if not crowded_buses_df.empty
        else 0
    )
    delayed_bus_obs = (
        int((events_with_delay["arrival_delay_min"] > 0).sum())
        if not events_with_delay.empty and "arrival_delay_min" in events_with_delay.columns
        else 0
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Buses Tracked", num_buses)
    c2.metric("Active Routes", num_routes)
    c3.metric("High Crowding", high_crowding_obs)
    c4.metric("Delayed Events", delayed_bus_obs)

    st.write("")

    if crowded_buses_df.empty:
        st.info("No passenger count observations loaded yet. Upload CSVs in the **Data Management** tab.")
    else:
        left, right = st.columns(2, gap="medium")
        with left:
            st.plotly_chart(plot_bus_occupancy(crowded_buses_df), theme=None, width="stretch", key="overview_occupancy")
        with right:
            if not events_with_delay.empty and events_with_delay["arrival_delay_min"].notna().any():
                st.plotly_chart(
                    plot_scheduled_vs_actual(events_with_delay.dropna(subset=["arrival_delay_min"])),
                    theme=None,
                    width="stretch",
                    key="overview_sched_vs_actual",
                )
            else:
                st.plotly_chart(plot_crowding_distribution(crowded_buses_df), theme=None, width="stretch", key="overview_crowd_dist")

        with st.expander("📋 View Loaded Passenger Observations", expanded=False):
            st.dataframe(crowded_buses_df, width="stretch")


# ==============================================================================
# TAB 2: B. CROWDING ANALYSIS
# ==============================================================================
with tab_crowding:
    if crowded_buses_df.empty:
        st.info("No passenger count data available. Upload `passenger_counts.csv` in **Data Management**.")
    else:
        avg_occ = crowded_buses_df["crowding_percentage"].mean()
        peak_occ = crowded_buses_df["crowding_percentage"].max()
        top_stop = crowded_stops_df.iloc[0]["stop_label"] if not crowded_stops_df.empty else "N/A"

        k1, k2, k3 = st.columns(3)
        k1.metric("Avg Occupancy", f"{avg_occ:.1f}%")
        k2.metric("Peak Occupancy", f"{peak_occ:.1f}%")
        k3.metric("Busiest Stop", str(top_stop).split(" · ")[0])

        st.write("")
        st.plotly_chart(plot_bus_occupancy(crowded_buses_df), theme=None, width="stretch", key="crowding_occupancy")

        col1, col2 = st.columns(2, gap="medium")
        with col1:
            st.plotly_chart(plot_crowding_distribution(crowded_buses_df), theme=None, width="stretch", key="crowding_dist")
        with col2:
            if not crowded_stops_df.empty:
                st.plotly_chart(plot_crowded_stops(crowded_stops_df), theme=None, width="stretch", key="crowding_stops")

        t1, t2 = st.columns([3, 2], gap="medium")
        with t1:
            st.subheader("Crowding Classification")
            display_cols = [
                c for c in [
                    "bus_id", "route_id", "stop_id", "observation_time",
                    "boarding", "alighting", "occupancy", "capacity",
                    "crowding_percentage", "crowding_level",
                ] if c in crowded_buses_df.columns
            ]
            st.dataframe(crowded_buses_df[display_cols], width="stretch")
        with t2:
            st.subheader("Crowded Stop Ranking")
            if not crowded_stops_df.empty:
                st.dataframe(
                    crowded_stops_df[["stop_id", "stop_name", "total_boarding"]],
                    width="stretch",
                )


# ==============================================================================
# TAB 3: C. DELAY ANALYSIS
# ==============================================================================
with tab_delay:
    st.subheader("Scheduled vs. Actual Arrival")
    if not events_with_delay.empty and events_with_delay["arrival_delay_min"].notna().any():
        valid_ev = events_with_delay.dropna(subset=["arrival_delay_min"])
        c1, c2, c3 = st.columns(3)
        c1.metric("Avg Arrival Delay", f"{valid_ev['arrival_delay_min'].mean():.2f} min")
        c2.metric("Max Arrival Delay", f"{valid_ev['arrival_delay_min'].max():.2f} min")
        c3.metric("On-Time Arrivals", int((valid_ev["arrival_delay_min"] <= 0).sum()))

        st.write("")
        st.plotly_chart(plot_scheduled_vs_actual(valid_ev), theme=None, width="stretch", key="delay_sched_vs_actual")
        with st.expander("📋 Scheduled vs. Actual Arrival Table", expanded=False):
            st.dataframe(
                valid_ev[[
                    c for c in [
                        "bus_id", "route_id", "stop_id",
                        "scheduled_arrival", "actual_arrival", "arrival_delay_min",
                    ] if c in valid_ev.columns
                ]],
                width="stretch",
            )
    else:
        st.info("Scheduled vs. actual arrival timestamps are not available in `bus_events.csv`.")

    st.divider()
    st.subheader("Delay by Stop & Propagation Model")

    if not available_buses:
        st.info("No bus observations available for delay propagation analysis.")
    else:
        ctrl1, ctrl2, ctrl3, ctrl4 = st.columns(4)
        selected_bus = ctrl1.selectbox("Select Bus", available_buses, key="delay_bus")
        initial_delay = ctrl2.number_input("Initial Delay (min)", min_value=0.0, max_value=60.0, value=3.0, step=0.5)
        scheduled_dwell = ctrl3.number_input("Scheduled Dwell (min)", min_value=0.0, max_value=15.0, value=1.0, step=0.5)
        recovery_per_stop = ctrl4.number_input("Recovery / Stop (min)", min_value=0.0, max_value=10.0, value=0.5, step=0.25)

        bus_records = passenger_counts_to_records(pc_df[pc_df["bus_id"].astype(str) == selected_bus])
        try:
            prop_results = calculate_crowd_related_delays(
                data=bus_records,
                initial_delay=initial_delay,
                scheduled_dwell=scheduled_dwell,
                recovery_per_stop=recovery_per_stop,
            )
            prop_df = pd.DataFrame(prop_results)
            prop_df["stop_label"] = prop_df["stop_id"].map(
                lambda sid: f"{sid} ({stop_name_map.get(str(sid), sid)[:16]})"
            )

            col_left, col_right = st.columns(2, gap="medium")
            with col_left:
                st.plotly_chart(
                    plot_delay_by_stop(prop_df, value_col="additional_delay", title="Service Delay by Stop (min)"),
                    theme=None,
                    width="stretch",
                    key="delay_by_stop",
                )
            with col_right:
                st.plotly_chart(plot_delay_propagation(prop_df), theme=None, width="stretch", key="delay_propagation")

            with st.expander("📋 Stop-by-Stop Propagation Details", expanded=False):
                st.dataframe(
                    prop_df[[
                        c for c in [
                            "bus_id", "stop_id", "boarding", "alighting",
                            "occupancy", "crowding_level", "passenger_service_time",
                            "additional_delay", "propagated_delay",
                        ] if c in prop_df.columns
                    ]],
                    width="stretch",
                )
        except Exception as exc:
            st.error(f"Delay propagation error: {exc}")


# ==============================================================================
# TAB 4: D. INTERVENTION SIMULATION
# ==============================================================================
with tab_sim:
    st.markdown(
        """
        <div class="section-card">
            <h4>Operational Intervention Simulator</h4>
            <p>Compare <b>Normal Operation</b> against deploying an <b>Additional Bus</b> (reducing boarding delay)
            and <b>Dispatch Adjustment</b> (improving initial schedule adherence and per-stop recovery).</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not available_buses:
        st.info("No bus observations available to simulate interventions.")
    else:
        with st.container(border=True):
            p1, p2, p3, p4 = st.columns(4)
            sim_bus = p1.selectbox("Target Bus", available_buses, key="sim_bus")
            sim_initial_delay = p2.slider("Initial Delay (min)", 0.0, 20.0, 5.0, 0.5)
            sim_scheduled_dwell = p3.slider("Scheduled Dwell (min)", 0.5, 5.0, 1.0, 0.5)
            sim_recovery = p4.slider("Baseline Recovery (min)", 0.0, 3.0, 0.5, 0.25)

            s1, s2, s3 = st.columns(3)
            add_bus_reduction = s1.slider(
                "Additional Bus: Delay Reduction (%)",
                min_value=0,
                max_value=100,
                value=40,
            )
            dispatch_initial_reduction = s2.slider(
                "Dispatch: Initial Delay Reduction (%)",
                min_value=0,
                max_value=100,
                value=30,
            )
            dispatch_extra_recovery = s3.slider(
                "Dispatch: Extra Recovery / Stop (min)",
                min_value=0.0,
                max_value=3.0,
                value=0.5,
                step=0.25,
            )

        sim_records = passenger_counts_to_records(pc_df[pc_df["bus_id"].astype(str) == sim_bus])

        try:
            scenario_rows = compare_crowd_delay_scenarios(
                data=sim_records,
                initial_delay=sim_initial_delay,
                scheduled_dwell=sim_scheduled_dwell,
                recovery_per_stop=sim_recovery,
                reduction_fraction=add_bus_reduction / 100.0,
            )
            sim_df = pd.DataFrame(scenario_rows)
            sim_df["normal_delay"] = sim_df["baseline_delay"]
            sim_df["additional_bus_delay"] = sim_df["intervention_delay"]

            adjusted_initial = sim_initial_delay * (1 - dispatch_initial_reduction / 100.0)
            adjusted_recovery = sim_recovery + dispatch_extra_recovery
            dispatch_delays = propagate_delay(
                initial_delay=adjusted_initial,
                additional_delays=sim_df["additional_delay"].tolist(),
                recovery_per_stop=adjusted_recovery,
            )
            sim_df["dispatch_adjustment_delay"] = dispatch_delays
            sim_df["saved_additional_bus"] = sim_df["normal_delay"] - sim_df["additional_bus_delay"]
            sim_df["saved_dispatch_adjustment"] = sim_df["normal_delay"] - sim_df["dispatch_adjustment_delay"]
            sim_df["stop_label"] = sim_df["stop_id"].map(
                lambda sid: f"{sid} ({stop_name_map.get(str(sid), sid)[:14]})"
            )

            avg_normal = sim_df["normal_delay"].mean()
            avg_add_bus = sim_df["additional_bus_delay"].mean()
            avg_dispatch = sim_df["dispatch_adjustment_delay"].mean()

            k1, k2, k3 = st.columns(3)
            k1.metric("Normal Operation", f"{avg_normal:.2f} min")
            k2.metric(
                "Additional Bus",
                f"{avg_add_bus:.2f} min",
                delta=f"{avg_add_bus - avg_normal:.2f} min",
                delta_color="inverse",
            )
            k3.metric(
                "Dispatch Adjustment",
                f"{avg_dispatch:.2f} min",
                delta=f"{avg_dispatch - avg_normal:.2f} min",
                delta_color="inverse",
            )

            st.write("")
            summary_table = pd.DataFrame([
                {
                    "Short Name": "Normal",
                    "Scenario": "Normal Operation",
                    "Avg Delay (min)": round(avg_normal, 2),
                    "Peak Delay (min)": round(sim_df["normal_delay"].max(), 2),
                    "End-of-Route (min)": round(sim_df["normal_delay"].iloc[-1], 2),
                    "Avg Saved (min)": 0.0,
                },
                {
                    "Short Name": "Additional Bus",
                    "Scenario": f"Additional Bus ({add_bus_reduction}% reduction)",
                    "Avg Delay (min)": round(avg_add_bus, 2),
                    "Peak Delay (min)": round(sim_df["additional_bus_delay"].max(), 2),
                    "End-of-Route (min)": round(sim_df["additional_bus_delay"].iloc[-1], 2),
                    "Avg Saved (min)": round(avg_normal - avg_add_bus, 2),
                },
                {
                    "Short Name": "Dispatch Adjust.",
                    "Scenario": f"Dispatch Adjustment (-{dispatch_initial_reduction}% init, +{dispatch_extra_recovery}m rec)",
                    "Avg Delay (min)": round(avg_dispatch, 2),
                    "Peak Delay (min)": round(sim_df["dispatch_adjustment_delay"].max(), 2),
                    "End-of-Route (min)": round(sim_df["dispatch_adjustment_delay"].iloc[-1], 2),
                    "Avg Saved (min)": round(avg_normal - avg_dispatch, 2),
                },
            ])

            ch1, ch2 = st.columns([3, 2], gap="medium")
            with ch1:
                st.plotly_chart(plot_intervention_comparison(sim_df), theme=None, width="stretch", key="sim_comparison")
            with ch2:
                st.plotly_chart(plot_scenario_averages(summary_table), theme=None, width="stretch", key="sim_averages")
                st.dataframe(
                    summary_table.drop(columns=["Short Name"]),
                    width="stretch",
                    hide_index=True,
                )

            with st.expander("📋 Stop-by-Stop Simulation Breakdown", expanded=False):
                st.dataframe(
                    sim_df[[
                        "stop_id", "crowding_level", "additional_delay",
                        "normal_delay", "additional_bus_delay", "dispatch_adjustment_delay",
                        "saved_additional_bus", "saved_dispatch_adjustment",
                    ]],
                    width="stretch",
                )
            st.caption("Model-based estimates driven by selected parameters, not measured field outcomes.")
        except Exception as exc:
            st.error(f"Simulation error: {exc}")


# ==============================================================================
# TAB 5: E. DATA MANAGEMENT
# ==============================================================================
with tab_data:
    st.markdown(
        """
        <div class="section-card">
            <h4>CSV Upload & Data Quality Validation</h4>
            <p>Upload CrowdRipple datasets to verify required columns and run Member 1's automated data-quality checks.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("📁 Load from local data/ folder", width="stretch"):
            try:
                loaded = load_and_check_columns()
                st.session_state["datasets"] = loaded
                st.session_state["data_source_label"] = "Local data/ CSV directory"
                st.rerun()
            except Exception as exc:
                st.error(f"Could not load local data/ files: {exc}")
    with col_btn2:
        if st.button("🔄 Reset to Simulated Demo Dataset", width="stretch"):
            st.session_state["datasets"] = get_simulated_datasets()
            st.session_state["data_source_label"] = "Simulated demonstration dataset"
            st.rerun()

    st.write("")
    with st.container(border=True):
        u1, u2 = st.columns(2)
        up_stops = u1.file_uploader("Upload stops.csv", type=["csv"], key="up_stops")
        up_routes = u2.file_uploader("Upload routes.csv", type=["csv"], key="up_routes")
        u3, u4 = st.columns(2)
        up_pc = u3.file_uploader("Upload passenger_counts.csv", type=["csv"], key="up_pc")
        up_events = u4.file_uploader("Upload bus_events.csv", type=["csv"], key="up_events")

        uploaded_map = {
            "stops": up_stops,
            "routes": up_routes,
            "passenger_counts": up_pc,
            "bus_events": up_events,
        }

        if any(f is not None for f in uploaded_map.values()):
            if st.button("✅ Apply & Validate Uploaded CSVs", type="primary"):
                updated = {k: v.copy() for k, v in datasets.items()}
                schema_errors: list[str] = []

                for name, file_obj in uploaded_map.items():
                    if file_obj is not None:
                        try:
                            df = pd.read_csv(file_obj)
                            missing_cols = check_uploaded_columns(name, df)
                            if missing_cols:
                                schema_errors.append(
                                    f"{name}.csv is missing required columns: {missing_cols}"
                                )
                            else:
                                updated[name] = df
                        except Exception as exc:
                            schema_errors.append(f"Failed to read {name}.csv: {exc}")

                if schema_errors:
                    for err in schema_errors:
                        st.error(err)
                else:
                    st.session_state["datasets"] = updated
                    st.session_state["data_source_label"] = "Uploaded CSV dataset"
                    st.success("Uploaded CSVs applied successfully!")
                    st.rerun()

    st.write("")
    left_status, right_val = st.columns([3, 2], gap="medium")

    with left_status:
        st.subheader("Data Status")
        status_rows = []
        for name in EXPECTED_COLUMNS:
            df = datasets[name]
            status_col = "data_status" if "data_status" in df.columns else (
                "verification_status" if "verification_status" in df.columns else None
            )
            statuses = (
                ", ".join(sorted(df[status_col].dropna().astype(str).unique().tolist()))
                if status_col and not df.empty
                else "Empty"
            )
            missing_cols = check_uploaded_columns(name, df)
            status_rows.append({
                "Dataset": f"{name}.csv",
                "Rows": len(df),
                "Columns": len(df.columns),
                "Missing Cols": ", ".join(missing_cols) if missing_cols else "None",
                "Status": statuses,
            })
        st.dataframe(pd.DataFrame(status_rows), width="stretch", hide_index=True)

    with right_val:
        st.subheader("Validation Report")
        issues = validate_data(datasets)
        total_issues = sum(len(msgs) for msgs in issues.values())
        if total_issues == 0:
            st.success("All checks passed: 0 data-quality issues detected across all 4 datasets.")
        else:
            st.error(f"Validation detected {total_issues} issue(s):")
            for category, messages in issues.items():
                if messages:
                    with st.expander(f"{category.replace('_', ' ').title()} ({len(messages)})", expanded=True):
                        for msg in messages:
                            st.warning(msg)

    with st.expander("🔍 Preview Active Datasets", expanded=False):
        tab_s, tab_r, tab_p, tab_e = st.tabs(["stops.csv", "routes.csv", "passenger_counts.csv", "bus_events.csv"])
        tab_s.dataframe(datasets["stops"], width="stretch")
        tab_r.dataframe(datasets["routes"], width="stretch")
        tab_p.dataframe(datasets["passenger_counts"], width="stretch")
        tab_e.dataframe(datasets["bus_events"], width="stretch")

st.divider()
st.caption("CrowdRipple | Ballari Smart Transport Intelligence · Authority Control Centre")
