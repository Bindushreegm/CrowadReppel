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
    plot_scheduled_vs_actual,
)

st.set_page_config(
    page_title="CrowdRipple | Authority Dashboard",
    page_icon="📊",
    layout="wide",
)

# ---------------- STYLING ----------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1220;
    color: #f1f5f9;
}
[data-testid="stMetric"] {
    background: #172338;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #293950;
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

# ---------------- HEADER ----------------

st.title("🚌 CrowdRipple — Authority Control Centre")
st.caption("Ballari City | Smart Public Transport Intelligence & Operational Simulation")

if "simulated" in source_label.lower():
    st.warning(
        "DEMO MODE: Currently displaying simulated transport data (`data_status=simulated`). "
        "Upload verified CSV datasets in **Data Management** to analyze real observations."
    )
else:
    st.success(f"Active Dataset: {source_label}")

# ---------------- SIDEBAR NAVIGATION ----------------

st.sidebar.title("CONTROL CENTRE")
st.sidebar.page_link("app.py", label="Home", icon="🏠")
st.sidebar.page_link("pages/passenger.py", label="Passenger Portal", icon="👥")
st.sidebar.divider()

section = st.sidebar.radio(
    "Dashboard Sections",
    [
        "A. Overview",
        "B. Crowding Analysis",
        "C. Delay Analysis",
        "D. Intervention Simulation",
        "E. Data Management",
    ],
)

st.sidebar.divider()
st.sidebar.caption(f"Dataset: {source_label}")

# ---------------- SHARED ANALYTICS PIPELINE ----------------

pc_df = datasets["passenger_counts"]
routes_df = datasets["routes"]
stops_df = datasets["stops"]
events_df = datasets["bus_events"]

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
                crowded_stops_df["stop_id"].astype(str) + " — " + crowded_stops_df["stop_name"]
            )
    except Exception as exc:
        st.error(f"Crowding calculation error: {exc}")

# Member 3: Scheduled vs Actual Arrival Delay (where available in bus_events)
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

# Helper to pick a single bus trip for sequential delay propagation / simulation
available_buses = (
    sorted(pc_df["bus_id"].dropna().astype(str).unique().tolist())
    if not pc_df.empty and "bus_id" in pc_df.columns
    else []
)


# ==============================================================================
# A. OVERVIEW
# ==============================================================================
if section == "A. Overview":
    st.header("A. City Transport Overview")

    num_buses = len(available_buses)
    num_routes = (
        int(routes_df["route_id"].nunique())
        if not routes_df.empty and "route_id" in routes_df.columns
        else (int(pc_df["route_id"].nunique()) if not pc_df.empty and "route_id" in pc_df.columns else 0)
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
    c1.metric("Buses in Dataset", num_buses)
    c2.metric("Routes in Dataset", num_routes)
    c3.metric("High-Crowding Observations", high_crowding_obs)
    c4.metric("Delayed Bus Observations", delayed_bus_obs)

    st.divider()

    if crowded_buses_df.empty:
        st.info("No passenger count observations loaded yet. Upload CSVs in **E. Data Management**.")
    else:
        left, right = st.columns(2)
        with left:
            st.plotly_chart(plot_bus_occupancy(crowded_buses_df), use_container_width=True)
        with right:
            if not events_with_delay.empty and events_with_delay["arrival_delay_min"].notna().any():
                st.plotly_chart(plot_scheduled_vs_actual(events_with_delay.dropna(subset=["arrival_delay_min"])), use_container_width=True)
            else:
                st.plotly_chart(plot_crowding_distribution(crowded_buses_df), use_container_width=True)

        st.subheader("Loaded Passenger Observations")
        st.dataframe(crowded_buses_df, use_container_width=True)


# ==============================================================================
# B. CROWDING ANALYSIS
# ==============================================================================
elif section == "B. Crowding Analysis":
    st.header("B. Crowding Analysis")

    if crowded_buses_df.empty:
        st.info("No passenger count data available. Upload `passenger_counts.csv` in **E. Data Management**.")
    else:
        route_filter = st.selectbox(
            "Filter by Route",
            ["All Routes"] + sorted(crowded_buses_df["route_id"].astype(str).unique().tolist()),
        )
        filtered_df = (
            crowded_buses_df
            if route_filter == "All Routes"
            else crowded_buses_df[crowded_buses_df["route_id"].astype(str) == route_filter]
        )

        st.plotly_chart(plot_bus_occupancy(filtered_df), use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(plot_crowding_distribution(filtered_df), use_container_width=True)
        with col2:
            filtered_stops = pd.DataFrame(identify_crowded_stops(filtered_df.to_dict("records")))
            if not filtered_stops.empty:
                filtered_stops["stop_name"] = filtered_stops["stop_id"].map(
                    lambda sid: stop_name_map.get(str(sid), str(sid))
                )
                filtered_stops["stop_label"] = (
                    filtered_stops["stop_id"].astype(str) + " — " + filtered_stops["stop_name"]
                )
                st.plotly_chart(plot_crowded_stops(filtered_stops), use_container_width=True)

        st.subheader("Crowding Classification Table")
        display_cols = [
            c for c in [
                "bus_id", "route_id", "stop_id", "observation_time",
                "boarding", "alighting", "occupancy", "capacity",
                "crowding_percentage", "crowding_level",
            ] if c in filtered_df.columns
        ]
        st.dataframe(filtered_df[display_cols], use_container_width=True)

        st.subheader("Crowded Stop Identification")
        if not filtered_stops.empty:
            st.dataframe(
                filtered_stops[["stop_id", "stop_name", "total_boarding"]],
                use_container_width=True,
            )


# ==============================================================================
# C. DELAY ANALYSIS
# ==============================================================================
elif section == "C. Delay Analysis":
    st.header("C. Delay Analysis")

    # 1. Scheduled vs Actual Arrival (where available)
    st.subheader("1. Scheduled vs. Actual Arrival")
    if not events_with_delay.empty and events_with_delay["arrival_delay_min"].notna().any():
        valid_ev = events_with_delay.dropna(subset=["arrival_delay_min"])
        c1, c2, c3 = st.columns(3)
        c1.metric("Average Arrival Delay", f"{valid_ev['arrival_delay_min'].mean():.2f} min")
        c2.metric("Maximum Arrival Delay", f"{valid_ev['arrival_delay_min'].max():.2f} min")
        c3.metric("On-Time Observations", int((valid_ev["arrival_delay_min"] <= 0).sum()))

        st.plotly_chart(plot_scheduled_vs_actual(valid_ev), use_container_width=True)
        st.dataframe(
            valid_ev[[
                c for c in [
                    "bus_id", "route_id", "stop_id",
                    "scheduled_arrival", "actual_arrival", "arrival_delay_min",
                ] if c in valid_ev.columns
            ]],
            use_container_width=True,
        )
    else:
        st.info("Scheduled vs. actual arrival timestamps are not available in `bus_events.csv`.")

    st.divider()

    # 2. Delay by Stop & 3. Delay Propagation Chart (Member 3)
    st.subheader("2. Delay by Stop & Delay Propagation")
    if not available_buses:
        st.info("No bus observations available for delay propagation analysis.")
    else:
        ctrl1, ctrl2, ctrl3, ctrl4 = st.columns(4)
        selected_bus = ctrl1.selectbox("Select Bus", available_buses)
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
                lambda sid: f"{sid} ({stop_name_map.get(str(sid), sid)})"
            )

            col_left, col_right = st.columns(2)
            with col_left:
                st.plotly_chart(
                    plot_delay_by_stop(prop_df, value_col="additional_delay", title="Additional Passenger-Service Delay by Stop"),
                    use_container_width=True,
                )
            with col_right:
                st.plotly_chart(plot_delay_propagation(prop_df), use_container_width=True)

            st.dataframe(
                prop_df[[
                    c for c in [
                        "bus_id", "stop_id", "boarding", "alighting",
                        "occupancy", "crowding_level", "passenger_service_time",
                        "additional_delay", "propagated_delay",
                    ] if c in prop_df.columns
                ]],
                use_container_width=True,
            )
        except Exception as exc:
            st.error(f"Delay propagation error: {exc}")


# ==============================================================================
# D. INTERVENTION SIMULATION
# ==============================================================================
elif section == "D. Intervention Simulation":
    st.header("D. Intervention Simulation")
    st.write(
        "Compare **Normal Operation** against an **Additional Bus Scenario** "
        "(splits boarding demand, reducing passenger-service delay) and a "
        "**Dispatch Adjustment Scenario** (headway & recovery tuning)."
    )

    if not available_buses:
        st.info("No bus observations available to simulate interventions.")
    else:
        p1, p2, p3, p4 = st.columns(4)
        sim_bus = p1.selectbox("Target Bus", available_buses, key="sim_bus")
        sim_initial_delay = p2.slider("Initial Delay (min)", 0.0, 20.0, 5.0, 0.5)
        sim_scheduled_dwell = p3.slider("Scheduled Dwell (min)", 0.5, 5.0, 1.0, 0.5)
        sim_recovery = p4.slider("Baseline Recovery / Stop (min)", 0.0, 3.0, 0.5, 0.25)

        st.subheader("Scenario Parameters")
        s1, s2, s3 = st.columns(3)
        add_bus_reduction = s1.slider(
            "Additional Bus: Service-Delay Reduction (%)",
            min_value=0,
            max_value=100,
            value=40,
            help="Estimated reduction in per-bus additional boarding/alighting delay when deploying an extra bus.",
        )
        dispatch_initial_reduction = s2.slider(
            "Dispatch Adjustment: Initial Delay Reduction (%)",
            min_value=0,
            max_value=100,
            value=30,
            help="Estimated reduction in starting delay through schedule/dispatch alignment.",
        )
        dispatch_extra_recovery = s3.slider(
            "Dispatch Adjustment: Extra Recovery / Stop (min)",
            min_value=0.0,
            max_value=3.0,
            value=0.5,
            step=0.25,
            help="Additional schedule buffer/recovery gained per stop under adjusted dispatch.",
        )

        sim_records = passenger_counts_to_records(pc_df[pc_df["bus_id"].astype(str) == sim_bus])

        try:
            # 1 & 2: Normal Operation + Additional Bus Scenario via Member 3's compare_crowd_delay_scenarios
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

            # 3: Dispatch Adjustment Scenario via Member 3's propagate_delay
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
                lambda sid: f"{sid} ({stop_name_map.get(str(sid), sid)})"
            )

            # Summary KPIs
            avg_normal = sim_df["normal_delay"].mean()
            avg_add_bus = sim_df["additional_bus_delay"].mean()
            avg_dispatch = sim_df["dispatch_adjustment_delay"].mean()

            k1, k2, k3 = st.columns(3)
            k1.metric("Normal Operation (Avg Delay)", f"{avg_normal:.2f} min")
            k2.metric(
                "Additional Bus Scenario (Avg Delay)",
                f"{avg_add_bus:.2f} min",
                delta=f"{avg_add_bus - avg_normal:.2f} min",
                delta_color="inverse",
            )
            k3.metric(
                "Dispatch Adjustment (Avg Delay)",
                f"{avg_dispatch:.2f} min",
                delta=f"{avg_dispatch - avg_normal:.2f} min",
                delta_color="inverse",
            )

            st.plotly_chart(plot_intervention_comparison(sim_df), use_container_width=True)

            st.subheader("Comparison of Estimated Results")
            summary_table = pd.DataFrame([
                {
                    "Scenario": "Normal Operation",
                    "Avg Delay (min)": round(avg_normal, 2),
                    "Peak Delay (min)": round(sim_df["normal_delay"].max(), 2),
                    "End-of-Route Delay (min)": round(sim_df["normal_delay"].iloc[-1], 2),
                    "Avg Delay Saved vs. Normal (min)": 0.0,
                },
                {
                    "Scenario": f"Additional Bus ({add_bus_reduction}% delay reduction)",
                    "Avg Delay (min)": round(avg_add_bus, 2),
                    "Peak Delay (min)": round(sim_df["additional_bus_delay"].max(), 2),
                    "End-of-Route Delay (min)": round(sim_df["additional_bus_delay"].iloc[-1], 2),
                    "Avg Delay Saved vs. Normal (min)": round(avg_normal - avg_add_bus, 2),
                },
                {
                    "Scenario": f"Dispatch Adjustment (-{dispatch_initial_reduction}% init, +{dispatch_extra_recovery}m recovery)",
                    "Avg Delay (min)": round(avg_dispatch, 2),
                    "Peak Delay (min)": round(sim_df["dispatch_adjustment_delay"].max(), 2),
                    "End-of-Route Delay (min)": round(sim_df["dispatch_adjustment_delay"].iloc[-1], 2),
                    "Avg Delay Saved vs. Normal (min)": round(avg_normal - avg_dispatch, 2),
                },
            ])
            st.dataframe(summary_table, use_container_width=True)

            st.subheader("Stop-by-Stop Simulation Breakdown")
            st.dataframe(
                sim_df[[
                    "stop_id", "crowding_level", "additional_delay",
                    "normal_delay", "additional_bus_delay", "dispatch_adjustment_delay",
                    "saved_additional_bus", "saved_dispatch_adjustment",
                ]],
                use_container_width=True,
            )
            st.caption(
                "Note: Intervention outputs are model-based estimates driven by the selected parameters, "
                "not measured field outcomes."
            )
        except Exception as exc:
            st.error(f"Simulation error: {exc}")


# ==============================================================================
# E. DATA MANAGEMENT
# ==============================================================================
elif section == "E. Data Management":
    st.header("E. Data Management & Validation")
    st.write(
        "Upload CrowdRipple CSV files to validate schemas and data quality using Member 1's "
        "`data_loader` and `data_validation` modules."
    )

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("Load from local data/ folder", use_container_width=True):
            try:
                loaded = load_and_check_columns()
                st.session_state["datasets"] = loaded
                st.session_state["data_source_label"] = "Local data/ CSV directory"
                st.rerun()
            except Exception as exc:
                st.error(f"Could not load local data/ files: {exc}")
    with col_btn2:
        if st.button("Reset to Simulated Demo Dataset", use_container_width=True):
            st.session_state["datasets"] = get_simulated_datasets()
            st.session_state["data_source_label"] = "Simulated demonstration dataset"
            st.rerun()

    st.divider()
    st.subheader("Upload CSV Files")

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
        if st.button("Apply & Validate Uploaded CSVs", type="primary"):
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
                st.success("Uploaded CSVs applied successfully! Running validation below...")
                st.rerun()

    st.divider()

    # Data Status Display
    st.subheader("Data Status Display")
    status_rows = []
    for name, expected_cols in EXPECTED_COLUMNS.items():
        df = datasets[name]
        status_col = "data_status" if "data_status" in df.columns else (
            "verification_status" if "verification_status" in df.columns else None
        )
        statuses = (
            ", ".join(sorted(df[status_col].dropna().astype(str).unique().tolist()))
            if status_col and not df.empty
            else "N/A (empty)"
        )
        missing_cols = check_uploaded_columns(name, df)
        status_rows.append({
            "Dataset": f"{name}.csv",
            "Rows": len(df),
            "Columns": len(df.columns),
            "Missing Required Columns": ", ".join(missing_cols) if missing_cols else "None",
            "Data / Verification Status": statuses,
        })
    st.dataframe(pd.DataFrame(status_rows), use_container_width=True)

    # Member 1 Validation Report
    st.subheader("Data Validation Report")
    issues = validate_data(datasets)
    total_issues = sum(len(msgs) for msgs in issues.values())

    if total_issues == 0:
        st.success("Validation passed: 0 data-quality issues detected across all 4 datasets.")
    else:
        st.error(f"Validation detected {total_issues} issue(s):")
        for category, messages in issues.items():
            if messages:
                with st.expander(f"{category.replace('_', ' ').title()} ({len(messages)})", expanded=True):
                    for msg in messages:
                        st.warning(msg)

    with st.expander("Preview Active Datasets"):
        tab_s, tab_r, tab_p, tab_e = st.tabs(["stops.csv", "routes.csv", "passenger_counts.csv", "bus_events.csv"])
        tab_s.dataframe(datasets["stops"], use_container_width=True)
        tab_r.dataframe(datasets["routes"], use_container_width=True)
        tab_p.dataframe(datasets["passenger_counts"], use_container_width=True)
        tab_e.dataframe(datasets["bus_events"], use_container_width=True)

st.divider()
st.caption("CrowdRipple | Predictive Analysis and Intervention Simulation")
