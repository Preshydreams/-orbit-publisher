
import streamlit as st
import requests
from urllib.parse import urljoin

# --------------------------------------------------
# PROJECT ORBIT — TEMPORARY HOSTED DASHBOARD
# --------------------------------------------------

st.set_page_config(
    page_title="PROJECT ORBIT",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
    color: #f1f5f9;
}
[data-testid="stSidebar"] {
    background-color: #111827;
}
.orbit-card {
    background: #172033;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #263449;
    margin-bottom: 12px;
}
.orbit-sub {
    color: #9ca3af;
    font-size: 14px;
}
.orbit-heading {
    font-size: 28px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SESSION CONFIG
# --------------------------------------------------

if "orbit_api" not in st.session_state:
    st.session_state.orbit_api = (
        "https://velvet-colleagues-meanwhile-usgs.trycloudflare.com"
    )

if "campaign_slug" not in st.session_state:
    st.session_state.campaign_slug = "roptimus-global-launch"

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.markdown("# 🌐 PROJECT ORBIT")
st.sidebar.caption("Independent Campaign Distribution")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Campaigns",
        "Publisher Network",
        "About ORBIT",
    ],
)

st.sidebar.divider()

st.sidebar.markdown("### Backend Connection")

backend_url = st.sidebar.text_input(
    "ORBIT backend URL",
    value=st.session_state.orbit_api,
)

st.session_state.orbit_api = backend_url.strip().rstrip("/")

if st.sidebar.button("Check connection", use_container_width=True):
    st.session_state.check_backend = True

# --------------------------------------------------
# BACKEND HEALTH
# --------------------------------------------------

def get_health():
    try:
        response = requests.get(
            urljoin(st.session_state.orbit_api + "/", "health"),
            timeout=8,
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception:
        return None

health = get_health()

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    """
    <div class="orbit-heading">🌐 PROJECT ORBIT</div>
    <div class="orbit-sub">
    Independent campaign distribution and publisher infrastructure
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    st.subheader("Platform Overview")

    if health:
        st.success(
            "ORBIT backend connected — "
            + str(health.get("status", "operational")).upper()
        )
    else:
        st.warning(
            "Backend connection unavailable. "
            "The dashboard interface is still available."
        )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Platform", "ORBIT Core")

    with col2:
        st.metric(
            "Backend",
            "Connected" if health else "Offline",
        )

    with col3:
        st.metric("Distribution", "Campaign Network")

    st.markdown("### What ORBIT does")

    st.markdown("""
    ORBIT is an independent campaign distribution platform
    designed to connect campaigns with publisher placements
    and digital distribution surfaces.

    - Campaign management
    - Publisher placement integration
    - Campaign destination links
    - Creative delivery
    - Impression and click event tracking
    - Independent distribution infrastructure
    """)

    st.markdown("### Active Campaign")

    st.markdown("""
    **ROPTIMUS SSL BOT**

    A campaign currently configured within the ORBIT
    distribution system.
    """)

    campaign_url = (
        st.session_state.orbit_api
        + "/c/"
        + st.session_state.campaign_slug
    )

    st.link_button(
        "Open Campaign Preview",
        campaign_url,
        use_container_width=True,
    )

# --------------------------------------------------
# CAMPAIGNS
# --------------------------------------------------

elif page == "Campaigns":

    st.subheader("Campaign Showcase")

    st.markdown("""
    ORBIT campaigns can contain promotional text, images,
    destinations and configurable call-to-action buttons.
    """)

    slug = st.text_input(
        "Campaign slug",
        value=st.session_state.campaign_slug,
    )

    st.session_state.campaign_slug = slug.strip()

    campaign_url = (
        st.session_state.orbit_api
        + "/c/"
        + st.session_state.campaign_slug
    )

    st.markdown("### ROPTIMUS Campaign")

    st.markdown("""
    **ROPTIMUS SSL BOT — Automated Crypto Trading on Telegram**

    Discover ROPTIMUS SSL BOT. Explore automated trading
    tools, account management and support directly on Telegram.
    Open the bot to get started.
    """)

    st.link_button(
        "View Campaign",
        campaign_url,
        use_container_width=True,
    )

    st.caption("Campaign destination is hosted by ORBIT Core.")

# --------------------------------------------------
# PUBLISHER NETWORK
# --------------------------------------------------

elif page == "Publisher Network":

    st.subheader("Publisher Network")

    st.markdown("""
    ORBIT supports publisher placements connected to
    distribution routes.

    Publisher integrations are designed to deliver eligible
    campaigns through approved placement surfaces.
    """)

    st.markdown("### Placement System")

    st.markdown("""
    - Website placements
    - Campaign assignment
    - Ownership verification
    - Placement activation
    - Campaign event attribution
    """)

    st.info(
        "The initial ROPTIMUS publisher placement has been "
        "created. It remains pending ownership verification."
    )

# --------------------------------------------------
# ABOUT
# --------------------------------------------------

elif page == "About ORBIT":

    st.subheader("About PROJECT ORBIT")

    st.markdown("""
    PROJECT ORBIT is being developed as an independent
    digital campaign distribution infrastructure.

    Its purpose is to create a system where campaigns,
    digital publishers and distribution surfaces can
    connect through structured campaign delivery.

    ### Mission

    Build an independent distribution infrastructure
    that connects digital campaigns to publisher surfaces.

    ### Vision

    Create a scalable distribution ecosystem for
    campaigns, publishers and digital platforms.

    ### Core Infrastructure

    - Campaign engine
    - Publisher placement system
    - Distribution routes
    - Campaign destination handling
    - Event tracking
    - API-based integration
    """)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "PROJECT ORBIT | Independent Campaign Distribution"
)
