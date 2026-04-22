import streamlit as st
import pandas as pd
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "processed"
RAW_DIR  = Path(__file__).parent.parent.parent / "data" / "raw"

@st.cache_data
def load_temperature():
    return pd.read_csv(DATA_DIR / "temperature_clean.csv")

@st.cache_data
def load_rainfall():
    return pd.read_csv(DATA_DIR / "rainfall_clean.csv")

@st.cache_data
def load_cities_daily():
    return pd.read_csv(DATA_DIR / "cities_daily_clean.csv", parse_dates=["date"])

@st.cache_data
def load_cities_heat_annual():
    return pd.read_csv(DATA_DIR / "cities_heat_annual.csv")

@st.cache_data
def load_city_annual_temp():
    return pd.read_csv(DATA_DIR / "city_annual_temp.csv")

@st.cache_data
def load_merged():
    return pd.read_csv(DATA_DIR / "states_merged.csv")

@st.cache_data
def load_geojson():
    with open(RAW_DIR / "india_state.geojson") as f:
        return json.load(f)

@st.cache_data
def load_summary():
    with open(DATA_DIR / "summary.json") as f:
        return json.load(f)
