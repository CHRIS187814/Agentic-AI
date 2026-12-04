"""Generate a synthetic daily air-quality dataset for six Indian cities (2024).

The values are SIMULATED (seasonal pattern + noise) so the project runs
offline with no downloads. Missing values and outlier spikes are injected on
purpose so the data-quality endpoints have something to find.

To use real data instead, replace data/air_quality.csv with a CSV that has the
same columns: date, city, pm25, pm10, no2, so2, co, o3
(e.g. CPCB data from https://data.gov.in or a public Kaggle mirror).

Run:  python data/generate_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# city: (PM2.5 annual base, NO2 base, how strongly winter pollution peaks)
CITIES = {
    "Delhi": (110, 55, 0.55),
    "Kolkata": (80, 45, 0.45),
    "Mumbai": (55, 40, 0.25),
    "Hyderabad": (50, 35, 0.20),
    "Chennai": (40, 30, 0.15),
    "Bengaluru": (35, 32, 0.15),
}

dates = pd.date_range("2024-01-01", "2024-12-31", freq="D")
day = dates.dayofyear.to_numpy()
# +1 around early January / late December (winter), -1 around July (monsoon)
season = np.cos(2 * np.pi * (day - 5) / 366)

frames = []
for city, (pm25_base, no2_base, amp) in CITIES.items():
    n = len(dates)
    factor = 1 + amp * season
    noise = rng.lognormal(mean=0, sigma=0.25, size=n)
    pm25 = pm25_base * factor * noise
    pm10 = pm25 * rng.uniform(1.6, 2.1, n)
    no2 = no2_base * (1 + 0.3 * season) * rng.lognormal(0, 0.2, n)
    so2 = rng.uniform(5, 22, n) * (1 + 0.2 * season)
    co = rng.uniform(0.4, 1.6, n) * (1 + 0.4 * season)
    o3 = rng.uniform(20, 70, n) * (1 - 0.25 * season)
    frames.append(
        pd.DataFrame(
            {"date": dates, "city": city, "pm25": pm25, "pm10": pm10,
             "no2": no2, "so2": so2, "co": co, "o3": o3}
        )
    )

df = pd.concat(frames, ignore_index=True)
cols = ["pm25", "pm10", "no2", "so2", "co", "o3"]

# Inject ~3% missing values per pollutant column
for c in cols:
    idx = rng.choice(df.index, size=int(0.03 * len(df)), replace=False)
    df.loc[idx, c] = np.nan

# Inject 15 sensor-glitch spikes in PM2.5 (x4 to x6)
spike_idx = rng.choice(df.index[df["pm25"].notna()], size=15, replace=False)
df.loc[spike_idx, "pm25"] = df.loc[spike_idx, "pm25"] * rng.uniform(4, 6, 15)

df[cols] = df[cols].round(2)
out = Path(__file__).parent / "air_quality.csv"
df.to_csv(out, index=False)
print(f"Wrote {len(df)} rows to {out}")
