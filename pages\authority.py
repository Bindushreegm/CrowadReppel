
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="CrowdRipple | Authority",
    page_icon="🚌",
    layout="wide"
)

# ---------------- PAGE HEADER ----------------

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
h1, h2, h3 {
    color: #f1f5f9;
}
</style>
""", unsafe_allow_html=True)

st.title("🚌 CrowdRipple")
st.subheader("Transport Authority Control Centre")
st.caption("Ballari City | Smart Public Transport Intelligence")

st.warning(
    "DEMO MODE: The following passenger, occupancy and delay "
    "values are simulated. They are not live BMTC or Ballari bus data."
)

# ---------------- SIDEBAR ----------------

st.sidebar.title("CONTROL CENTRE")
st.sidebar.caption("Authority Dashboard")

section = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Crowding Analysis",
        "Delay Analysis",
        "Intervention Simulation"
    ]
)

st.sidebar.divider()
st.sidebar.info("Data status: Simulated demonstration dataset")

# ---------------- DEMO DATA ----------------

data = pd.DataFrame([
    {"Stop": "S1", "Occupancy": 35, "Capacity": 40,
     "Delay": 4.67, "Crowding": "High"},
    {"Stop": "S2", "Occupancy": 40, "Capacity": 40,
     "Delay": 4.17, "Crowding": "Very high"},
    {"Stop": "S3", "Occupancy": 30, "Capacity": 40,
     "Delay": 3.67, "Crowding": "High"},
    {"Stop": "S4", "Occupancy": 18, "Capacity": 40,
     "Delay": 2.00, "Crowding": "Moderate"},
])

data["Utilisation"] = (
    data["Occupancy"] / data["Capacity"] * 100
)

# ---------------- OVERVIEW ----------------

if section == "Overview":

    st.header("City Transport Overview")
    st.write("Monitor passenger occupancy and bus delay conditions.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Demo Stops", len(data))
    col2.metric("High Crowding Stops", 
                int((data["Utilisation"] > 70).sum()))
    col3.metric("Average Occupancy",
                f"{data['Occupancy'].mean():.0f}")
    col4.metric("Average Delay",
                f"{data['Delay'].mean():.2f} min")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Passenger Occupancy")
        st.bar_chart(
            data.set_index("Stop")["Occupancy"]
        )

    with right:
        st.subheader("Delay by Stop")
        st.bar_chart(
            data.set_index("Stop")["Delay"]
        )

    st.subheader("Transport Monitoring Table")
    st.dataframe(data, use_container_width=True)

# ---------------- CROWDING ----------------

elif section == "Crowding Analysis":

    st.header("Crowding Analysis")

    st.write(
        "Identify stops where passenger occupancy is approaching "
        "or exceeding bus capacity."
    )

    st.bar_chart(
        data.set_index("Stop")["Utilisation"]
    )

    st.subheader("Crowding Classification")

    st.dataframe(
        data[["Stop", "Occupancy", "Capacity",
              "Utilisation", "Crowding"]],
        use_container_width=True
    )

# ---------------- DELAY ANALYSIS ----------------

elif section == "Delay Analysis":

    st.header("Delay Propagation Analysis")

    st.write(
        "Examine how additional passenger-service time "
        "can contribute to delays across successive stops."
    )

    st.line_chart(
        data.set_index("Stop")["Delay"]
    )

    st.subheader("Delay Details")

    st.dataframe(
        data[["Stop", "Delay"]],
        use_container_width=True
    )

# ---------------- INTERVENTIONS ----------------

elif section == "Intervention Simulation":

    st.header("Intervention Simulation")

    st.write(
        "Explore a hypothetical reduction in additional "
        "passenger-service delays."
    )

    reduction = st.slider(
        "Assumed reduction in additional delay (%)",
        min_value=0,
        max_value=100,
        value=25
    )

    baseline = data["Delay"]
    intervention = baseline * (1 - reduction / 100)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Baseline Average Delay",
        f"{baseline.mean():.2f} min"
    )

    col2.metric(
        "Simulated Average Delay",
        f"{intervention.mean():.2f} min"
    )

    col3.metric(
        "Estimated Delay Reduction",
        f"{(baseline.mean() - intervention.mean()):.2f} min"
    )

    comparison = pd.DataFrame({
        "Baseline": baseline.values,
        "Intervention": intervention.values
    }, index=data["Stop"])

    st.subheader("Scenario Comparison")
    st.bar_chart(comparison)

    st.caption(
        "Illustrative scenario only. The selected reduction "
        "is an assumption, not a measured operational improvement."
    )

st.divider()
st.caption("CrowdRipple | Predictive Public Transport Decision Support")

