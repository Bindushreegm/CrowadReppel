import streamlit as st

from src.demo_data import load_initial_datasets

st.set_page_config(
    page_title="CrowdRipple | Smart Transport",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "datasets" not in st.session_state:
    datasets, source_label = load_initial_datasets()
    st.session_state["datasets"] = datasets
    st.session_state["data_source_label"] = source_label

st.markdown("""
<style>
.block-container {
    max-width: 1180px;
    padding-top: 2rem;
}
.hero {
    text-align: center;
    padding: 36px 24px 28px 24px;
    background: linear-gradient(135deg, #132038 0%, #1b3054 55%, #111c30 100%);
    border: 1px solid #294066;
    border-radius: 20px;
    margin-bottom: 24px;
}
.hero h1 {
    font-size: 3.2rem;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 8px 0;
    letter-spacing: -0.02em;
}
.hero .tagline {
    color: #38bdf8;
    font-size: 1.12rem;
    font-weight: 600;
    margin: 0 0 8px 0;
}
.hero p {
    color: #94a3b8;
    font-size: 0.98rem;
    margin: 0;
}
.portal {
    background: linear-gradient(180deg, #16233a 0%, #111b2e 100%);
    border: 1px solid #263854;
    border-radius: 16px;
    padding: 26px;
    min-height: 250px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
}
.portal h2 {
    color: #ffffff;
    margin-top: 0;
    font-size: 1.45rem;
}
.portal p {
    color: #b8c5d8;
    font-size: 0.95rem;
    line-height: 1.55;
}
[data-testid="stMetric"] {
    background: linear-gradient(180deg, #162238 0%, #111b2e 100%);
    padding: 16px 18px;
    border-radius: 14px;
    border: 1px solid #263854;
}
[data-testid="stMetricLabel"] {
    font-size: 0.8rem !important;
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
.footer {
    text-align: center;
    color: #64748b;
    padding-top: 38px;
    font-size: 0.85rem;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🚌 CrowdRipple</h1>
    <div class="tagline">Smart Public Transport Intelligence Platform</div>
    <p>Predicting bus crowding · Understanding delay propagation · Simulating operational interventions</p>
</div>
""", unsafe_allow_html=True)

datasets = st.session_state["datasets"]
m1, m2, m3, m4 = st.columns(4)
m1.metric("Stops Loaded", len(datasets["stops"]))
m2.metric("Routes Loaded", len(datasets["routes"]))
m3.metric("Buses Tracked", int(datasets["passenger_counts"]["bus_id"].nunique()) if not datasets["passenger_counts"].empty else 0)
m4.metric("Observations", len(datasets["passenger_counts"]))

st.caption(f"Active Dataset: {st.session_state.get('data_source_label', 'Simulated demonstration dataset')}")

st.write("")
st.markdown("<h3 style='text-align:center; color:#f8fafc;'>Choose Your Portal</h3>", unsafe_allow_html=True)
st.write("")

passenger, authority = st.columns(2, gap="large")

with passenger:
    st.markdown("""
    <div class="portal">
        <h2>👥 Passenger Portal</h2>
        <p>Plan smarter commutes by checking bus crowding levels and estimated delays before heading to your stop.</p>
        <p><b>Highlights</b><br>
        • Route &amp; boarding stop lookup<br>
        • Live crowding &amp; travel guidance<br>
        • Stop-by-stop delay outlook</p>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    st.page_link(
        "pages/passenger.py",
        label="Open Passenger Portal",
        icon="👥",
        width="stretch",
    )

with authority:
    st.markdown("""
    <div class="portal">
        <h2>📊 Authority Dashboard</h2>
        <p>Monitor city-wide transit performance, pinpoint crowded stops, and test operational interventions.</p>
        <p><b>Highlights</b><br>
        • Occupancy &amp; crowding analytics<br>
        • Scheduled vs. actual &amp; propagation delays<br>
        • Intervention simulator &amp; CSV validation</p>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    st.page_link(
        "pages/authority.py",
        label="Open Authority Dashboard",
        icon="📊",
        width="stretch",
    )

st.markdown("""
<div class="footer">
    CrowdRipple | Ballari Smart Transport Project · Predictive Analysis &amp; Intervention Simulation
</div>
""", unsafe_allow_html=True)
