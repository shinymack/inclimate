# 🌏 InClimate — India's Climate Story

> An interactive data science dashboard narrating climate change through India-specific data.
> Explore rising temperatures, shifting monsoons, and extreme weather events — city by city,
> state by state, decade by decade.

---

## Features

| Tab | What it shows |
|-----|--------------|
| 🌡️ **Temperatures** | Annual mean max temperature trends for 10 cities (2000–2024), warming rate bar chart, OLS per city |
| 🌧️ **Monsoons** | Monthly rainfall baseline vs recent decade, drought/flood z-score timeline, monsoon fraction trend |
| 🗺️ **India Map** | Choropleth of rainfall, monsoon fraction, temperature normals, and z-scores by state |
| 🏙️ **City Dive** | STL decomposition (trend/seasonal/residual), extreme heat day counts, calendar heatmap |
| 🔮 **Projections** | OLS trend → 2050, bootstrap CI, emissions scenario slider, Paris Agreement reference |

---

## Setup

### 1. Prerequisites

- [uv](https://docs.astral.sh/uv/) installed
- [Kaggle API](https://github.com/Kaggle/kaggle-api) configured (`~/.kaggle/kaggle.json`)

### 2. Install dependencies

```bash
uv sync
```

### 3. Download raw data

```bash
# GeoJSON (free)
curl -L "https://raw.githubusercontent.com/adarshbiradar/maps-geojson/master/india.json" \
     -o data/raw/india_state.geojson

# Kaggle datasets (requires kaggle CLI)
cd data/raw
kaggle datasets download -d rajanand/rainfall-in-india --unzip -q
kaggle datasets download -d sriharikatare/indian-states-temperature --unzip -q
kaggle datasets download -d developerghost/climate-in-india-daily-weather-data-2000-2024 --unzip -q
cd ../..
```

### 4. Run the EDA notebook

```bash
uv run jupyter nbconvert --to notebook --execute \
    notebooks/eda.ipynb --output eda.ipynb --output-dir notebooks/
```

Or open interactively:

```bash
uv run jupyter lab
# Navigate to notebooks/eda.ipynb
```

### 5. Launch the app

```bash
uv run streamlit run app/app.py
```

Open `http://localhost:8501` in your browser.

---

## Data Sources

| File | Source | Coverage | License |
|------|--------|----------|---------|
| `rainfall in india 1901-2015.csv` | [Kaggle: rajanand/rainfall-in-india](https://www.kaggle.com/datasets/rajanand/rainfall-in-india) | IMD subdivision-wise monthly rainfall, 1901–2015 | CC-BY-SA-4.0 |
| `temperature.csv` | [Kaggle: sriharikatare/indian-states-temperature](https://www.kaggle.com/datasets/sriharikatare/indian-states-temperature) | State-wise monthly temperature normals | Unknown |
| `india_2000_2024_daily_weather.csv` | [Kaggle: developerghost](https://www.kaggle.com/datasets/developerghost/climate-in-india-daily-weather-data-2000-2024) | Daily weather for 10 cities, 2000–2024 | MIT |
| `india_state.geojson` | [adarshbiradar/maps-geojson](https://github.com/adarshbiradar/maps-geojson) | State boundary polygons | — |

---

## Known Data Limitations

- **Temperature dataset**: Contains monthly climatological normals (long-term averages), not a time series.
  State-level temperature trends are therefore not available — the temperature tab uses city-level daily data instead.
- **Rainfall coverage**: 1901–2015 only. Uses IMD meteorological subdivisions mapped to states.
- **Cities**: 10 cities in the daily dataset (Delhi, Mumbai, Kolkata, Chennai, Bengaluru, Hyderabad, Ahmedabad, Pune, Jaipur, Lucknow).
- **Blank map tiles**: Some states/UTs have no matching data in the GeoJSON or source datasets. This is documented, not a bug.

---

## Project Structure

```
InClimate/
├── notebooks/
│   └── eda.ipynb              ← Full EDA: audit → clean → analyze → export
├── data/
│   ├── raw/                   ← Source files (gitignored)
│   └── processed/             ← Notebook outputs (gitignored)
├── app/
│   ├── app.py                 ← Streamlit entry point
│   ├── tabs/                  ← One module per tab
│   └── utils/
│       ├── loader.py          ← @st.cache_data loaders with pathlib paths
│       └── stats.py           ← rolling_mean, OLS, bootstrap CI, STL
├── scripts/
│   └── gen_notebook.py        ← Regenerates eda.ipynb from Python source
├── pyproject.toml
└── README.md
```

---

*Data: IMD via Kaggle · Open-Meteo · adarshbiradar/maps-geojson*
