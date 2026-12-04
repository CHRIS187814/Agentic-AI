"""DataPlugin: loading and cleaning (chain steps 1 and 2)."""
import json
from pathlib import Path
from typing import Annotated

import pandas as pd
from semantic_kernel.functions import kernel_function

from .common import pack, unpack

REQUIRED_COLUMNS = ["player", "match_id", "runs", "balls", "fours", "sixes", "dismissed"]
NUMERIC_COLUMNS = ["runs", "balls", "fours", "sixes", "dismissed"]


class DataPlugin:
    @kernel_function(
        name="load_data",
        description="Load a batting-innings CSV file and return its raw rows as a JSON payload.",
    )
    def load_data(
        self, file_path: Annotated[str, "Path to a CSV file"]
    ) -> Annotated[str, "JSON payload with raw records"]:
        path = Path(str(file_path).strip())
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        if path.suffix.lower() != ".csv":
            raise ValueError(f"Expected a .csv file, got '{path.suffix}'.")
        df = pd.read_csv(path, dtype=str)  # keep raw text; cleaning happens next step
        if df.empty:
            raise ValueError("The file contains no rows.")
        records = json.loads(df.to_json(orient="records"))
        return pack("loaded", records, {"source": path.name, "rows_loaded": len(df)})

    @kernel_function(
        name="validate_and_clean",
        description=(
            "Validate batting records: fix types, drop missing values, duplicates, "
            "invalid numbers and impossible boundary counts."
        ),
    )
    def validate_and_clean(
        self, data_json: Annotated[str, "JSON payload from load_data"]
    ) -> Annotated[str, "JSON payload with cleaned records and a cleaning report"]:
        payload = unpack(data_json)
        df = pd.DataFrame(payload["records"])

        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required column(s): {missing_cols}")

        rows_in = len(df)
        report = {}

        def drop(frame: pd.DataFrame, mask: pd.Series, reason: str) -> pd.DataFrame:
            report[reason] = int(mask.sum())
            return frame[~mask]

        df = df[REQUIRED_COLUMNS].copy()
        df["player"] = df["player"].astype("string").str.strip()
        for col in NUMERIC_COLUMNS:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # 1. missing, empty or non-numeric values
        mask = df.isna().any(axis=1) | (df["player"].fillna("") == "")
        df = drop(df, mask, "missing_or_non_numeric")
        # 2. duplicate innings
        df = drop(df, df.duplicated(subset=["player", "match_id"], keep="first"), "duplicate_innings")
        # 3. impossible values
        bad = (
            (df["runs"] < 0)
            | (df["balls"] <= 0)
            | (df["fours"] < 0)
            | (df["sixes"] < 0)
            | (~df["dismissed"].isin([0, 1]))
        )
        df = drop(df, bad, "invalid_values")
        # 4. boundaries cannot score more runs than the innings total
        df = drop(df, df["fours"] * 4 + df["sixes"] * 6 > df["runs"], "impossible_boundaries")

        if df.empty:
            raise ValueError("No valid records remain after cleaning.")

        for col in NUMERIC_COLUMNS:
            df[col] = df[col].astype(int)
        df["player"] = df["player"].astype(str)

        meta = dict(payload["meta"])
        meta["rows_after_cleaning"] = len(df)
        meta["cleaning_report"] = report
        meta["rows_dropped"] = rows_in - len(df)
        return pack("cleaned", json.loads(df.to_json(orient="records")), meta)
