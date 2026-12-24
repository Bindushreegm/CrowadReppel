import streamlit as st

from src.demo_data import load_initial_datasets

st.set_page_config(
    page_title="CrowdRipple | Smart Transport",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize shared datasets in session state once
if "datasets" not in st.session_state:
    datasets, source_label = load_initial_datasets()
    st.session_state["datasets"] = datasets
    st.session_state["data_source_label"] = source_label

st.markdown("""
<style>
.stApp {
    background: #0b1220;
    color: #f1f5f9;
}
.block-container {
    max-width: 1150px;
    padding-top: 2.5rem;
}
.hero {
    text-align: center;
    padding: 45px 20px 30px 20px;
}
.hero h1 {
    font-size: 56px;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 0.4rem;
}
.hero p {
    color: #a8b5c8;
    font-size: 18px;
}
.portal {
    background: #172338;
    border: 1px solid #293950;
    border-radius: 16px;
    padding: 28px;
    min-height: 255px;
}
.portal h2 {
    color: #ffffff;
}
.portal p {
    color: #b8c5d8;
}
.footer {
    text-align: center;
    color: #8291a7;
    padding-top: 45px;
}
[data-testid="stMetric"] {
    background: #172338;
    padding: 16px;
    border-radius: 12px;
    border: 1px solid #293950;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🚌 CrowdRipple</h1>
    <p>Smart Public Transport Intelligence Platform</p>
    <p>Predicting bus crowding. Understanding delay propagation.
    Supporting better transport decisions.</p>
</div>
""", unsafe_allow_html=True)

# Quick status bar of currently loaded dataset
datasets = st.session_state["datasets"]
m1, m2, m3, m4 = st.columns(4)
m1.metric("Stops Loaded", len(datasets["stops"]))
m2.metric("Routes Loaded", len(datasets["routes"]))
m3.metric("Buses Tracked", int(datasets["passenger_counts"]["bus_id"].nunique()) if not datasets["passenger_counts"].empty else 0)
m4.metric("Observations", len(datasets["passenger_counts"]))

st.caption(f"Active Dataset: {st.session_state.get('data_source_label', 'Simulated demonstration dataset')}")

st.divider()

st.markdown(
    "<h2 style='text-align:center'>Choose Your Portal</h2>",
    unsafe_allow_html=True,
)
st.write("")

passenger, authority = st.columns(2, gap="large")

with passenger:
    st.markdown("""
    <div class="portal">
        <h2>👥 Passenger Portal</h2>
        <p>Find transport information and understand
        crowding and estimated delays before travelling.</p>
        <p><b>Features</b></p>
        <p>• Route and stop search</p>
        <p>• Bus stop information</p>
        <p>• Crowding levels and estimated delays</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.page_link(
        "pages/passenger.py",
        label="Open Passenger Portal",
        icon="👥",
        use_container_width=True,
    )

with authority:
    st.markdown("""
    <div class="portal">
        <h2>🏢 Authority Dashboard</h2>
        <p>Monitor transport conditions, identify crowded
        stops and simulate operational interventions.</p>
        <p><b>Features</b></p>
        <p>• Overview &amp; occupancy/crowding analysis</p>
        <p>• Scheduled vs. actual delay &amp; propagation</p>
        <p>• Intervention simulation &amp; CSV data validation</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.page_link(
        "pages/authority.py",
        label="Open Authority Dashboard",
        icon="📊",
        use_container_width=True,
    )

st.markdown("""
<div class="footer">
    CrowdRipple | Ballari Smart Transport Project<br>
    Predictive Analysis and Intervention Simulation
</div>
""", unsafe_allow_html=True)
