import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils.loader import load_cities_daily, load_cities_heat_annual
from utils.stats import decompose_daily


@st.fragment
def render():
    daily       = load_cities_daily()
    heat_annual = load_cities_heat_annual()

    col1, col2 = st.columns([2, 2])
    with col1:
        city = st.selectbox("Select city", sorted(daily["city"].unique()), key="city_city")
    with col2:
        year_range = st.slider("Year range", 2000, 2024, (2000, 2024), key="city_years")

    city_daily = daily[
        (daily["city"] == city) &
        (daily["year"].between(*year_range))
    ].copy()

    # Chart 1: STL decomposition
    series = (
        city_daily.set_index("date")["temp_max"]
        .resample("D").mean()
        .interpolate()
    )

    if len(series) >= 730:
        result = decompose_daily(series, period=365)
        fig1 = make_subplots(
            rows=3, cols=1, shared_xaxes=True,
            subplot_titles=["Trend (long-term warming signal)",
                            "Seasonality (annual cycle)",
                            "Residual (unexplained noise)"],
        )
        fig1.add_trace(go.Scatter(x=result.trend.index,    y=result.trend,    name="Trend",    line=dict(color="#e74c3c")), row=1, col=1)
        fig1.add_trace(go.Scatter(x=result.seasonal.index, y=result.seasonal, name="Seasonal", line=dict(color="#3498db")), row=2, col=1)
        fig1.add_trace(go.Scatter(x=result.resid.index,    y=result.resid,    name="Residual", line=dict(color="#95a5a6", width=0.8)), row=3, col=1)
        fig1.update_layout(
            title=f"Temperature decomposition — {city}",
            height=600,
            showlegend=False,
        )
        st.plotly_chart(fig1, width='stretch')
    else:
        st.warning("Not enough data for STL decomposition (need ≥2 years). Widen the year range.")

    # Chart 2: Extreme heat days per year
    city_heat = heat_annual[heat_annual["city"] == city]
    fig2 = px.bar(
        city_heat, x="year", y="extreme_heat_days",
        color="extreme_heat_days", color_continuous_scale="Reds",
        title=f"Extreme heat days per year — {city}",
        labels={"extreme_heat_days": "Days above 95th percentile"},
    )
    st.plotly_chart(fig2, width='stretch')

    # Chart 3: Temperature calendar heatmap
    pivot = city_daily.pivot_table(
        index="year", columns="week_of_year",
        values="temp_max", aggfunc="max"
    )
    fig3 = px.imshow(
        pivot,
        color_continuous_scale="RdYlBu_r",
        labels={"x": "Week of year", "y": "Year", "color": "Max temp (°C)"},
        title=f"Temperature calendar heatmap — {city}",
        aspect="auto",
    )
    st.plotly_chart(fig3, width='stretch')
