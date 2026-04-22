# InClimate: Reading India's Climate in Data

### A 5-Slide Presentation

---

## Slide 1 — Title

**Title:** InClimate
**Subtitle:** 120 Years of India's Climate Story, in Data
**Visual:** Full-bleed map of India with a warm-to-cool color gradient across states
**Footer:** Data: India Meteorological Department · Open-Meteo · 1901–2024

---

## Slide 2 — The Scale of the Story

**Headline:** One country. Four datasets. 120 years.

**Three stat cards (large numbers):**

- **36** IMD meteorological subdivisions → **32** states mapped
- **1,901–2,015** years of monthly state rainfall records
- **10 cities · 25 years** of daily weather (2000–2024)

**Body text:**
InClimate synthesises India Meteorological Department subdivision rainfall data, state-level temperature normals, and daily city weather to tell a single coherent story: India's climate is shifting — and the data proves it.

**Visual suggestion:** Three-column icon layout — rain cloud · thermometer · city skyline — each with its stat

---

## Slide 3 — Rising Heat

**Headline:** Cities are warming. Some faster than you'd expect.

**Key findings:**

- 🌡️ **Bengaluru** is warming fastest among major cities: **+0.44°C per decade**
- 🔥 **Ahmedabad** logs ~**29 extreme heat days per year** (2018–2024 average)
- **Mumbai, Bengaluru, Pune** each exceed **23+ extreme heat days/year**
- Delhi's warming trend shows in STL decomposition — the seasonal cycle is unchanged, but the baseline creeps up

**Visual suggestion:** Horizontal bar chart of warming rate by city (red = faster), with Bengaluru at top

**Pull quote:** *"The trend is not the heatwave. The trend is the floor rising."*

---

## Slide 4 — Monsoons Under Stress

**Headline:** The monsoon isn't failing — it's becoming unpredictable.

**Key findings:**

- 📉 All-India average annual rainfall has dropped from **1,693 mm** (pre-1960) to **1,524 mm** (post-2000) — an **11% decline**
- **Uttar Pradesh** has had the most drought years in recorded history (10 since 1901)
- **Jammu & Kashmir, Himachal Pradesh, Uttarakhand** see the most flood-type years — the Himalayan rain belt is intensifying
- Monsoon fraction (Jun–Sep share of annual rain) is shifting in several states — same rain, compressed into fewer weeks

**Visual suggestion:** India choropleth — states colored by drought count (red) vs flood count (blue). A country divided.

---

## Slide 5 — What InClimate Does

**Headline:** A dashboard that makes the data speak.

**Five tabs, five lenses:**

1. 🌡️ **Temperatures** — City warming trends + OLS rate per city
2. 🌧️ **Monsoons** — State-level drought/flood timeline + seasonal shift
3. 🗺️ **India Map** — Interactive choropleth: rainfall, temperature, variability
4. 🏙️ **City Dive** — STL decomposition of daily temperature + extreme heat calendar
5. 🔮 **Projections** — OLS trend to 2050 with bootstrap confidence intervals + emissions scenario slider

**Tech stack (small, bottom of slide):** Python · Streamlit · Plotly · statsmodels · IMD/Open-Meteo data

**Visual suggestion:** Mockup screenshot of the dashboard map tab with India fully colored

**CTA:** `github.com/shinymack/inclimate`

---

## Presenter Notes

**Slide 2:** Emphasise that the IMD subdivision system (36 zones) was designed for forecasting, not state-level governance — mapping it to 32 political states required careful multi-state expansion logic.

**Slide 3:** The +0.44°C/decade for Bengaluru may seem small but compounds: over 25 years that's +1.1°C on the daily maximum baseline. Ahmedabad's 29 extreme heat days means nearly 1 in 12 days exceeds the city's historical 95th percentile temperature.

**Slide 4:** The 11% rainfall decline is not uniformly distributed — coastal states and the Himalayan belt are getting more intense rain, while interior states like UP and CG are getting drier. The variance is increasing even if the mean is falling.

**Slide 5:** The STL decomposition on the City Dive tab separates three components: the long-term warming *trend* (the floor rising), the *seasonal cycle* (summer peaks, winter troughs — unchanged in shape but shifted upward), and *residual* noise (heatwaves, cold snaps). This is why the seasonality chart looks like a regular wave — it is one, it's just that the whole wave has moved up.
