"""Generate a SIMULATED cricket batting dataset (one row per innings).

Players are fictional. Dirty rows are injected on purpose (missing values,
non-numeric text, negative numbers, impossible boundary counts, duplicates)
so the cleaning step of the function chain has real work to do.

Run:  python data/generate_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)

# player: (mean runs per innings, typical strike rate)
PLAYERS = {
    "Arjun Mehta": (48, 128),
    "Rohan Iyer": (38, 148),
    "Vikram Rao": (34, 122),
    "Karan Sethi": (22, 152),
    "Aman Verma": (30, 126),
    "Dev Nair": (16, 118),
    "Ishaan Bose": (28, 144),
    "Sameer Khan": (18, 135),
    "Tanmay Joshi": (26, 115),
    "Nikhil Reddy": (12, 130),
}

rows = []
for player, (mean_runs, sr) in PLAYERS.items():
    for i in range(1, int(rng.integers(18, 29)) + 1):
        runs = int(min(rng.exponential(mean_runs), 160))
        if runs == 0:
            balls = int(rng.integers(1, 6))
        else:
            balls = max(1, int(round(runs / (sr / 100) * rng.lognormal(0, 0.12))))
        boundary_runs = runs * rng.uniform(0.3, 0.6)
        sixes = int(boundary_runs * 0.35 // 6)
        fours = int(boundary_runs * 0.65 // 4)
        rows.append(
            {
                "player": player,
                "match_id": f"M{i:02d}",
                "runs": runs,
                "balls": balls,
                "fours": fours,
                "sixes": sixes,
                "dismissed": int(rng.random() < 0.8),
            }
        )

df = pd.DataFrame(rows).astype(object)

# ---- inject dirty data ----
bad = rng.choice(len(df), size=13, replace=False)
df.loc[bad[0:4], "runs"] = np.nan          # missing runs
df.loc[bad[4:7], "balls"] = 0              # zero balls faced (impossible)
df.loc[bad[7:9], "runs"] = -5              # negative runs
df.loc[bad[9:11], "balls"] = "abc"         # non-numeric text
df.loc[bad[11:13], ["runs", "fours"]] = [10, 40]  # 40 fours cannot fit in 10 runs
dupes = df.sample(3, random_state=1)       # duplicated innings
df = pd.concat([df, dupes], ignore_index=True)

out = Path(__file__).parent / "batting_innings.csv"
df.to_csv(out, index=False)
print(f"Wrote {len(df)} rows to {out}")
