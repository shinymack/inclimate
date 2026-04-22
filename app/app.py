import streamlit as st
from utils.loader import load_summary

st.set_page_config(
    page_title="InClimate — India's Climate Story",
    page_icon="🌏",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"], [data-testid], .stApp, button, input, select, textarea {
    font-family: 'Space Grotesk', sans-serif !important;
}

/* Remove default Streamlit running dim + spinner */
[data-testid="stStatusWidget"] { display: none !important; }
[data-testid="stDecoration"] { display: none !important; }

/* Prevent content dimming during reruns */
.stApp [data-teststate="running"] { opacity: 1 !important; }
.element-container { transition: none !important; }

/* Sidebar refinements */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f1117 0%, #1a1f2e 100%) !important;
}
[data-testid="stSidebar"] .stMetric label {
    font-size: 0.72rem !important;
    font-weight: 500;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    color: #8892a4 !important;
}
[data-testid="stSidebar"] .stMetric [data-testid="stMetricValue"] {
    font-size: 1.1rem !important;
    font-weight: 600;
}

/* Tab font weight */
[data-testid="stTabs"] button {
    font-weight: 600 !important;
    letter-spacing: 0.01em;
}

/* Main content headings */
h1, h2, h3, .stSubheader {
    font-weight: 700 !important;
    letter-spacing: -0.01em;
}

/* Plotly chart containers */
.stPlotlyChart { border-radius: 8px; }

/* Metric cards */
[data-testid="metric-container"] {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 8px;
    padding: 12px 16px !important;
}
</style>
""", unsafe_allow_html=True)

summary = load_summary()

with st.sidebar:
    st.title("🌏 InClimate")
    st.caption("120+ years of India's climate story")
    st.divider()
    st.metric("City warming (2018–2024 vs 2000–2005)",
              f"+{summary['warming_recent_vs_early']}°C")
    st.metric("Fastest warming city",
              f"{summary['fastest_warming_city']} (+{summary['fastest_warming_slope']}°C/dec)")
    st.metric("City with most extreme heat days",
              summary['hottest_city'])
    st.metric("State with most drought years",
              summary['most_drought_state'])
    st.divider()
    st.caption("Data: IMD via Kaggle · Open-Meteo · 1901–2024")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🌡️ Temperatures",
    "🌧️ Monsoons",
    "🗺️ India Map",
    "🏙️ City Dive",
    "🔮 Projections",
])

with tab1:
    from tabs.temperature import render; render()
with tab2:
    from tabs.monsoon import render; render()
with tab3:
    from tabs.maps import render; render()
with tab4:
    from tabs.cities import render; render()
with tab5:
    from tabs.projections import render; render()
