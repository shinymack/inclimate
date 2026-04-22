# InClimate — India Climate Change Storytelling Dashboard

> An interactive data science project narrating 120+ years of climate change through
> India-specific data. Explore how rising temperatures, shifting monsoons, and extreme
> weather events have reshaped every Indian state — decade by decade.

---

## Project Philosophy

This project is split into two distinct, sequential phases:

1. **EDA Notebook** (`notebooks/eda.ipynb`) — The lab. Raw data is loaded, audited,
   cleaned, and analyzed here. Every transformation is documented with markdown
   cells explaining *what* is being done and *why*, followed by code, followed by
   output. This is where the analytical thinking lives.

2. **Streamlit App** (`app/app.py`) — The product. Consumes only the cleaned,
   processed CSVs that the notebook produces. No raw data wrangling inside the app.
   Pure loading + rendering.

The handoff between the two phases is the `data/processed/` directory.
The notebook writes to it; the app reads from it.

---

## Directory Structure

```
InClimate/
│
├── notebooks/
│   └── eda.ipynb                  ← Full EDA: audit → clean → analyze → export
│
├── data/
│   ├── raw/                       ← Source files, never modified after download
│   │   ├── rainfall_india.csv
│   │   ├── temperature_states.csv
│   │   ├── cities_daily_weather.csv
│   │   └── india_state.geojson
│   └── processed/                 ← Notebook outputs consumed by the app
│       ├── temperature_clean.csv
│       ├── rainfall_clean.csv
│       ├── cities_daily_clean.csv
│       ├── cities_heat_annual.csv
│       └── states_merged.csv
│
├── app/
│   ├── app.py                     ← Streamlit entry point, tab routing, page config
│   ├── tabs/
│   │   ├── __init__.py            ← Empty file — makes tabs/ a Python package
│   │   ├── temperature.py         ← Tab 1: Rising Temperatures
│   │   ├── monsoon.py             ← Tab 2: Shifting Monsoons
│   │   ├── maps.py                ← Tab 3: India Climate Map
│   │   ├── cities.py              ← Tab 4: City Deep Dive
│   │   └── projections.py         ← Tab 5: Future Projections
│   └── utils/
│       ├── __init__.py            ← Empty file — makes utils/ a Python package
│       ├── loader.py              ← @st.cache_data loading functions
│       └── stats.py               ← Shared: rolling avg, z-score, decomposition
│
├── requirements.txt
└── README.md
```

---

## Data Sources

All datasets are free and publicly available. Download before starting and place in
`data/raw/` with the exact filenames shown above.

| Local filename | Source | Contents |
|----------------|--------|----------|
| `rainfall_india.csv` | Kaggle: `rajanand/rainfall-in-india` | IMD subdivision-wise monthly rainfall, 1901–2015 |
| `temperature_states.csv` | Kaggle: `sriharikatare/indian-states-temperature` | State-wise annual mean temperatures, 1950–2022 |
| `cities_daily_weather.csv` | Kaggle: `developerghost/climate-in-india-daily-weather-data-2000-2024` | Daily weather for 8 major cities, 2000–2024 |
| `india_state.geojson` | `https://raw.githubusercontent.com/adarshbiradar/maps-geojson/master/india.json` | State boundary polygons |

**GeoJSON download command (run once before anything else):**

```bash
curl -L "https://raw.githubusercontent.com/adarshbiradar/maps-geojson/master/india.json" \
     -o data/raw/india_state.geojson
```

**Critical GeoJSON note:** The `adarshbiradar/maps-geojson` file uses `"st_nm"` as
the property key for state names (e.g. `{"st_nm": "Maharashtra"}`). This is the
key used everywhere in this project for Plotly choropleth joins:
`featureidkey="properties.st_nm"`. Do not use `NAME_1` — it does not exist in this
file and will silently produce a blank map with no error thrown.

**Critical rainfall note:** The `rajanand/rainfall-in-india` dataset uses IMD
meteorological *subdivisions*, not states. The column is called `SUBDIVISION` and
contains values like `"ASSAM & MEGHALAYA"`, `"NAGA MANI MIZO TRIPURA"`,
`"GANGETIC WEST BENGAL"`. These are 36 meteorological zones that do not map 1-to-1
to Indian states. Section 2 of the notebook builds the subdivision→state mapping and
aggregates rows that share the same state. This is the most important cleaning step
in the entire project — without it, the rainfall data cannot be joined to any other
dataset.

---

## Phase 1: EDA Notebook (`notebooks/eda.ipynb`)

The notebook has 7 sections. Each section begins with a markdown cell stating the
goal, the approach, and the reasoning behind every decision. Code follows, then
output.

---

### Section 1 — Raw Data Audit

**Goal:** Understand every raw file before touching anything.

For each CSV file:

```python
import pandas as pd
import json

rainfall    = pd.read_csv("../data/raw/rainfall_india.csv")
temperature = pd.read_csv("../data/raw/temperature_states.csv")
cities      = pd.read_csv("../data/raw/cities_daily_weather.csv")

for name, df in [("rainfall", rainfall), ("temperature", temperature), ("cities", cities)]:
    print(f"\n=== {name} ===")
    print(f"Shape: {df.shape}")
    print(df.dtypes)
    print(f"Nulls:\n{df.isnull().sum()}")
    print(df.head(3))
```

For the GeoJSON:

```python
with open("../data/raw/india_state.geojson") as f:
    geojson = json.load(f)

geojson_states = sorted([feat["properties"]["st_nm"] for feat in geojson["features"]])
print(f"GeoJSON has {len(geojson_states)} features:")
print(geojson_states)
```

This printed list is the canonical state name list. Every other dataset must
eventually match it exactly.

**Output:** No modifications. A full picture of shapes, dtypes, null counts, and
date ranges across all files.

---

### Section 2 — Subdivision-to-State Mapping (Rainfall)

**Goal:** Map the 36 IMD subdivisions in the rainfall dataset to their corresponding
state names so the data can be joined with temperature and GeoJSON data.

**Why subdivisions exist:** IMD designed its meteorological zones around geography
and monsoon patterns, not administrative boundaries. One state may span multiple
subdivisions (Maharashtra has three: Madhya Maharashtra, Marathawada, Vidarbha).
We aggregate them into a single state row by averaging.

**The complete mapping:**

```python
SUBDIVISION_TO_STATE = {
    "ANDAMAN & NICOBAR ISLANDS":          "Andaman and Nicobar Islands",
    "ARUNACHAL PRADESH":                  "Arunachal Pradesh",
    "ASSAM & MEGHALAYA":                  "Assam",
    "NAGA MANI MIZO TRIPURA":             "Nagaland",
    "COASTAL ANDHRA PRADESH":             "Andhra Pradesh",
    "RAYALASEEMA":                        "Andhra Pradesh",
    "TELANGANA":                          "Telangana",
    "BIHAR":                              "Bihar",
    "CHATTISGARH":                        "Chhattisgarh",
    "COASTAL KARNATAKA":                  "Karnataka",
    "NORTH INTERIOR KARNATAKA":           "Karnataka",
    "SOUTH INTERIOR KARNATAKA":           "Karnataka",
    "KONKAN & GOA":                       "Goa",
    "GUJARAT REGION":                     "Gujarat",
    "SAURASHTRA & KUTCH":                 "Gujarat",
    "HARYANA DELHI & CHANDIGARH":         "Haryana",
    "HIMACHAL PRADESH":                   "Himachal Pradesh",
    "JAMMU & KASHMIR":                    "Jammu and Kashmir",
    "JHARKHAND":                          "Jharkhand",
    "KERALA":                             "Kerala",
    "LAKSHADWEEP":                        "Lakshadweep",
    "MADHYA MAHARASHTRA":                 "Maharashtra",
    "MARATHAWADA":                        "Maharashtra",
    "VIDARBHA":                           "Maharashtra",
    "MADHYA PRADESH":                     "Madhya Pradesh",
    "ORISSA":                             "Odisha",
    "PUNJAB":                             "Punjab",
    "RAJASTHAN":                          "Rajasthan",
    "GANGETIC WEST BENGAL":               "West Bengal",
    "SUB HIMALAYAN WEST BENGAL & SIKKIM": "West Bengal",
    "TAMIL NADU":                         "Tamil Nadu",
    "UTTARAKHAND":                        "Uttarakhand",
    "EAST UTTAR PRADESH":                 "Uttar Pradesh",
    "WEST UTTAR PRADESH":                 "Uttar Pradesh",
}
```

**Apply and aggregate:**

```python
rainfall["state"] = rainfall["SUBDIVISION"].map(SUBDIVISION_TO_STATE)
unmapped = rainfall[rainfall["state"].isna()]["SUBDIVISION"].unique()
print(f"Unmapped subdivisions (will be dropped): {unmapped}")

rainfall = rainfall.dropna(subset=["state"])
rainfall = (rainfall
    .groupby(["state", "YEAR"])
    .mean(numeric_only=True)
    .reset_index()
    .rename(columns={"YEAR": "year"})
)
```

**Verification — run this and document the output:**

```python
mapped_states  = set(rainfall["state"].unique())
geojson_set    = set(geojson_states)
print("In data but NOT in GeoJSON:", mapped_states - geojson_set)
print("In GeoJSON but NOT in data:", geojson_set - mapped_states)
```

The goal is to minimize these gaps. Remaining gaps are documented and accepted —
they manifest as blank state tiles on the map, which is honest.

**Output:** `rainfall` DataFrame with a `state` column aligned to GeoJSON names.

---

### Section 3 — Temperature Data Cleaning

**Goal:** Produce `data/processed/temperature_clean.csv`.

**3a. Column audit**
Print all column names. Rename to standard lowercase snake_case:
`state`, `year`, `mean_temp`. Keep any min/max columns.

**3b. Null heatmap**

```python
import seaborn as sns
import matplotlib.pyplot as plt

pivot = temperature.pivot(index="state", columns="year", values="mean_temp")
plt.figure(figsize=(22, 10))
sns.heatmap(pivot.isnull(), cbar=False, yticklabels=True, xticklabels=10)
plt.title("Missing temperature values (white = null)")
plt.tight_layout()
plt.show()
```

**3c. Interpolation within state groups**
Always interpolate within each state's time series separately. Never call
`.interpolate()` directly on a multi-state DataFrame — it would fill across
state boundaries, which is meaningless.

```python
temperature = temperature.sort_values(["state", "year"])

temperature["mean_temp"] = (
    temperature
    .groupby("state")["mean_temp"]
    .transform(lambda x: x.interpolate(method="linear", limit=5))
    # limit=5: only fills gaps of ≤ 5 consecutive NaN values
    # Larger gaps remain NaN and are documented
)
```

**3d. Baseline and anomaly**
The WMO standard reference period is 1951–1980. Anomaly = deviation from the
state's own baseline. This makes all 36 states comparable on one chart even though
Rajasthan averages 35°C and Himachal Pradesh averages 12°C — both show warming
relative to their own history.

```python
baseline = (
    temperature[temperature["year"].between(1951, 1980)]
    .groupby("state")["mean_temp"]
    .mean()
    .rename("baseline_mean")
    .reset_index()
)
temperature = temperature.merge(baseline, on="state", how="left")
temperature["anomaly"] = temperature["mean_temp"] - temperature["baseline_mean"]
```

**3e. Decade column**

```python
temperature["decade"] = (temperature["year"] // 10) * 10
# 1973 → 1970, 2019 → 2010
```

**3f. OLS trend slope per state**
Slope = °C per year. Multiply by 10 in the app to show °C per decade.

```python
from scipy import stats

def compute_slope(group):
    clean = group.dropna(subset=["anomaly"])
    if len(clean) < 10:
        return pd.Series({"trend_slope": float("nan")})
    slope, *_ = stats.linregress(clean["year"].values, clean["anomaly"].values)
    return pd.Series({"trend_slope": slope})

slopes = temperature.groupby("state").apply(compute_slope).reset_index()
temperature = temperature.merge(slopes, on="state")
```

**3g. EDA visualizations (stay in notebook)**

- Line chart: all-India mean anomaly over time (mean across all states per year)
  with ±1σ shaded band
- Horizontal bar chart: top 10 states by trend_slope
- Heatmap: state × decade mean anomaly matrix

**Export:**

```python
temperature.to_csv("../data/processed/temperature_clean.csv", index=False)
```

Columns: `state, year, decade, mean_temp, baseline_mean, anomaly, trend_slope`

---

### Section 4 — Rainfall Data Cleaning

**Goal:** Produce `data/processed/rainfall_clean.csv`.

**4a. Verify and recompute monsoon total**
The raw file already has a `Jun-Sep` column. Verify it matches the sum of monthly
columns:

```python
months_jjas = ["JUN", "JUL", "AUG", "SEP"]
rainfall["monsoon_recomputed"] = rainfall[months_jjas].sum(axis=1)
mismatch = (rainfall["monsoon_recomputed"].round(1) != rainfall["Jun-Sep"].round(1)).sum()
print(f"Rows where Jun-Sep column mismatches monthly sum: {mismatch}")
# Use recomputed value regardless — it's derived from source data
rainfall["monsoon_mm"] = rainfall["monsoon_recomputed"]
rainfall = rainfall.rename(columns={"ANNUAL": "annual_mm", "YEAR": "year"})
```

**4b. Keep monthly columns for Tab 2**
Tab 2 (Monsoons) needs monthly columns JAN–DEC to draw the grouped bar chart.
Rename them to lowercase and keep them in the processed output:

```python
month_map = {"JAN":"jan","FEB":"feb","MAR":"mar","APR":"apr","MAY":"may",
             "JUN":"jun","JUL":"jul","AUG":"aug","SEP":"sep",
             "OCT":"oct","NOV":"nov","DEC":"dec"}
rainfall = rainfall.rename(columns=month_map)
```

**4c. Monsoon fraction**

```python
rainfall["monsoon_fraction"] = rainfall["monsoon_mm"] / rainfall["annual_mm"]
# Guard against division by zero in arid zones:
rainfall.loc[rainfall["annual_mm"] <= 0, "monsoon_fraction"] = float("nan")
```

**4d. Z-score classification per state**
Using state-specific z-scores is mandatory. A "normal" Kerala year is ~3000mm;
a "normal" Rajasthan year is ~300mm. Absolute thresholds are meaningless across states.

```python
def add_zscore(group):
    group = group.copy()
    mu, sigma = group["annual_mm"].mean(), group["annual_mm"].std()
    group["z_score"] = (group["annual_mm"] - mu) / sigma
    return group

rainfall = rainfall.groupby("state", group_keys=False).apply(add_zscore)
rainfall["year_type"] = "normal"
rainfall.loc[rainfall["z_score"] < -1.5, "year_type"] = "drought"
rainfall.loc[rainfall["z_score"] >  1.5, "year_type"] = "flood"
```

**4e. IQR outlier flag**
Non-parametric alternative to z-score. Computed in addition to, not instead of,
z-score. Both are included in the output for the app to choose from.

```python
def add_iqr_flag(group):
    group = group.copy()
    Q1, Q3 = group["annual_mm"].quantile(0.25), group["annual_mm"].quantile(0.75)
    IQR = Q3 - Q1
    group["iqr_outlier"] = (
        (group["annual_mm"] < Q1 - 1.5 * IQR) |
        (group["annual_mm"] > Q3 + 1.5 * IQR)
    )
    return group

rainfall = rainfall.groupby("state", group_keys=False).apply(add_iqr_flag)
```

**4f. Decadal coefficient of variation**
CV = std/mean per decade per state. Rising CV = more volatile rainfall even if
mean stays the same.

```python
rainfall["decade"] = (rainfall["year"] // 10) * 10
cv = (
    rainfall.groupby(["state", "decade"])["annual_mm"]
    .agg(cv_decade=lambda x: x.std() / x.mean())
    .reset_index()
)
rainfall = rainfall.merge(cv, on=["state", "decade"], how="left")
```

**4g. EDA visualizations (stay in notebook)**

- Bar chart: all-India annual rainfall 1901–2015, colored by year_type
- Line chart: monsoon fraction over time (all-India mean) with 10-year rolling avg
- Heatmap: state × decade mean annual rainfall matrix

**Export:**

```python
rainfall.to_csv("../data/processed/rainfall_clean.csv", index=False)
```

Columns: `state, year, decade, annual_mm, monsoon_mm, monsoon_fraction, z_score,
year_type, iqr_outlier, cv_decade, jan, feb, mar, apr, may, jun, jul, aug, sep,
oct, nov, dec`

---

### Section 5 — City Daily Data Cleaning

**Goal:** Produce `data/processed/cities_daily_clean.csv` and
`data/processed/cities_heat_annual.csv`.

**5a. Date parsing**

```python
cities["date"] = pd.to_datetime(cities["date"], infer_datetime_format=True, errors="coerce")
failed = cities["date"].isna().sum()
print(f"Failed date parses: {failed}")
cities = cities.dropna(subset=["date"])
cities["year"]         = cities["date"].dt.year
cities["month"]        = cities["date"].dt.month
cities["week_of_year"] = cities["date"].dt.isocalendar().week.astype(int)
```

**5b. Inspect and standardize city names**

```python
print(cities["city"].unique())  # inspect first, then build map

CITY_NAME_MAP = {
    "Bangalore":  "Bengaluru",
    "bangalore":  "Bengaluru",
    "New Delhi":  "Delhi",
    "Bombay":     "Mumbai",
    # Add others after inspecting the print output above
}
cities["city"] = cities["city"].replace(CITY_NAME_MAP)
```

**5c. Column renaming**
Rename whatever columns exist to standard names:
`temp_max`, `temp_min`, `rainfall_mm`, `humidity`, `wind_speed`.
(Inspect the actual columns first and rename accordingly.)

**5d. Null handling**
For temperature — forward fill gaps of ≤ 3 consecutive days within each city:

```python
cities = cities.sort_values(["city", "date"])
for col in ["temp_max", "temp_min"]:
    cities[col] = (
        cities.groupby("city")[col]
        .transform(lambda x: x.fillna(method="ffill", limit=3))
    )
```

For rainfall — fill NaN with 0. Documented assumption: absence of a rainfall
record means no rain was observed, not that the measurement is missing.

```python
cities["rainfall_mm"] = cities["rainfall_mm"].fillna(0)
```

**5e. 7-day rolling temperature**
`transform` keeps the DataFrame shape (one row per day) while computing the
rolling window per city group:

```python
cities["temp_max_7d"] = (
    cities.groupby("city")["temp_max"]
    .transform(lambda x: x.rolling(window=7, min_periods=4).mean())
    # min_periods=4 prevents NaN at the start of each city's record
)
```

**5f. Extreme heat threshold**
The threshold is the 95th percentile of `temp_max` for each city over 2000–2024.
Each city has its own threshold — Mumbai's is lower than Delhi's.

```python
p95 = (
    cities.groupby("city")["temp_max"]
    .quantile(0.95)
    .rename("p95_threshold")
    .reset_index()
)
cities = cities.merge(p95, on="city")
cities["is_extreme_heat"] = cities["temp_max"] > cities["p95_threshold"]
```

Annual count per city (used by Tab 4 chart 2):

```python
heat_annual = (
    cities.groupby(["city", "year"])["is_extreme_heat"]
    .sum()
    .reset_index()
    .rename(columns={"is_extreme_heat": "extreme_heat_days"})
)
```

**5g. EDA visualizations (stay in notebook)**

- Calendar heatmap for Mumbai 2000–2024: pivot on year × week_of_year, color = temp_max
- Line chart: extreme_heat_days per year, one line per city

**Export:**

```python
cities.to_csv("../data/processed/cities_daily_clean.csv", index=False)
heat_annual.to_csv("../data/processed/cities_heat_annual.csv", index=False)
```

---

### Section 6 — Geospatial Merge

**Goal:** Produce `data/processed/states_merged.csv` — temperature and rainfall
metrics joined per state per year, with GeoJSON alignment verified.

**6a. Load processed data**

```python
temp     = pd.read_csv("../data/processed/temperature_clean.csv")
rain     = pd.read_csv("../data/processed/rainfall_clean.csv")
```

**6b. Outer merge**

```python
merged = pd.merge(
    temp[["state","year","decade","mean_temp","baseline_mean","anomaly","trend_slope"]],
    rain[["state","year","decade","annual_mm","monsoon_mm","monsoon_fraction",
          "z_score","year_type","cv_decade"]],
    on=["state","year","decade"],
    how="outer"   # keeps all years from both datasets even where coverage differs
)
```

**6c. GeoJSON alignment verification — must be run and output documented**

```python
with open("../data/raw/india_state.geojson") as f:
    geojson = json.load(f)
geojson_states = set(feat["properties"]["st_nm"] for feat in geojson["features"])

merged_states  = set(merged["state"].dropna().unique())
print("In data, NOT in GeoJSON (invisible on map):", merged_states - geojson_states)
print("In GeoJSON, NOT in data (blank tiles):      ", geojson_states - merged_states)
```

**Export:**

```python
merged.to_csv("../data/processed/states_merged.csv", index=False)
```

---

### Section 7 — Summary Statistics

Compute headline numbers. These go into the app sidebar and README.

```python
temp_clean = pd.read_csv("../data/processed/temperature_clean.csv")
rain_clean = pd.read_csv("../data/processed/rainfall_clean.csv")
heat_annual = pd.read_csv("../data/processed/cities_heat_annual.csv")

# India mean warming: recent decade vs pre-1970
recent_anomaly   = temp_clean[temp_clean["year"] >= 2010]["anomaly"].mean()
baseline_anomaly = temp_clean[temp_clean["year"] <= 1970]["anomaly"].mean()
india_warming    = round(recent_anomaly - baseline_anomaly, 2)

# Fastest warming state
slopes = temp_clean.groupby("state")["trend_slope"].first().dropna()
fastest_state = slopes.idxmax()
fastest_slope = round(slopes.max() * 10, 2)  # per decade

# Most drought years
drought_counts = rain_clean[rain_clean["year_type"]=="drought"].groupby("state").size()
most_droughts_state = drought_counts.idxmax()

# City with most extreme heat days (avg 2018–2024)
hottest_city = (heat_annual[heat_annual["year"] >= 2018]
                .groupby("city")["extreme_heat_days"].mean()
                .idxmax())

print(f"India warming (recent vs 1951-1980 baseline): +{india_warming}°C")
print(f"Fastest warming state: {fastest_state} (+{fastest_slope}°C/decade)")
print(f"State with most drought years: {most_droughts_state}")
print(f"City with most extreme heat days (2018-2024): {hottest_city}")
```

---

## Phase 2: Streamlit App (`app/app.py`)

### App-wide Setup (`app/app.py`)

```python
import streamlit as st

st.set_page_config(
    page_title="InClimate",
    page_icon="🌏",
    layout="wide",
    initial_sidebar_state="expanded"
)

with st.sidebar:
    st.title("🌏 InClimate")
    st.caption("120+ years of India's climate story")
    st.divider()
    # Headline metrics computed in notebook Section 7:
    st.metric("India warming since 1951", "+X.X°C")
    st.metric("Fastest warming state", "State Name")
    st.metric("City with most extreme heat days", "City Name")
    st.divider()
    st.caption("Data: IMD via Kaggle • 1901–2024")
    st.caption("Run: `streamlit run app.py`")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🌡️ Temperatures",
    "🌧️ Monsoons",
    "🗺️ India Map",
    "🏙️ City Dive",
    "🔮 Projections"
])

# Import and call render() for each tab.
# Imports are inside the with-blocks to avoid circular imports.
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
```

**Run from the `app/` directory:**

```bash
cd app
streamlit run app.py
```

---

### `app/utils/loader.py`

All data loading goes here. The `@st.cache_data` decorator memoizes each function's
return value — if called again with the same arguments, Streamlit returns the
in-memory cached result instead of re-reading the file. This is critical because
Streamlit reruns the entire script on every widget interaction.

```python
import streamlit as st
import pandas as pd
import json

@st.cache_data
def load_temperature():
    return pd.read_csv("../data/processed/temperature_clean.csv")

@st.cache_data
def load_rainfall():
    return pd.read_csv("../data/processed/rainfall_clean.csv")

@st.cache_data
def load_cities_daily():
    return pd.read_csv("../data/processed/cities_daily_clean.csv", parse_dates=["date"])

@st.cache_data
def load_cities_heat_annual():
    return pd.read_csv("../data/processed/cities_heat_annual.csv")

@st.cache_data
def load_merged():
    return pd.read_csv("../data/processed/states_merged.csv")

@st.cache_data
def load_geojson():
    with open("../data/raw/india_state.geojson") as f:
        return json.load(f)
```

---

### `app/utils/stats.py`

```python
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.seasonal import seasonal_decompose


def rolling_mean(series: pd.Series, window: int = 10) -> pd.Series:
    """Rolling mean with min_periods = half the window to avoid NaN at edges."""
    return series.rolling(window=window, min_periods=window // 2).mean()


def compute_ols(years: np.ndarray, values: np.ndarray):
    """
    OLS linear regression ignoring NaN values.
    Returns (slope, intercept, r_squared).
    Returns (nan, nan, nan) if fewer than 5 valid data points.
    """
    mask = ~np.isnan(values)
    if mask.sum() < 5:
        return float("nan"), float("nan"), float("nan")
    slope, intercept, r, *_ = stats.linregress(years[mask], values[mask])
    return slope, intercept, r ** 2


def bootstrap_ci(
    residuals: np.ndarray,
    projection: np.ndarray,
    n_boot: int = 1000,
    confidence: float = 0.95
) -> tuple:
    """
    Bootstrap confidence interval around a projection.

    Instead of assuming residuals are Gaussian (parametric CI), we resample
    the actual historical residuals n_boot times and add them to the projection.
    The CI is the empirical quantile of those perturbed projections.
    This is honest about the true error distribution.

    residuals:  1-D array of (actual - fitted) from historical OLS
    projection: 1-D array of projected values (future years)
    Returns:    (lower_bound, upper_bound) arrays of same shape as projection
    """
    alpha = 1 - confidence
    samples = np.array([
        projection + np.random.choice(residuals, size=len(projection), replace=True)
        for _ in range(n_boot)
    ])
    lower = np.percentile(samples, 100 * (alpha / 2),      axis=0)
    upper = np.percentile(samples, 100 * (1 - alpha / 2),  axis=0)
    return lower, upper


def decompose_daily(series: pd.Series, period: int = 365):
    """
    STL additive decomposition for daily data.
    Requires: DatetimeIndex, no missing dates (resample + interpolate first),
    and series length >= 2 * period (730 days minimum).
    Returns DecomposeResult with .trend, .seasonal, .resid attributes.
    """
    return seasonal_decompose(series, model="additive", period=period,
                               extrapolate_trend="freq")
```

---

### Tab 1 — Rising Temperatures (`tabs/temperature.py`)

```python
import streamlit as st
import plotly.express as px
import pandas as pd
from utils.loader import load_temperature
from utils.stats import rolling_mean

def render():
    df = load_temperature()

    col_ctrl1, col_ctrl2, col_ctrl3 = st.columns([3, 2, 1])
    with col_ctrl1:
        selected_states = st.multiselect(
            "Select states", sorted(df["state"].unique()),
            default=["Maharashtra", "Rajasthan", "Kerala", "West Bengal"]
        )
    with col_ctrl2:
        year_range = st.slider("Year range", int(df["year"].min()), int(df["year"].max()),
                               (1951, 2022))
    with col_ctrl3:
        smooth = st.toggle("10-yr rolling avg", value=True)

    filtered = df[
        df["state"].isin(selected_states) &
        df["year"].between(*year_range)
    ].copy()

    if smooth:
        filtered["anomaly_smooth"] = (
            filtered.groupby("state")["anomaly"]
            .transform(lambda x: rolling_mean(x, window=10))
        )
        y_col = "anomaly_smooth"
    else:
        y_col = "anomaly"

    # Chart 1: Anomaly line chart
    fig1 = px.line(
        filtered, x="year", y=y_col, color="state",
        labels={y_col: "Temp anomaly (°C)", "year": "Year"},
        title="Temperature anomaly vs 1951–1980 baseline"
    )
    fig1.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5,
                   annotation_text="baseline")
    st.plotly_chart(fig1, use_container_width=True)

    # Chart 2: Warming rate bar chart (all states)
    slopes_df = (df.groupby("state")["trend_slope"].first()
                   .dropna().reset_index())
    slopes_df["rate_per_decade"] = slopes_df["trend_slope"] * 10
    fig2 = px.bar(
        slopes_df.sort_values("rate_per_decade"),
        x="rate_per_decade", y="state", orientation="h",
        color="rate_per_decade",
        color_continuous_scale="Reds",
        labels={"rate_per_decade": "°C per decade"},
        title="Warming rate by state"
    )
    st.plotly_chart(fig2, use_container_width=True)

    # Metric cards
    c1, c2, c3 = st.columns(3)
    india_recent   = df[df["year"] >= 2010]["anomaly"].mean()
    india_baseline = df[df["year"] <= 1970]["anomaly"].mean()
    c1.metric("India warming (recent vs pre-1970)", f"+{india_recent - india_baseline:.2f}°C")
    hottest_decade = (df.groupby("decade")["anomaly"].mean().idxmax())
    c2.metric("Hottest decade on record", f"{hottest_decade}s")
    fastest = slopes_df.sort_values("rate_per_decade", ascending=False).iloc[0]
    c3.metric("Fastest warming state",
              f"{fastest['state']} (+{fastest['rate_per_decade']:.2f}°C/dec)")
```

---

### Tab 2 — Shifting Monsoons (`tabs/monsoon.py`)

```python
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from utils.loader import load_rainfall
from utils.stats import rolling_mean

def render():
    df = load_rainfall()
    MONTHS = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
    MONTH_LABELS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    col1, col2 = st.columns([2, 2])
    with col1:
        state = st.selectbox("Select state", sorted(df["state"].unique()))
    with col2:
        decades = sorted(df["decade"].unique())
        recent_decade = st.selectbox("Compare recent decade to 1951–1980 baseline",
                                     [d for d in decades if d >= 1980])

    state_df = df[df["state"] == state].copy()

    # Chart 1: Monthly rainfall comparison
    baseline_monthly = (state_df[state_df["year"].between(1951, 1980)][MONTHS].mean())
    recent_monthly   = (state_df[state_df["decade"] == recent_decade][MONTHS].mean())

    monthly_plot = pd.DataFrame({
        "Month": MONTH_LABELS * 2,
        "Rainfall (mm)": list(baseline_monthly) + list(recent_monthly),
        "Period": ["1951–1980 baseline"] * 12 + [f"{recent_decade}s"] * 12
    })
    fig1 = px.bar(monthly_plot, x="Month", y="Rainfall (mm)", color="Period",
                  barmode="group", title=f"Monthly rainfall — {state}")
    st.plotly_chart(fig1, use_container_width=True)

    # Chart 2: Drought/flood timeline
    color_map = {"drought": "#e74c3c", "normal": "#95a5a6", "flood": "#3498db"}
    fig2 = px.scatter(state_df, x="year", y="z_score", color="year_type",
                      color_discrete_map=color_map,
                      title=f"Annual rainfall z-score — {state}")
    fig2.add_hline(y=1.5,  line_dash="dot", line_color="#3498db",
                   annotation_text="flood threshold")
    fig2.add_hline(y=-1.5, line_dash="dot", line_color="#e74c3c",
                   annotation_text="drought threshold")
    st.plotly_chart(fig2, use_container_width=True)

    # Chart 3: Monsoon fraction trend
    state_df["mf_smooth"] = rolling_mean(state_df["monsoon_fraction"], window=10)
    fig3 = px.line(state_df, x="year", y=["monsoon_fraction", "mf_smooth"],
                   title=f"Monsoon fraction over time — {state}",
                   labels={"value": "Fraction of annual rainfall in Jun–Sep"})
    st.plotly_chart(fig3, use_container_width=True)

    # Metric cards
    c1, c2 = st.columns(2)
    recent_frac   = state_df[state_df["year"] >= 2000]["monsoon_fraction"].mean()
    base_frac     = state_df[state_df["year"].between(1951,1980)]["monsoon_fraction"].mean()
    drought_count = (state_df[state_df["year"] >= 2000]["year_type"] == "drought").sum()
    c1.metric("Monsoon fraction change since 1980", f"{(recent_frac - base_frac)*100:+.1f}%")
    c2.metric("Drought years since 2000", str(drought_count))
```

---

### Tab 3 — India Climate Map (`tabs/maps.py`)

```python
import streamlit as st
import plotly.express as px
from utils.loader import load_merged, load_geojson

VARIABLE_LABELS = {
    "anomaly":          "Temperature anomaly (°C vs 1951–1980)",
    "annual_mm":        "Annual rainfall (mm)",
    "monsoon_fraction": "Monsoon fraction (Jun–Sep / annual)",
    "trend_slope":      "Warming rate (°C/year)",
}

def render():
    merged  = load_merged()
    geojson = load_geojson()

    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        variable = st.selectbox("Variable to map", list(VARIABLE_LABELS.keys()),
                                format_func=lambda v: VARIABLE_LABELS[v])
    with col2:
        year = st.slider("Year", int(merged["year"].min()), int(merged["year"].max()), 2010)
    with col3:
        decade_mode = st.toggle("Decade average", value=False)

    if decade_mode:
        decade = (year // 10) * 10
        plot_df = (merged[merged["decade"] == decade]
                   .groupby("state")[[variable]].mean()
                   .reset_index())
        title = f"{VARIABLE_LABELS[variable]} — {decade}s average"
    else:
        plot_df = merged[merged["year"] == year][["state", variable]].copy()
        title = f"{VARIABLE_LABELS[variable]} — {year}"

    fig = px.choropleth(
        plot_df,
        geojson=geojson,
        locations="state",
        featureidkey="properties.st_nm",   # MUST match GeoJSON property key exactly
        color=variable,
        color_continuous_scale="RdYlBu_r",
        fitbounds="locations",
        basemap_visible=False,
        title=title,
    )
    fig.update_layout(margin={"r":0, "t":50, "l":0, "b":0})
    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Blank state tiles = no data for that state/year in source datasets. "
        "This is expected for some smaller states and UTs."
    )
```

**`featureidkey="properties.st_nm"` is load-bearing.** A wrong key produces a
completely blank map with no error. If the map appears blank, run:

```bash
python -c "
import json
d = json.load(open('data/raw/india_state.geojson'))
print(list(d['features'][0]['properties'].keys()))
"
```

and use whatever key contains the state name.

---

### Tab 4 — City Deep Dive (`tabs/cities.py`)

```python
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from utils.loader import load_cities_daily, load_cities_heat_annual
from utils.stats import decompose_daily

def render():
    daily       = load_cities_daily()
    heat_annual = load_cities_heat_annual()

    col1, col2 = st.columns([2, 2])
    with col1:
        city = st.selectbox("Select city", sorted(daily["city"].unique()))
    with col2:
        year_range = st.slider("Year range", 2000, 2024, (2000, 2024))

    city_daily = daily[
        (daily["city"] == city) &
        (daily["year"].between(*year_range))
    ].copy()

    # Chart 1: STL decomposition
    # Requires: no missing dates, DatetimeIndex
    series = (city_daily.set_index("date")["temp_max"]
              .resample("D").mean()     # fills missing dates with NaN
              .interpolate())           # fills NaN before decomposition

    if len(series) >= 730:             # need at least 2 × period (365 days)
        result = decompose_daily(series, period=365)
        fig1 = make_subplots(rows=3, cols=1, shared_xaxes=True,
                             subplot_titles=["Trend (long-term warming signal)",
                                             "Seasonality (annual cycle)",
                                             "Residual (unexplained noise)"])
        fig1.add_trace(go.Scatter(x=result.trend.index,    y=result.trend,    name="Trend"),    row=1, col=1)
        fig1.add_trace(go.Scatter(x=result.seasonal.index, y=result.seasonal, name="Seasonal"), row=2, col=1)
        fig1.add_trace(go.Scatter(x=result.resid.index,    y=result.resid,    name="Residual"), row=3, col=1)
        fig1.update_layout(title=f"Temperature decomposition — {city}", height=600)
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.warning("Not enough data for STL decomposition. Select a wider year range.")

    # Chart 2: Extreme heat days per year
    city_heat = heat_annual[heat_annual["city"] == city]
    fig2 = px.bar(city_heat, x="year", y="extreme_heat_days",
                  color="extreme_heat_days", color_continuous_scale="Reds",
                  title=f"Extreme heat days per year — {city}",
                  labels={"extreme_heat_days": "Days above 95th percentile"})
    st.plotly_chart(fig2, use_container_width=True)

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
        aspect="auto"
    )
    st.plotly_chart(fig3, use_container_width=True)
```

---

### Tab 5 — Future Projections (`tabs/projections.py`)

```python
import streamlit as st
import plotly.graph_objects as go
import numpy as np
from utils.loader import load_temperature
from utils.stats import compute_ols, bootstrap_ci

def render():
    temp = load_temperature()

    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        state = st.selectbox("Select state", sorted(temp["state"].unique()))
    with col2:
        multiplier = st.slider(
            "Emissions scenario (× historical trend)",
            min_value=0.5, max_value=2.0, value=1.0, step=0.1,
            help="1.0 = trend continues as-is. 2.0 = trend doubles. 0.5 = trend halves."
        )
    with col3:
        confidence = st.selectbox("CI level", [0.90, 0.95], index=1)

    state_df = temp[temp["state"] == state].dropna(subset=["anomaly"])
    years    = state_df["year"].values.astype(float)
    anomaly  = state_df["anomaly"].values

    slope, intercept, r2 = compute_ols(years, anomaly)

    if np.isnan(slope):
        st.warning("Insufficient data for this state.")
        return

    # Historical fitted line
    fitted    = intercept + slope * years
    residuals = anomaly - fitted

    # Adjusted future projection
    adjusted_slope = slope * multiplier
    future_years   = np.arange(2023, 2051, dtype=float)
    projected      = intercept + adjusted_slope * future_years

    # Bootstrap CI on projected values
    lower, upper = bootstrap_ci(residuals, projected, n_boot=1000,
                                confidence=confidence)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=years, y=anomaly, mode="lines", name="Historical anomaly",
        line=dict(color="#2c3e50", width=1.5)
    ))
    fig.add_trace(go.Scatter(
        x=future_years, y=projected, mode="lines",
        name=f"Projection ({multiplier}× trend)",
        line=dict(dash="dash", color="#e74c3c", width=2)
    ))
    # CI shaded band using the "fill to self" trick
    fig.add_trace(go.Scatter(
        x=np.concatenate([future_years, future_years[::-1]]),
        y=np.concatenate([upper, lower[::-1]]),
        fill="toself",
        fillcolor="rgba(231,76,60,0.15)",
        line=dict(color="rgba(255,255,255,0)"),
        name=f"{int(confidence*100)}% confidence interval"
    ))
    fig.add_hline(y=1.5, line_dash="dot", line_color="orange", opacity=0.7,
                  annotation_text="Paris Agreement +1.5°C")
    fig.update_layout(
        title=f"Temperature projection to 2050 — {state}",
        xaxis_title="Year",
        yaxis_title="Anomaly (°C vs 1951–1980 baseline)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    st.plotly_chart(fig, use_container_width=True)

    # Metric cards
    proj_2050    = float(intercept + adjusted_slope * 2050)
    proj_2050_2x = float(intercept + (slope * 2.0) * 2050)
    current_anom = float(anomaly[-1])
    if adjusted_slope > 0:
        years_to_15 = max(0.0, (1.5 - current_anom) / adjusted_slope)
    else:
        years_to_15 = float("inf")

    c1, c2, c3 = st.columns(3)
    c1.metric("Projected anomaly by 2050 (this scenario)", f"+{proj_2050:.2f}°C")
    c2.metric("Projected anomaly by 2050 (2× scenario)",   f"+{proj_2050_2x:.2f}°C")
    c3.metric("Years to +1.5°C at this trend",
              f"~{int(years_to_15)}" if years_to_15 != float("inf") else "Not in range")

    st.caption(f"OLS R² on historical data: {r2:.3f}")
```

---

## `requirements.txt`

```
# Data wrangling and analysis
pandas>=2.0
numpy>=1.24
scipy>=1.10
statsmodels>=0.14

# Notebook visualization (stays in notebook, not imported by app)
matplotlib>=3.7
seaborn>=0.12
jupyter>=1.0
ipykernel>=6.0

# App
streamlit>=1.32
plotly>=5.18
```

Install everything with:

```bash
pip install -r requirements.txt
```

---

## Agent Build Order

Execute steps in this exact sequence. Each checkpoint must pass before proceeding.

```
Step 1   Create full directory structure:
         mkdir -p InClimate/{notebooks,data/{raw,processed},app/{tabs,utils}}
         touch InClimate/app/tabs/__init__.py
         touch InClimate/app/utils/__init__.py
         Create requirements.txt with contents above

Step 2   Download GeoJSON into data/raw/:
         curl -L "https://raw.githubusercontent.com/adarshbiradar/maps-geojson/master/india.json" \
              -o data/raw/india_state.geojson
         Verify: python -c "import json; d=json.load(open('data/raw/india_state.geojson'));
           print([f['properties']['st_nm'] for f in d['features']][:5])"
         Expected: a list of Indian state names

Step 3   Notebook Section 1 — raw data audit (print only, no modifications)

Step 4   Notebook Section 2 — SUBDIVISION_TO_STATE mapping, groupby aggregate,
         alignment verification

Step 5   Notebook Section 3 — temperature cleaning
         ✓ CHECKPOINT: data/processed/temperature_clean.csv exists
           Verify columns: state, year, decade, mean_temp, baseline_mean, anomaly, trend_slope
           Verify no NaN in 'state' column

Step 6   Notebook Section 4 — rainfall cleaning
         ✓ CHECKPOINT: data/processed/rainfall_clean.csv exists
           Verify columns include: state, year, annual_mm, monsoon_mm, monsoon_fraction,
           z_score, year_type, AND lowercase monthly columns jan–dec
           The monthly columns are required by Tab 2

Step 7   Notebook Section 5 — city daily cleaning
         ✓ CHECKPOINT: data/processed/cities_daily_clean.csv exists
           AND data/processed/cities_heat_annual.csv exists
           Verify cities_heat_annual has columns: city, year, extreme_heat_days

Step 8   Notebook Section 6 — geospatial merge
         ✓ CHECKPOINT: data/processed/states_merged.csv exists
           Print and document the GeoJSON alignment gaps

Step 9   Notebook Section 7 — summary statistics
         ✓ CHECKPOINT: Kernel → Restart & Run All — notebook must complete without
           errors. All 5 processed files must exist in data/processed/

Step 10  Write app/utils/loader.py (exact code from spec above)
         Write app/utils/stats.py (exact code from spec above)

Step 11  Write app/app.py (entry point, sidebar, 5-tab scaffold)
         ✓ CHECKPOINT: cd app && streamlit run app.py
           App opens, 5 tabs visible, sidebar visible, no ImportError

Step 12  Write app/tabs/temperature.py
         ✓ CHECKPOINT: Tab 1 renders anomaly line chart and warming rate bar chart

Step 13  Write app/tabs/monsoon.py
         ✓ CHECKPOINT: Tab 2 renders monthly comparison bars, z-score scatter,
           monsoon fraction line

Step 14  Write app/tabs/maps.py
         ✓ CHECKPOINT: Tab 3 renders a choropleth with COLORED Indian states
           (not all blank). If map is blank, print the GeoJSON property keys and
           fix featureidkey. Blank tiles for some states are acceptable and expected.

Step 15  Write app/tabs/cities.py
         ✓ CHECKPOINT: Tab 4 renders STL decomposition (3 subplots), heat day
           bar chart, and calendar heatmap

Step 16  Write app/tabs/projections.py
         ✓ CHECKPOINT: Tab 5 renders projection line, CI shaded band, 3 metric cards,
           R² caption

Step 17  Write README.md with project overview, setup instructions, and
         data source links
```

---

## Common Failure Modes and Fixes

**Map renders completely blank**
The `featureidkey` is wrong. It must be exactly `"properties.st_nm"` for the
adarshbiradar GeoJSON. Diagnose with:

```bash
python -c "
import json
d = json.load(open('data/raw/india_state.geojson'))
print(list(d['features'][0]['properties'].keys()))
print(d['features'][0]['properties'])
"
```

Then update `featureidkey` to match.

**STL decomposition raises ValueError or LinAlgError**
The series has NaN values, or it's too short. Check that the `.resample("D").mean().interpolate()` pipeline ran before calling `decompose_daily`. Also confirm `len(series) >= 730`.

**`linregress` / `compute_ols` returns NaN**
The state has fewer than 5 valid anomaly rows after dropping NaN. Usually means the
state failed the baseline join. Check that `temperature_clean.csv` has a
`baseline_mean` value for that state (i.e. it had data in 1951–1980).

**`interpolate()` fills across state boundaries**
You called `df["col"].interpolate()` on the full multi-state DataFrame without a
groupby. Always use `groupby("state").transform(lambda x: x.interpolate(...))`.

**Tab imports fail with ModuleNotFoundError**
Either `__init__.py` files are missing, or `streamlit run` was not executed from
the `app/` directory. Run: `cd app && streamlit run app.py` (not from the project root).

**Rainfall monthly columns missing in Tab 2**
Section 4 must preserve and rename the monthly columns JAN–DEC to jan–dec before
exporting. Verify `rainfall_clean.csv` has columns `jan` through `dec`.

---

*Data: IMD via Kaggle, adarshbiradar/maps-geojson*
*Run locally: `cd app && streamlit run app.py`*
