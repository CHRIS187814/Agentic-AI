"""AnalysisPlugin: statistics and classification (chain steps 3 and 4)."""
import json
from typing import Annotated

import pandas as pd
from semantic_kernel.functions import kernel_function

from .common import pack, unpack

MIN_INNINGS = 5  # fewer innings than this -> "Insufficient data"


def assign_role(innings: int, average: float, strike_rate: float) -> str:
    if innings < MIN_INNINGS:
        return "Insufficient data"
    if strike_rate >= 140 and average >= 30:
        return "Elite Aggressor"
    if strike_rate >= 140:
        return "Power Hitter"
    if average >= 40:
        return "Anchor"
    if average >= 30:
        return "Consistent Contributor"
    return "Developing"


class AnalysisPlugin:
    @kernel_function(
        name="calculate_player_stats",
        description="Aggregate cleaned innings into per-player runs, average, strike rate and boundary share.",
    )
    def calculate_player_stats(
        self, data_json: Annotated[str, "JSON payload from validate_and_clean"]
    ) -> Annotated[str, "JSON payload with one record per player"]:
        payload = unpack(data_json)
        df = pd.DataFrame(payload["records"])
        needed = ["player", "match_id", "runs", "balls", "fours", "sixes", "dismissed"]
        missing = [c for c in needed if c not in df.columns]
        if missing:
            raise ValueError(f"Input is missing column(s) {missing}. Run validate_and_clean first.")

        stats = (
            df.groupby("player")
            .agg(
                innings=("match_id", "count"),
                runs=("runs", "sum"),
                balls=("balls", "sum"),
                fours=("fours", "sum"),
                sixes=("sixes", "sum"),
                dismissals=("dismissed", "sum"),
                highest=("runs", "max"),
            )
            .reset_index()
        )
        # average = runs per dismissal (if never dismissed, divide by 1)
        stats["average"] = (stats["runs"] / stats["dismissals"].clip(lower=1)).round(2)
        stats["strike_rate"] = (stats["runs"] / stats["balls"] * 100).round(2)
        boundary_runs = stats["fours"] * 4 + stats["sixes"] * 6
        stats["boundary_pct"] = (boundary_runs / stats["runs"].where(stats["runs"] > 0) * 100).fillna(0).round(2)
        stats = stats.sort_values("runs", ascending=False)

        meta = dict(payload["meta"])
        meta["players"] = len(stats)
        return pack("stats", json.loads(stats.to_json(orient="records")), meta)

    @kernel_function(
        name="classify_players",
        description="Assign each player a batting role (Anchor, Power Hitter, ...) from average and strike rate.",
    )
    def classify_players(
        self, data_json: Annotated[str, "JSON payload from calculate_player_stats"]
    ) -> Annotated[str, "JSON payload with a 'role' for each player"]:
        payload = unpack(data_json)
        records = payload["records"]
        for r in records:
            for key in ("innings", "average", "strike_rate"):
                if key not in r:
                    raise ValueError(f"Records lack '{key}'. Run calculate_player_stats first.")
            r["role"] = assign_role(r["innings"], r["average"], r["strike_rate"])
        meta = dict(payload["meta"])
        meta["min_innings_for_role"] = MIN_INNINGS
        return pack("classified", records, meta)
