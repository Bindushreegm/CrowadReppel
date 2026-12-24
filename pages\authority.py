
import streamlit as st
import pandas as pd

from src.crowd_delay import compare_crowd_delay_scenarios

st.set_page_config(
    page_title="CrowdRipple | Authority",
    page_icon="🚌",
    layout="wide"
)

# ---------------- DESIGN ----------------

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

st.title("🚌 CrowdRipple")
st.subheader("Transport Authority Control Centre")
st.caption("Ballari City | Smart Public Transport Intelligence")

st.warning(
    "DEMO MODE: Passenger counts and bus conditions below are "
    "simulated. They are not verified live Ballari transport data."
)

# ---------------- NAVIGATION ----------------

st.sidebar.title("CONTROL CENTRE")

section = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Crowding Analysis",
        "Delay Analysis",
        "Intervention Simulation"
    ]
)

st.sidebar.info("Dataset: Simulated demonstration data")

# ---------------- DEMO INPUT DATA ----------------

data = [
    {
        "stop_id": "S1",
        "previous_occupancy": 20,
        "boarding": 20,
        "alighting": 5,
        "capacity": 40
    },
    {
        "stop_id": "S2",
        "previous_occupancy": 35,
        "boarding": 10,
        "alighting": 5,
        "capacity": 40
    },
    {
        "stop_id": "S3",
        "previous_occupancy": 40,
        "boarding": 5,
        "alighting": 15,
        "capacity": 40
    }
]

# ---------------- INTERVENTION CONTROL ----------------

st.sidebar.divider()

reduction = st.sidebar.slider(
    "Assumed intervention reduction (%)",
    min_value=0,
    max_value=100,
    value=25
)

# ACTUAL MEMBER 2 + MEMBER 3 INTEGRATION

try:
    results = compare_crowd_delay_scenarios(
        data=data,
        initial_delay=5,
        scheduled_dwell=1,
        recovery_per_stop=0.5,
        reduction_fraction=reduction / 100
    )

except Exception as error:
    st.error(f"Analytics integration error: {error}")
    st.stop()

df = pd.DataFrame(results)

df["occupancy_percentage"] = (
    df["occupancy"] / df["capacity"] * 100
)

# ---------------- OVERVIEW ----------------

if section == "Overview":

    st.header("City Transport Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Monitored Stops", len(df))

    c2.metric(
        "High Crowding Stops",
        int(df["crowding_level"].isin(
            ["High", "Very high", "Over capacity"]
        ).sum())
    )

    c3.metric(
        "Average Occupancy",
        f"{df['occupancy'].mean():.1f}"
    )

    c4.metric(
        "Average Baseline Delay",
        f"{df['baseline_delay'].mean():.2f} min"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Passenger Occupancy")
        st.bar_chart(
            df.set_index("stop_id")["occupancy"]
        )

    with right:
        st.subheader("Delay Propagation")
        st.line_chart(
            df.set_index("stop_id")[
                ["baseline_delay", "intervention_delay"]
            ]
        )

    st.subheader("Transport Monitoring Data")
    st.dataframe(df, use_container_width=True)

# ---------------- CROWDING ----------------

elif section == "Crowding Analysis":

    st.header("Passenger Occupancy & Crowding")

    st.bar_chart(
        df.set_index("stop_id")["occupancy_percentage"]
    )

    st.subheader("Crowding Classification")

    st.dataframe(
        df[
            [
                "stop_id",
                "occupancy",
                "capacity",
                "occupancy_percentage",
                "crowding_level"
            ]
        ],
        use_container_width=True
    )

# ---------------- DELAY ANALYSIS ----------------

elif section == "Delay Analysis":

    st.header("Delay Propagation Analysis")

    st.write(
        "Delay calculations use passenger boarding and alighting "
        "service-time assumptions and stop recovery assumptions."
    )

    st.line_chart(
        df.set_index("stop_id")[
            ["baseline_delay", "intervention_delay"]
        ]
    )

    st.subheader("Delay Details")

    st.dataframe(
        df[
            [
                "stop_id",
                "additional_delay",
                "baseline_delay",
                "intervention_delay"
            ]
        ],
        use_container_width=True
    )

# ---------------- INTERVENTION ----------------

elif section == "Intervention Simulation":

    st.header("Operational Intervention Simulation")

    st.write(
        "Compare normal operations against a hypothetical "
        "reduction in additional passenger-service delays."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Baseline Average Delay",
        f"{df['baseline_delay'].mean():.2f} min"
    )

    c2.metric(
        "Intervention Average Delay",
        f"{df['intervention_delay'].mean():.2f} min"
    )

    c3.metric(
        "Average Delay Saved",
        f"{df['delay_saved'].mean():.2f} min"
    )

    comparison = df.set_index("stop_id")[
        ["baseline_delay", "intervention_delay"]
    ]

    st.subheader("Scenario Comparison")
    st.bar_chart(comparison)

    st.subheader("Intervention Results")

    st.dataframe(
        df[
            [
                "stop_id",
                "baseline_delay",
                "intervention_delay",
                "delay_saved"
            ]
        ],
        use_container_width=True
    )

    st.caption(
        "The intervention reduction is a hypothetical simulation "
        "assumption, not a measured operational improvement."
    )

st.divider()
st.caption(
    "CrowdRipple | Predictive Analysis and Intervention Simulation"
)
