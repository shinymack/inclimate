"""
SOURCE OF TRUTH for notebooks/eda.ipynb.

Edit this file, then regenerate + execute the notebook with:
    uv run python3 scripts/gen_notebook.py
    uv run jupyter nbconvert --to notebook --execute \\
        notebooks/eda.ipynb --output eda.ipynb --output-dir notebooks/

Do NOT edit notebooks/eda.ipynb directly — changes will be overwritten.
"""
import json
from pathlib import Path

cells = [
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": ["# InClimate EDA Notebook\n\nAudit → clean → analyze → export. All processed CSVs written to `data/processed/`."]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": (
            "import pandas as pd\n"
            "import numpy as np\n"
            "import json\n"
            "import matplotlib\n"
            "matplotlib.use('Agg')\n"
            "import matplotlib.pyplot as plt\n"
            "from scipy import stats\n"
            "from pathlib import Path\n"
            "\n"
            "RAW  = Path('../data/raw')\n"
            "PROC = Path('../data/processed')\n"
            "PROC.mkdir(exist_ok=True)"
        )
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": ["## Section 1 — Raw Data Audit\n\nPrint shapes, dtypes, nulls. No modifications."]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": (
            "rainfall    = pd.read_csv(RAW / 'rainfall in india 1901-2015.csv')\n"
            "temperature = pd.read_csv(RAW / 'temperature.csv')\n"
            "cities      = pd.read_csv(RAW / 'india_2000_2024_daily_weather.csv', parse_dates=['date'])\n"
            "\n"
            "with open(RAW / 'india_state.geojson') as f:\n"
            "    geojson = json.load(f)\n"
            "\n"
            "geojson_states = sorted([feat['properties']['st_nm'] for feat in geojson['features']])\n"
            "print(f'GeoJSON: {len(geojson_states)} states, key=st_nm')\n"
            "print(geojson_states[:5])\n"
            "\n"
            "for name, df in [('rainfall', rainfall), ('temperature', temperature), ('cities', cities)]:\n"
            "    print(f'\\n=== {name} ===')\n"
            "    print(f'Shape: {df.shape}')\n"
            "    print(f'Columns: {df.columns.tolist()}')\n"
            "    nz = df.isnull().sum()\n"
            "    print(f'Nulls (non-zero):\\n{nz[nz>0]}')\n"
            "    print(df.head(2).to_string())"
        )
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## Section 2 — Subdivision-to-State Mapping (Rainfall)\n\n"
            "IMD uses 36 meteorological subdivisions, not administrative states.\n"
            "We map them and aggregate duplicate-state rows by averaging."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": (
            "SUBDIVISION_TO_STATE = {\n"
            "    'ANDAMAN & NICOBAR ISLANDS':          'Andaman and Nicobar Islands',\n"
            "    'ARUNACHAL PRADESH':                  'Arunachal Pradesh',\n"
            "    # Assam & Meghalaya split: assign to each separately via multi-map below\n"
            "    'ASSAM & MEGHALAYA':                  'Assam',\n"
            "    # NE block — each gets their own state value via duplication below\n"
            "    'NAGA MANI MIZO TRIPURA':             'Nagaland',\n"
            "    'COASTAL ANDHRA PRADESH':             'Andhra Pradesh',\n"
            "    'RAYALSEEMA':                         'Andhra Pradesh',\n"
            "    'TELANGANA':                          'Telangana',\n"
            "    'BIHAR':                              'Bihar',\n"
            "    'CHHATTISGARH':                       'Chhattisgarh',\n"
            "    'COASTAL KARNATAKA':                  'Karnataka',\n"
            "    'NORTH INTERIOR KARNATAKA':           'Karnataka',\n"
            "    'SOUTH INTERIOR KARNATAKA':           'Karnataka',\n"
            "    'KONKAN & GOA':                       'Goa',\n"
            "    'GUJARAT REGION':                     'Gujarat',\n"
            "    'SAURASHTRA & KUTCH':                 'Gujarat',\n"
            "    'HARYANA DELHI & CHANDIGARH':         'Haryana',\n"
            "    'HIMACHAL PRADESH':                   'Himachal Pradesh',\n"
            "    'JAMMU & KASHMIR':                    'Jammu and Kashmir',\n"
            "    'JHARKHAND':                          'Jharkhand',\n"
            "    'KERALA':                             'Kerala',\n"
            "    'LAKSHADWEEP':                        'Lakshadweep',\n"
            "    'MADHYA MAHARASHTRA':                 'Maharashtra',\n"
            "    'MATATHWADA':                         'Maharashtra',\n"
            "    'VIDARBHA':                           'Maharashtra',\n"
            "    'EAST MADHYA PRADESH':                'Madhya Pradesh',\n"
            "    'WEST MADHYA PRADESH':                'Madhya Pradesh',\n"
            "    'ORISSA':                             'Odisha',\n"
            "    'PUNJAB':                             'Punjab',\n"
            "    'EAST RAJASTHAN':                     'Rajasthan',\n"
            "    'WEST RAJASTHAN':                     'Rajasthan',\n"
            "    'GANGETIC WEST BENGAL':               'West Bengal',\n"
            "    'SUB HIMALAYAN WEST BENGAL & SIKKIM': 'West Bengal',\n"
            "    'TAMIL NADU':                         'Tamil Nadu',\n"
            "    'UTTARAKHAND':                        'Uttarakhand',\n"
            "    'EAST UTTAR PRADESH':                 'Uttar Pradesh',\n"
            "    'WEST UTTAR PRADESH':                 'Uttar Pradesh',\n"
            "}\n"
            "\n"
            "# Multi-state subdivisions: duplicate rows for each state they represent\n"
            "MULTI_STATE_MAP = {\n"
            "    'ASSAM & MEGHALAYA':      ['Assam', 'Meghalaya'],\n"
            "    'NAGA MANI MIZO TRIPURA': ['Nagaland', 'Manipur', 'Mizoram', 'Tripura'],\n"
            "    'SUB HIMALAYAN WEST BENGAL & SIKKIM': ['West Bengal', 'Sikkim'],\n"
            "}\n"
            "\n"
            "rainfall['state'] = rainfall['SUBDIVISION'].map(SUBDIVISION_TO_STATE)\n"
            "\n"
            "# Expand multi-state subdivisions into one row per state\n"
            "extra_rows = []\n"
            "for subdiv, states in MULTI_STATE_MAP.items():\n"
            "    rows = rainfall[rainfall['SUBDIVISION'] == subdiv].copy()\n"
            "    for st in states:\n"
            "        r = rows.copy()\n"
            "        r['state'] = st\n"
            "        extra_rows.append(r)\n"
            "rainfall = pd.concat([rainfall] + extra_rows, ignore_index=True)\n"
            "\n"
            "# Also assign Delhi to HARYANA DELHI & CHANDIGARH subdivision\n"
            "delhi_rows = rainfall[rainfall['SUBDIVISION'] == 'HARYANA DELHI & CHANDIGARH'].copy()\n"
            "delhi_rows['state'] = 'Delhi'\n"
            "rainfall = pd.concat([rainfall, delhi_rows], ignore_index=True)\n"
            "\n"
            "unmapped = rainfall[rainfall['state'].isna()]['SUBDIVISION'].unique()\n"
            "print(f'Unmapped subdivisions (dropped): {unmapped}')\n"
            "\n"
            "rainfall = rainfall.dropna(subset=['state'])\n"
            "rainfall = (\n"
            "    rainfall\n"
            "    .groupby(['state', 'YEAR'])\n"
            "    .mean(numeric_only=True)\n"
            "    .reset_index()\n"
            "    .rename(columns={'YEAR': 'year'})\n"
            ")\n"
            "\n"
            "mapped_states = set(rainfall['state'].unique())\n"
            "geojson_set   = set(geojson_states)\n"
            "print(f'States with rainfall data: {len(mapped_states)}')\n"
            "print('In data NOT in GeoJSON:', mapped_states - geojson_set)\n"
            "print('In GeoJSON NOT in data:', geojson_set - mapped_states)"
        )
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## Section 3 — Temperature Data\n\n"
            "**Dataset reality:** `temperature.csv` contains monthly climatological normals per state\n"
            "(33 states × 12 months) — no year dimension. We compute annual mean and produce\n"
            "`temperature_clean.csv` for the choropleth. City-level temperature trends come from Section 5."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": (
            "temperature = temperature.rename(columns={'Unnamed: 0': 'state'})\n"
            "\n"
            "STATE_NAME_FIX = {\n"
            "    'andaman and nicobarislands': 'Andaman and Nicobar Islands',\n"
            "    'andhra padesh':              'Andhra Pradesh',\n"
            "    'arunachal pradesh':          'Arunachal Pradesh',\n"
            "    'assam':                      'Assam',\n"
            "    'bihar':                      'Bihar',\n"
            "    'chandigarh':                 'Chandigarh',\n"
            "    'chhattisgarh':               'Chhattisgarh',\n"
            "    'dadra and nagar haveli':     'Dadra and Nagar Haveli and Daman and Diu',\n"
            "    'goa':                        'Goa',\n"
            "    'gujarat':                    'Gujarat',\n"
            "    'haryana':                    'Haryana',\n"
            "    'himachal pradesh':           'Himachal Pradesh',\n"
            "    'jammu and kashmir':          'Jammu and Kashmir',\n"
            "    'jharkhand':                  'Jharkhand',\n"
            "    'karnataka':                  'Karnataka',\n"
            "    'kerala':                     'Kerala',\n"
            "    'madhya Pradesh':             'Madhya Pradesh',\n"
            "    'maharashtra':                'Maharashtra',\n"
            "    'manipur':                    'Manipur',\n"
            "    'meghalaya':                  'Meghalaya',\n"
            "    'mizoram':                    'Mizoram',\n"
            "    'nagaland':                   'Nagaland',\n"
            "    'odisha':                     'Odisha',\n"
            "    'puducherry':                 'Puducherry',\n"
            "    'punjab':                     'Punjab',\n"
            "    'rajastan':                   'Rajasthan',\n"
            "    'sikkim':                     'Sikkim',\n"
            "    'tamil nadu':                 'Tamil Nadu',\n"
            "    'telangana':                  'Telangana',\n"
            "    'tripura':                    'Tripura',\n"
            "    'uttar pradesh':              'Uttar Pradesh',\n"
            "    'uttarakhand':                'Uttarakhand',\n"
            "    'west bengal':                'West Bengal',\n"
            "}\n"
            "temperature['state'] = temperature['state'].map(STATE_NAME_FIX)\n"
            "\n"
            "month_cols = ['Jan','Feb','Mar','Apr','May','June','July','Aug','Sep','Oct','Nov','Dec']\n"
            "# Coerce to numeric — Goa's July has a typo ('26.71)') in the raw CSV\n"
            "for col in month_cols:\n"
            "    temperature[col] = pd.to_numeric(temperature[col], errors='coerce')\n"
            "temperature['mean_temp'] = temperature[month_cols].mean(axis=1)\n"
            "\n"
            "temperature = temperature.rename(columns={\n"
            "    'Jan':'jan','Feb':'feb','Mar':'mar','Apr':'apr','May':'may',\n"
            "    'June':'jun','July':'jul','Aug':'aug','Sep':'sep','Oct':'oct','Nov':'nov','Dec':'dec'\n"
            "})\n"
            "temperature = temperature.dropna(subset=['state'])\n"
            "\n"
            "temp_states = set(temperature['state'].dropna())\n"
            "print('Temp NOT in GeoJSON:', temp_states - set(geojson_states))\n"
            "print('GeoJSON NOT in temp:', set(geojson_states) - temp_states)\n"
            "\n"
            "temperature.to_csv(PROC / 'temperature_clean.csv', index=False)\n"
            "print('Exported temperature_clean.csv, shape:', temperature.shape)"
        )
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": ["## Section 4 — Rainfall Data Cleaning"]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": (
            "month_map = {'JAN':'jan','FEB':'feb','MAR':'mar','APR':'apr','MAY':'may',\n"
            "             'JUN':'jun','JUL':'jul','AUG':'aug','SEP':'sep',\n"
            "             'OCT':'oct','NOV':'nov','DEC':'dec'}\n"
            "rainfall = rainfall.rename(columns=month_map)\n"
            "rainfall = rainfall.rename(columns={'ANNUAL':'annual_mm'})\n"
            "\n"
            "months_jjas = ['jun','jul','aug','sep']\n"
            "rainfall['monsoon_mm'] = rainfall[months_jjas].sum(axis=1)\n"
            "rainfall['monsoon_fraction'] = rainfall['monsoon_mm'] / rainfall['annual_mm']\n"
            "rainfall.loc[rainfall['annual_mm'] <= 0, 'monsoon_fraction'] = float('nan')\n"
            "\n"
            "# Z-score per state using loop (avoids groupby.apply index bugs)\n"
            "rainfall = rainfall.reset_index(drop=True)\n"
            "zscore_parts = []\n"
            "for state, grp in rainfall.groupby('state'):\n"
            "    mu, sigma = grp['annual_mm'].mean(), grp['annual_mm'].std()\n"
            "    zscore_parts.append(((grp['annual_mm'] - mu) / sigma).rename('z_score'))\n"
            "rainfall['z_score'] = pd.concat(zscore_parts).reindex(rainfall.index)\n"
            "\n"
            "rainfall['year_type'] = 'normal'\n"
            "rainfall.loc[rainfall['z_score'] < -1.5, 'year_type'] = 'drought'\n"
            "rainfall.loc[rainfall['z_score'] >  1.5, 'year_type'] = 'flood'\n"
            "\n"
            "# IQR outlier flag per state\n"
            "iqr_parts = []\n"
            "for state, grp in rainfall.groupby('state'):\n"
            "    Q1, Q3 = grp['annual_mm'].quantile(0.25), grp['annual_mm'].quantile(0.75)\n"
            "    IQR = Q3 - Q1\n"
            "    iqr_parts.append(((grp['annual_mm'] < Q1-1.5*IQR) | (grp['annual_mm'] > Q3+1.5*IQR)).rename('iqr_outlier'))\n"
            "rainfall['iqr_outlier'] = pd.concat(iqr_parts).reindex(rainfall.index)\n"
            "\n"
            "rainfall['decade'] = (rainfall['year'] // 10) * 10\n"
            "cv = (\n"
            "    rainfall.groupby(['state','decade'])['annual_mm']\n"
            "    .agg(cv_decade=lambda x: x.std() / x.mean())\n"
            "    .reset_index()\n"
            ")\n"
            "rainfall = rainfall.merge(cv, on=['state','decade'], how='left')\n"
            "\n"
            "keep_cols = ['state','year','decade','annual_mm','monsoon_mm','monsoon_fraction',\n"
            "             'z_score','year_type','iqr_outlier','cv_decade',\n"
            "             'jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec']\n"
            "rainfall = rainfall[keep_cols]\n"
            "rainfall.to_csv(PROC / 'rainfall_clean.csv', index=False)\n"
            "print('Exported rainfall_clean.csv, shape:', rainfall.shape)\n"
            "\n"
            "# EDA: all-India annual rainfall bar chart\n"
            "india_rain = rainfall.groupby('year').agg(\n"
            "    annual_mm=('annual_mm','mean'), year_type=('year_type','first')\n"
            ").reset_index()\n"
            "color_map = {'drought':'#e74c3c','normal':'#95a5a6','flood':'#3498db'}\n"
            "fig, ax = plt.subplots(figsize=(16,4))\n"
            "for yt, grp in india_rain.groupby('year_type'):\n"
            "    ax.bar(grp['year'], grp['annual_mm'], color=color_map[yt], label=yt, width=0.9)\n"
            "ax.set_title('All-India mean annual rainfall 1901-2015')\n"
            "ax.legend()\n"
            "plt.tight_layout()\n"
            "plt.savefig(PROC / 'eda_rainfall_bar.png', dpi=100)\n"
            "plt.close()\n"
            "print('EDA chart saved')"
        )
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": ["## Section 5 — City Daily Data Cleaning"]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": (
            "cities = pd.read_csv(RAW / 'india_2000_2024_daily_weather.csv', parse_dates=['date'])\n"
            "cities['city'] = cities['city'].replace({'Bangalore': 'Bengaluru'})\n"
            "cities = cities.rename(columns={\n"
            "    'temperature_2m_max': 'temp_max',\n"
            "    'temperature_2m_min': 'temp_min',\n"
            "    'precipitation_sum':  'rainfall_mm',\n"
            "    'wind_speed_10m_max': 'wind_speed',\n"
            "})\n"
            "cities['year']         = cities['date'].dt.year\n"
            "cities['month']        = cities['date'].dt.month\n"
            "cities['week_of_year'] = cities['date'].dt.isocalendar().week.astype(int)\n"
            "cities = cities.sort_values(['city','date'])\n"
            "\n"
            "for col in ['temp_max','temp_min']:\n"
            "    cities[col] = (\n"
            "        cities.groupby('city')[col]\n"
            "        .transform(lambda x: x.ffill(limit=3).bfill(limit=3))\n"
            "    )\n"
            "cities['rainfall_mm'] = cities['rainfall_mm'].fillna(0)\n"
            "\n"
            "cities['temp_max_7d'] = (\n"
            "    cities.groupby('city')['temp_max']\n"
            "    .transform(lambda x: x.rolling(window=7, min_periods=4).mean())\n"
            ")\n"
            "\n"
            "p95 = (\n"
            "    cities.groupby('city')['temp_max']\n"
            "    .quantile(0.95)\n"
            "    .rename('p95_threshold')\n"
            "    .reset_index()\n"
            ")\n"
            "cities = cities.merge(p95, on='city')\n"
            "cities['is_extreme_heat'] = cities['temp_max'] > cities['p95_threshold']\n"
            "\n"
            "heat_annual = (\n"
            "    cities.groupby(['city','year'])['is_extreme_heat']\n"
            "    .sum().reset_index()\n"
            "    .rename(columns={'is_extreme_heat':'extreme_heat_days'})\n"
            ")\n"
            "\n"
            "city_annual_temp = (\n"
            "    cities.groupby(['city','year'])['temp_max']\n"
            "    .mean().reset_index()\n"
            "    .rename(columns={'temp_max':'mean_temp_max'})\n"
            ")\n"
            "\n"
            "keep_city_cols = ['city','date','year','month','week_of_year',\n"
            "                  'temp_max','temp_min','rainfall_mm','wind_speed',\n"
            "                  'temp_max_7d','p95_threshold','is_extreme_heat']\n"
            "cities = cities[[c for c in keep_city_cols if c in cities.columns]]\n"
            "\n"
            "cities.to_csv(PROC / 'cities_daily_clean.csv', index=False)\n"
            "heat_annual.to_csv(PROC / 'cities_heat_annual.csv', index=False)\n"
            "city_annual_temp.to_csv(PROC / 'city_annual_temp.csv', index=False)\n"
            "print('Exported cities_daily_clean.csv:', cities.shape)\n"
            "print('Exported cities_heat_annual.csv:', heat_annual.shape)\n"
            "print('Exported city_annual_temp.csv:', city_annual_temp.shape)"
        )
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": ["## Section 6 — Geospatial Merge"]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": (
            "temp_clean = pd.read_csv(PROC / 'temperature_clean.csv')\n"
            "rain_clean = pd.read_csv(PROC / 'rainfall_clean.csv')\n"
            "\n"
            "states_merged = rain_clean.merge(\n"
            "    temp_clean[['state','mean_temp']],\n"
            "    on='state', how='left'\n"
            ")\n"
            "\n"
            "merged_states = set(states_merged['state'].dropna().unique())\n"
            "geojson_set   = set(geojson_states)\n"
            "print('In data NOT in GeoJSON:', merged_states - geojson_set)\n"
            "print('In GeoJSON NOT in data:', geojson_set - merged_states)\n"
            "\n"
            "states_merged.to_csv(PROC / 'states_merged.csv', index=False)\n"
            "print('Exported states_merged.csv, shape:', states_merged.shape)"
        )
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": ["## Section 7 — Summary Statistics"]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": (
            "rain_clean  = pd.read_csv(PROC / 'rainfall_clean.csv')\n"
            "heat_annual = pd.read_csv(PROC / 'cities_heat_annual.csv')\n"
            "city_temp   = pd.read_csv(PROC / 'city_annual_temp.csv')\n"
            "\n"
            "def city_slope(grp):\n"
            "    s, *_ = stats.linregress(grp['year'], grp['mean_temp_max'])\n"
            "    return s\n"
            "\n"
            "city_trends  = city_temp.groupby('city').apply(city_slope, include_groups=False)\n"
            "fastest_city = city_trends.idxmax()\n"
            "fastest_slope = round(float(city_trends.max()) * 10, 2)\n"
            "\n"
            "drought_counts = rain_clean[rain_clean['year_type']=='drought'].groupby('state').size()\n"
            "most_droughts  = drought_counts.idxmax()\n"
            "\n"
            "hottest_city = (\n"
            "    heat_annual[heat_annual['year'] >= 2018]\n"
            "    .groupby('city')['extreme_heat_days'].mean().idxmax()\n"
            ")\n"
            "\n"
            "recent  = city_temp[city_temp['year'] >= 2018]['mean_temp_max'].mean()\n"
            "early   = city_temp[city_temp['year'] <= 2005]['mean_temp_max'].mean()\n"
            "warming = round(float(recent - early), 2)\n"
            "\n"
            "print(f'City warming (2018-2024 vs 2000-2005): +{warming}C')\n"
            "print(f'Fastest warming city: {fastest_city} (+{fastest_slope}C/decade)')\n"
            "print(f'Most drought years state: {most_droughts}')\n"
            "print(f'Hottest city (extreme heat days 2018-2024): {hottest_city}')\n"
            "\n"
            "summary = {\n"
            "    'warming_recent_vs_early': warming,\n"
            "    'fastest_warming_city': fastest_city,\n"
            "    'fastest_warming_slope': fastest_slope,\n"
            "    'most_drought_state': most_droughts,\n"
            "    'hottest_city': hottest_city,\n"
            "}\n"
            "with open(PROC / 'summary.json', 'w') as f:\n"
            "    json.dump(summary, f, indent=2)\n"
            "print('\\nAll processed files:')\n"
            "print([p.name for p in sorted(PROC.iterdir())])"
        )
    },
]

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.12.0"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

out = Path("notebooks/eda.ipynb")
out.write_text(json.dumps(notebook, indent=1, ensure_ascii=False))
print(f"Written {out} ({out.stat().st_size} bytes)")
