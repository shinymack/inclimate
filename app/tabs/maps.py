import streamlit as st
import plotly.express as px
from utils.loader import load_merged, load_geojson

VARIABLE_LABELS = {
    "annual_mm":        "Annual rainfall (mm)",
    "monsoon_mm":       "Monsoon rainfall Jun–Sep (mm)",
    "monsoon_fraction": "Monsoon fraction (Jun–Sep / annual)",
    "mean_temp":        "Mean temperature — climatological normal (°C)",
    "z_score":          "Rainfall z-score (state-normalised)",
    "cv_decade":        "Rainfall variability — coeff of variation by decade",
}


@st.fragment
def render():
    merged  = load_merged()
    geojson = load_geojson()

    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        variable = st.selectbox(
            "Variable to map", list(VARIABLE_LABELS.keys()),
            format_func=lambda v: VARIABLE_LABELS[v],
            index=list(VARIABLE_LABELS.keys()).index("mean_temp"),
            key="map_variable",
        )
    with col2:
        year_min = int(merged["year"].min())
        year_max = int(merged["year"].max())
        year = st.slider("Year", year_min, year_max, 2010, key="map_year")
    with col3:
        decade_mode = st.toggle("Decade average", value=False, key="map_decade_mode")

    if variable == "mean_temp":
        # Temperature is static — no year/decade dimension
        temp_data = merged[["state","mean_temp"]].drop_duplicates()
        plot_df = temp_data.dropna(subset=["mean_temp"])
        title = "Mean temperature — climatological normal"
        color_scale = "RdYlBu_r"
    elif decade_mode:
        decade = (year // 10) * 10
        plot_df = (
            merged[merged["decade"] == decade]
            .groupby("state")[[variable]].mean()
            .reset_index()
        )
        title = f"{VARIABLE_LABELS[variable]} — {decade}s average"
        color_scale = "Blues" if "mm" in variable else "RdYlBu_r"
    else:
        plot_df = merged[merged["year"] == year][["state", variable]].copy()
        title = f"{VARIABLE_LABELS[variable]} — {year}"
        color_scale = "Blues" if "mm" in variable else "RdYlBu_r"

    fig = px.choropleth(
        plot_df,
        geojson=geojson,
        locations="state",
        featureidkey="properties.st_nm",
        color=variable,
        color_continuous_scale=color_scale,
        fitbounds="locations",
        basemap_visible=False,
        title=title,
    )
    fig.update_layout(margin={"r": 0, "t": 50, "l": 0, "b": 0}, height=600)
    st.plotly_chart(fig, width='stretch')

    st.caption(
        "Blank state tiles = no data in source datasets for that state/year. "
        "Rainfall data covers 1901–2015. Temperature is a single climatological normal (no year dimension)."
    )
