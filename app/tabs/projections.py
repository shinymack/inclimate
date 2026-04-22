import streamlit as st
import plotly.graph_objects as go
import numpy as np
from utils.loader import load_city_annual_temp
from utils.stats import compute_ols, bootstrap_ci


@st.fragment
def render():
    temp = load_city_annual_temp()

    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        city = st.selectbox("Select city", sorted(temp["city"].unique()), key="proj_city")
    with col2:
        multiplier = st.slider(
            "Emissions scenario (× historical trend)",
            min_value=0.5, max_value=2.0, value=1.0, step=0.1,
            help="1.0 = trend continues as-is. 2.0 = trend doubles. 0.5 = mitigation halves it.",
            key="proj_multiplier",
        )
    with col3:
        confidence = st.selectbox("CI level", [0.90, 0.95], index=1, key="proj_ci")

    city_df = temp[temp["city"] == city].dropna(subset=["mean_temp_max"])
    years   = city_df["year"].values.astype(float)
    vals    = city_df["mean_temp_max"].values.astype(float)

    slope, intercept, r2 = compute_ols(years, vals)

    if np.isnan(slope):
        st.warning("Insufficient data for this city.")
        return

    fitted    = intercept + slope * years
    residuals = vals - fitted

    adjusted_slope = slope * multiplier
    future_years   = np.arange(2025, 2051, dtype=float)
    projected      = intercept + adjusted_slope * future_years

    lower, upper = bootstrap_ci(residuals, projected, n_boot=1000, confidence=confidence)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=years, y=vals, mode="lines", name="Historical",
        line=dict(color="#2c3e50", width=1.5),
    ))
    fig.add_trace(go.Scatter(
        x=future_years, y=projected, mode="lines",
        name=f"Projection ({multiplier}× trend)",
        line=dict(dash="dash", color="#e74c3c", width=2),
    ))
    fig.add_trace(go.Scatter(
        x=np.concatenate([future_years, future_years[::-1]]),
        y=np.concatenate([upper, lower[::-1]]),
        fill="toself",
        fillcolor="rgba(231,76,60,0.15)",
        line=dict(color="rgba(255,255,255,0)"),
        name=f"{int(confidence*100)}% confidence interval",
    ))
    fig.update_layout(
        title=f"Temperature projection to 2050 — {city}",
        xaxis_title="Year",
        yaxis_title="Annual mean max temp (°C)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig, width='stretch')

    proj_2050    = float(intercept + adjusted_slope * 2050)
    proj_2050_2x = float(intercept + (slope * 2.0) * 2050)
    current      = float(vals[-1])

    c1, c2, c3 = st.columns(3)
    c1.metric("Projected mean max temp 2050 (this scenario)", f"{proj_2050:.1f}°C")
    c2.metric("Projected mean max temp 2050 (2× scenario)",   f"{proj_2050_2x:.1f}°C")
    change = proj_2050 - current
    c3.metric("Change from today (this scenario)", f"{change:+.2f}°C")

    st.caption(f"OLS R² on 2000–2024 data: {r2:.3f} | Bootstrap CI: {int(confidence*100)}% over 1000 resamples")
