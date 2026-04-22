import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from utils.loader import load_rainfall
from utils.stats import rolling_mean

MONTHS = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
MONTH_LABELS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]


@st.fragment
def render():
    df = load_rainfall()

    col1, col2 = st.columns([2, 2])
    with col1:
        state = st.selectbox("Select state", sorted(df["state"].unique()), key="monsoon_state")
    with col2:
        decades = sorted(d for d in df["decade"].unique() if d >= 1980)
        recent_decade = st.selectbox("Compare recent decade to 1951–1980 baseline", decades, key="monsoon_decade")

    state_df = df[df["state"] == state].copy()

    # Chart 1: Monthly rainfall comparison
    baseline_monthly = state_df[state_df["year"].between(1951, 1980)][MONTHS].mean()
    recent_monthly   = state_df[state_df["decade"] == recent_decade][MONTHS].mean()

    import pandas as pd
    monthly_plot = pd.DataFrame({
        "Month": MONTH_LABELS * 2,
        "Rainfall (mm)": list(baseline_monthly) + list(recent_monthly),
        "Period": ["1951–1980 baseline"] * 12 + [f"{recent_decade}s"] * 12,
    })
    fig1 = px.bar(
        monthly_plot, x="Month", y="Rainfall (mm)", color="Period",
        barmode="group", title=f"Monthly rainfall — {state}",
        color_discrete_map={"1951–1980 baseline": "#3498db", f"{recent_decade}s": "#e74c3c"},
    )
    st.plotly_chart(fig1, width='stretch')

    # Chart 2: Drought/flood timeline
    color_map = {"drought": "#e74c3c", "normal": "#95a5a6", "flood": "#3498db"}
    fig2 = px.scatter(
        state_df, x="year", y="z_score", color="year_type",
        color_discrete_map=color_map,
        title=f"Annual rainfall z-score — {state}",
        labels={"z_score": "Z-score", "year": "Year"},
    )
    fig2.add_hline(y=1.5,  line_dash="dot", line_color="#3498db", annotation_text="flood threshold")
    fig2.add_hline(y=-1.5, line_dash="dot", line_color="#e74c3c", annotation_text="drought threshold")
    st.plotly_chart(fig2, width='stretch')

    # Chart 3: Monsoon fraction trend
    state_df = state_df.sort_values("year")
    state_df["mf_smooth"] = rolling_mean(state_df["monsoon_fraction"], window=10)
    fig3 = px.line(
        state_df, x="year", y=["monsoon_fraction", "mf_smooth"],
        title=f"Monsoon fraction over time — {state}",
        labels={"value": "Fraction of annual rainfall in Jun–Sep"},
    )
    st.plotly_chart(fig3, width='stretch')

    c1, c2 = st.columns(2)
    recent_frac   = state_df[state_df["year"] >= 2000]["monsoon_fraction"].mean()
    base_frac     = state_df[state_df["year"].between(1951, 1980)]["monsoon_fraction"].mean()
    drought_count = (state_df[state_df["year"] >= 2000]["year_type"] == "drought").sum()
    c1.metric("Monsoon fraction change since 1980", f"{(recent_frac - base_frac)*100:+.1f}%")
    c2.metric("Drought years since 2000", str(drought_count))
