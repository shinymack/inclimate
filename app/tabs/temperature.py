import streamlit as st
import plotly.express as px
from utils.loader import load_city_annual_temp
from utils.stats import rolling_mean, compute_ols
import numpy as np


@st.fragment
def render():
    df = load_city_annual_temp()

    st.subheader("City Temperature Trends (2000–2024)")
    st.caption(
        "Based on daily max temperature data from Open-Meteo for 10 major Indian cities. "
        "State-level temperature data in this project is a climatological normal (no year dimension)."
    )

    col1, col2 = st.columns([3, 1])
    with col1:
        cities = sorted(df["city"].unique())
        selected = st.multiselect(
            "Select cities",
            cities,
            default=["Delhi", "Mumbai", "Bengaluru", "Chennai"],
        )
    with col2:
        smooth = st.toggle("10-yr rolling avg", value=True)

    if not selected:
        st.info("Select at least one city.")
        return

    filtered = df[df["city"].isin(selected)].copy()
    if smooth:
        filtered["temp_smooth"] = (
            filtered.groupby("city")["mean_temp_max"]
            .transform(lambda x: rolling_mean(x, window=10))
        )
        y_col = "temp_smooth"
    else:
        y_col = "mean_temp_max"

    fig1 = px.line(
        filtered, x="year", y=y_col, color="city",
        labels={y_col: "Annual mean max temp (°C)", "year": "Year"},
        title="Annual mean daily max temperature by city",
    )
    st.plotly_chart(fig1, width='stretch')

    # OLS warming rate per city
    rows = []
    for city, grp in df.groupby("city"):
        years = grp["year"].values.astype(float)
        vals  = grp["mean_temp_max"].values.astype(float)
        slope, _, r2 = compute_ols(years, vals)
        if not np.isnan(slope):
            rows.append({"city": city, "rate_per_decade": slope * 10, "r2": r2})

    if rows:
        import pandas as pd
        slopes_df = pd.DataFrame(rows).sort_values("rate_per_decade")
        fig2 = px.bar(
            slopes_df, x="rate_per_decade", y="city", orientation="h",
            color="rate_per_decade", color_continuous_scale="RdYlBu_r",
            labels={"rate_per_decade": "°C per decade", "city": "City"},
            title="Warming rate 2000–2024 by city (OLS trend)",
        )
        st.plotly_chart(fig2, width='stretch')

    # Metric cards
    c1, c2, c3 = st.columns(3)
    recent = df[df["year"] >= 2018]["mean_temp_max"].mean()
    early  = df[df["year"] <= 2005]["mean_temp_max"].mean()
    c1.metric("Warming (2018–2024 vs 2000–2005)", f"+{recent-early:.2f}°C")
    if rows:
        import pandas as pd
        sd = pd.DataFrame(rows)
        fastest = sd.sort_values("rate_per_decade", ascending=False).iloc[0]
        c2.metric("Fastest warming city", f"{fastest['city']} (+{fastest['rate_per_decade']:.2f}°C/dec)")
        hottest_city = df[df["year"] >= 2020].groupby("city")["mean_temp_max"].mean().idxmax()
        c3.metric("Hottest city avg (2020–2024)", hottest_city)
