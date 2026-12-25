"""CrowdRipple — Main Entrypoint & Role-Based Login Gateway (Ballari City)."""
from __future__ import annotations

import streamlit as st

from src.auth import (
    authenticate,
    get_current_user,
    is_admin,
    login_user,
    logout_user,
)
from src.demo_data import load_initial_datasets

st.set_page_config(
    page_title="CrowdRipple | Ballari Smart Transport",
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
    max-width: 1080px;
    padding-top: 1.8rem;
}
.hero {
    text-align: center;
    padding: 32px 24px 26px 24px;
    background: linear-gradient(135deg, #132038 0%, #1b3054 55%, #111c30 100%);
    border: 1px solid #294066;
    border-radius: 20px;
    margin-bottom: 22px;
}
.hero h1 {
    font-size: 2.9rem;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 6px 0;
    letter-spacing: -0.02em;
}
.hero .tagline {
    color: #38bdf8;
    font-size: 1.05rem;
    font-weight: 600;
    margin: 0 0 6px 0;
}
.hero p {
    color: #94a3b8;
    font-size: 0.92rem;
    margin: 0;
}
.city-badge {
    display: inline-block;
    margin-top: 10px;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.4);
    color: #7dd3fc;
}
.role-card {
    background: linear-gradient(180deg, #16233a 0%, #111b2e 100%);
    border: 1px solid #263854;
    border-radius: 16px;
    padding: 22px 24px;
    margin-bottom: 12px;
}
.role-card h3 {
    margin: 0 0 6px 0;
    color: #ffffff;
}
.role-card p {
    margin: 0;
    color: #94a3b8;
    font-size: 0.9rem;
}
[data-testid="stMetric"] {
    background: linear-gradient(180deg, #162238 0%, #111b2e 100%);
    padding: 14px 16px;
    border-radius: 14px;
    border: 1px solid #263854;
}
[data-testid="stMetricLabel"] {
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    color: #94a3b8 !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
[data-testid="stMetricValue"] {
    font-size: 1.55rem !important;
    font-weight: 700 !important;
    color: #f8fafc !important;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: #111b2e;
    padding: 6px;
    border-radius: 14px;
    border: 1px solid #24344f;
    margin-bottom: 14px;
}
.stTabs [data-baseweb="tab"] {
    height: 44px;
    border-radius: 10px;
    padding: 0 20px;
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
.footer {
    text-align: center;
    color: #64748b;
    padding-top: 28px;
    font-size: 0.82rem;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🚌 CrowdRipple</h1>
    <div class="tagline">Smart Public Transport Intelligence Platform</div>
    <p>Predicting bus crowding · Understanding delay propagation · Simulating operational interventions</p>
    <span class="city-badge">📍 Ballari City, Karnataka, India</span>
</div>
""", unsafe_allow_html=True)

datasets = st.session_state["datasets"]
m1, m2, m3, m4 = st.columns(4)
m1.metric("Ballari Stops", len(datasets["stops"]))
m2.metric("City Routes", len(datasets["routes"]))
m3.metric("Buses Tracked", int(datasets["passenger_counts"]["bus_id"].nunique()) if not datasets["passenger_counts"].empty else 0)
m4.metric("Observations", len(datasets["passenger_counts"]))

st.caption(f"Active Dataset: {st.session_state.get('data_source_label', 'Simulated demonstration dataset (Ballari City)')}")
st.write("")

# ---------------- AUTHENTICATED STATE OR LOGIN ----------------

user = get_current_user()

if user:
    role_badge = "🏛️ GOVERNMENT AUTHORITY (ADMIN · EDIT ACCESS)" if is_admin() else "👥 PASSENGER (VIEW-ONLY ACCESS)"
    st.markdown(
        f"""
        <div class="role-card">
            <h3>Signed in as {user['display_name']}</h3>
            <p><b>Role:</b> {role_badge} · <b>Account:</b> <code>{user['username']}</code></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if is_admin():
        c1, c2, c3 = st.columns(3)
        with c1:
            st.page_link("pages/authority.py", label="Open Authority Control Centre", icon="📊", width="stretch")
        with c2:
            st.page_link("pages/passenger.py", label="Preview Passenger Portal", icon="👥", width="stretch")
        with c3:
            if st.button("🚪 Sign Out", width="stretch"):
                logout_user()
                st.rerun()
    else:
        c1, c2 = st.columns(2)
        with c1:
            st.page_link("pages/passenger.py", label="Open Passenger Portal (View-Only)", icon="👥", width="stretch")
        with c2:
            if st.button("🚪 Sign Out / Switch to Authority Login", width="stretch"):
                logout_user()
                st.rerun()
else:
    tab_customer, tab_admin = st.tabs([
        "👥 Customer / Passenger Login (View-Only)",
        "🏛️ Government Authority Login (Admin · Edit)",
    ])

    with tab_customer:
        left, right = st.columns([3, 2], gap="large")
        with left:
            with st.form("passenger_login_form", border=True):
                st.subheader("Passenger Sign In")
                st.caption("View Ballari City bus routes, stop maps, crowding levels, and estimated arrival delays.")
                p_user = st.text_input("Username", value="passenger", key="p_user")
                p_pass = st.text_input("Password", type="password", value="pass123", key="p_pass")
                submitted = st.form_submit_button("Sign In as Passenger (View-Only)", type="primary", width="stretch")
                if submitted:
                    authed = authenticate(p_user, p_pass, required_role="passenger")
                    if authed:
                        login_user(authed)
                        st.switch_page("pages/passenger.py")
                    else:
                        st.error("Invalid passenger credentials. Try `passenger` / `pass123`.")
        with right:
            st.markdown("""
            <div class="role-card">
                <h3>👥 Passenger Access</h3>
                <p>• Strictly <b>View-Only</b> interface<br>
                • Ballari City routes &amp; stop map<br>
                • Crowding levels &amp; travel guidance<br>
                • Estimated arrival delays<br><br>
                <b>Demo Login:</b> <code>passenger</code> / <code>pass123</code></p>
            </div>
            """, unsafe_allow_html=True)

    with tab_admin:
        left, right = st.columns([3, 2], gap="large")
        with left:
            with st.form("admin_login_form", border=True):
                st.subheader("Government Transport Authority Sign In")
                st.caption("Full control centre access for KKRTC / Ballari transport authorities.")
                a_user = st.text_input("Authority ID", placeholder="admin", key="a_user")
                a_pass = st.text_input("Password", type="password", placeholder="Enter admin password", key="a_pass")
                submitted_admin = st.form_submit_button("Sign In as Authority Admin", type="primary", width="stretch")
                if submitted_admin:
                    authed = authenticate(a_user, a_pass, required_role="admin")
                    if authed:
                        login_user(authed)
                        st.switch_page("pages/authority.py")
                    else:
                        st.error("Invalid authority credentials. Demo admin: `admin` / `ballari2026`.")
        with right:
            st.markdown("""
            <div class="role-card">
                <h3>🏛️ Authority Admin Access</h3>
                <p>• Full <b>View + Edit</b> Control Centre<br>
                • Add, edit &amp; delete Ballari stops, routes &amp; counts<br>
                • Upload &amp; validate CSV datasets (5 schemas)<br>
                • Run Normal, Extra Bus &amp; Dispatch simulations<br><br>
                <b>Demo Login:</b> <code>admin</code> / <code>ballari2026</code></p>
            </div>
            """, unsafe_allow_html=True)

st.write("")
with st.expander("ℹ️ Data Accuracy, Scope & Limitations (Ballari City)"):
    st.markdown("""
    - **City Scope:** All data and maps are scoped strictly to **Ballari City, Karnataka, India**.
    - **Mapped vs. Active Service:** OpenStreetMap stop coordinates do not by themselves prove an active KKRTC bus service.
    - **Simulated vs. Verified Data:** Default demo observations are clearly tagged `data_status=simulated` and are not field survey measurements.
    - **Model Assumptions:** Estimated delays and intervention outcomes depend on boarding/alighting service-time and stop-recovery assumptions.
    """)

st.markdown("""
<div class="footer">
    CrowdRipple | Ballari Smart Transport Project · Predictive Analysis &amp; Intervention Simulation
</div>
""", unsafe_allow_html=True)
