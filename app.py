

import streamlit as st

st.set_page_config(
    page_title="CrowdRipple | Smart Transport",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
.stApp {
    background: #0b1220;
    color: #f1f5f9;
}
.block-container {
    max-width: 1150px;
    padding-top: 3rem;
}
.hero {
    text-align: center;
    padding: 65px 20px 45px 20px;
}
.hero h1 {
    font-size: 58px;
    font-weight: 800;
    color: #ffffff;
}
.hero p {
    color: #a8b5c8;
    font-size: 19px;
}
.portal {
    background: #172338;
    border: 1px solid #293950;
    border-radius: 16px;
    padding: 28px;
    min-height: 245px;
}
.portal h2 {
    color: #ffffff;
}
.portal p {
    color: #b8c5d8;
}
.stButton > button {
    width: 100%;
    border-radius: 9px;
    height: 48px;
    font-weight: 600;
}
.footer {
    text-align: center;
    color: #8291a7;
    padding-top: 55px;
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

st.divider()

st.markdown(
    "<h2 style='text-align:center'>Choose Your Portal</h2>",
    unsafe_allow_html=True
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
        <p>• Route and destination search</p>
        <p>• Bus stop information</p>
        <p>• Crowding and delay information</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.info("Passenger portal integration is pending.")

with authority:
    st.markdown("""
    <div class="portal">
        <h2>🏢 Authority Dashboard</h2>
        <p>Monitor transport conditions, identify crowded
        stops and simulate operational interventions.</p>
        <p><b>Features</b></p>
        <p>• Occupancy and crowding analysis</p>
        <p>• Delay propagation analysis</p>
        <p>• Intervention simulation</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.page_link(
        "pages/authority.py",
        label="Open Authority Dashboard",
        icon="📊",
        use_container_width=True
    )

st.markdown("""
<div class="footer">
    CrowdRipple | Ballari Smart Transport Project<br>
    Predictive Analysis and Intervention Simulation
</div>
""", unsafe_allow_html=True)
