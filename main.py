"""AirWatch India API
====================
A FastAPI service for exploring and analysing daily air-quality data of
Indian cities: descriptive statistics, missing-value detection, outlier
detection, monthly trends, city ranking and an AQI calculator.

Run:  uvicorn main:app --reload
Docs: /docs (Swagger UI), /redoc, /openapi.json
"""
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, model_validator

DATA_PATH = Path(__file__).parent / "data" / "air_quality.csv"

tags_metadata = [
    {"name": "General", "description": "Welcome page and dataset information."},
    {"name": "Analysis", "description": "Descriptive statistics, trends and rankings."},
    {"name": "Data Quality", "description": "Custom actions: missing values and outliers."},
    {"name": "AQI", "description": "Custom action: Air Quality Index calculator."},
]

app = FastAPI(
    title="AirWatch India API",
    description=(
        "Explore and analyse daily air-quality readings (PM2.5, PM10, NO2, SO2, "
        "CO, O3) for Indian cities. Built for Lab 3: FastAPI with custom actions "
        "and OpenAPI specification. The bundled dataset is simulated."
    ),
    version="1.0.0",
    openapi_tags=tags_metadata,
)


# --------------------------------------------------------------------------
# Data loading
# --------------------------------------------------------------------------
class Pollutant(str, Enum):
    pm25 = "pm25"
    pm10 = "pm10"
    no2 = "no2"
    so2 = "so2"
    co = "co"
    o3 = "o3"


class OutlierMethod(str, Enum):
    iqr = "iqr"
    zscore = "zscore"


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise RuntimeError(
            f"Dataset not found at {DATA_PATH}. Run: python data/generate_data.py"
        )
    return pd.read_csv(DATA_PATH, parse_dates=["date"])


df = load_data()
CITIES: List[str] = sorted(df["city"].unique())
POLLUTANT_COLS = [p.value for p in Pollutant]


def _num(x) -> Optional[float]:
    """Round a number for JSON; NaN becomes None."""
    return None if pd.isna(x) else round(float(x), 2)


def get_city_df(city: str) -> pd.DataFrame:
    """Case-insensitive city lookup; raises 404 with the valid choices."""
    match = [c for c in CITIES if c.lower() == city.strip().lower()]
    if not match:
        raise HTTPException(
            status_code=404,
            detail=f"City '{city}' not found. Available cities: {CITIES}",
        )
    return df[df["city"] == match[0]]


# --------------------------------------------------------------------------
# AQI logic (simplified Indian CPCB-style sub-index method)
# --------------------------------------------------------------------------
INDEX_BOUNDS = [0, 50, 100, 200, 300, 400, 500]
# Upper concentration limit of each band (ug/m3; CO in mg/m3)
BREAKPOINTS: Dict[str, List[float]] = {
    "pm25": [0, 30, 60, 90, 120, 250, 380],
    "pm10": [0, 50, 100, 250, 350, 430, 550],
    "no2": [0, 40, 80, 180, 280, 400, 520],
    "so2": [0, 40, 80, 380, 800, 1600, 2000],
    "co": [0, 1, 2, 10, 17, 34, 45],
    "o3": [0, 50, 100, 168, 208, 748, 900],
}
CATEGORIES = [
    (50, "Good", "Minimal impact."),
    (100, "Satisfactory", "Minor breathing discomfort to sensitive people."),
    (200, "Moderate", "Breathing discomfort to people with lung or heart disease."),
    (300, "Poor", "Breathing discomfort on prolonged exposure."),
    (400, "Very Poor", "Respiratory illness on prolonged exposure."),
    (500, "Severe", "Affects healthy people; serious impact on those with disease."),
]


def sub_index(pollutant: str, conc: float) -> float:
    """Linear interpolation of a concentration into a 0-500 sub-index."""
    bp = BREAKPOINTS[pollutant]
    if conc >= bp[-1]:
        return 500.0
    for i in range(1, len(bp)):
        if conc <= bp[i]:
            lo_c, hi_c = bp[i - 1], bp[i]
            lo_i, hi_i = INDEX_BOUNDS[i - 1], INDEX_BOUNDS[i]
            return lo_i + (conc - lo_c) * (hi_i - lo_i) / (hi_c - lo_c)
    return 500.0


def categorize(aqi: float):
    for limit, name, advice in CATEGORIES:
        if aqi <= limit:
            return name, advice
    return CATEGORIES[-1][1], CATEGORIES[-1][2]


class AQIRequest(BaseModel):
    """24-hour average concentrations. Provide at least 3, including PM2.5 or PM10."""

    pm25: Optional[float] = Field(None, ge=0, le=2000, description="PM2.5 in ug/m3")
    pm10: Optional[float] = Field(None, ge=0, le=3000, description="PM10 in ug/m3")
    no2: Optional[float] = Field(None, ge=0, le=2000, description="NO2 in ug/m3")
    so2: Optional[float] = Field(None, ge=0, le=3000, description="SO2 in ug/m3")
    co: Optional[float] = Field(None, ge=0, le=100, description="CO in mg/m3")
    o3: Optional[float] = Field(None, ge=0, le=1500, description="O3 in ug/m3")

    model_config = {
        "json_schema_extra": {
            "example": {"pm25": 145, "pm10": 260, "no2": 62, "so2": 14, "co": 1.4}
        }
    }

    @model_validator(mode="after")
    def check_minimum_pollutants(self):
        given = [k for k in POLLUTANT_COLS if getattr(self, k) is not None]
        if len(given) < 3:
            raise ValueError("Provide at least 3 pollutant values.")
        if self.pm25 is None and self.pm10 is None:
            raise ValueError("At least one of pm25 or pm10 is required.")
        return self


class AQIResponse(BaseModel):
    aqi: int
    category: str
    dominant_pollutant: str
    sub_indices: Dict[str, float]
    health_advice: str


# --------------------------------------------------------------------------
# General endpoints
# --------------------------------------------------------------------------
@app.get("/", tags=["General"], summary="Welcome")
def home():
    """Welcome message with links to the documentation."""
    return {
        "message": "Welcome to the AirWatch India API",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json",
        "cities": CITIES,
        "pollutants": POLLUTANT_COLS,
    }


@app.get("/cities", tags=["General"], summary="Dataset overview")
def list_cities():
    """Cities available, row counts and the covered date range."""
    counts = df.groupby("city").size().to_dict()
    return {
        "cities": CITIES,
        "rows_per_city": counts,
        "date_from": df["date"].min().strftime("%Y-%m-%d"),
        "date_to": df["date"].max().strftime("%Y-%m-%d"),
    }


# --------------------------------------------------------------------------
# Analysis endpoints
# --------------------------------------------------------------------------
@app.get("/summary/{city}", tags=["Analysis"], summary="Descriptive statistics")
def summary(
    city: str,
    pollutant: Pollutant = Query(Pollutant.pm25, description="Pollutant to summarise"),
):
    """Count, missing, mean, median, std, min, quartiles, max and skewness."""
    s_all = get_city_df(city)[pollutant.value]
    s = s_all.dropna()
    if s.empty:
        raise HTTPException(status_code=404, detail="No data for this selection.")
    return {
        "city": city.title(),
        "pollutant": pollutant.value,
        "count": int(s.count()),
        "missing": int(s_all.isna().sum()),
        "mean": _num(s.mean()),
        "median": _num(s.median()),
        "std": _num(s.std()),
        "min": _num(s.min()),
        "q25": _num(s.quantile(0.25)),
        "q75": _num(s.quantile(0.75)),
        "max": _num(s.max()),
        "skewness": _num(s.skew()),
    }


@app.get("/trend/{city}", tags=["Analysis"], summary="Monthly average trend")
def trend(
    city: str,
    pollutant: Pollutant = Query(Pollutant.pm25, description="Pollutant to trend"),
):
    """Monthly mean of a pollutant, plus the most and least polluted month."""
    d = get_city_df(city)
    monthly = (
        d.assign(month=d["date"].dt.to_period("M").astype(str))
        .groupby("month")[pollutant.value]
        .mean()
        .round(2)
    )
    return {
        "city": city.title(),
        "pollutant": pollutant.value,
        "monthly_mean": [{"month": m, "mean": _num(v)} for m, v in monthly.items()],
        "worst_month": monthly.idxmax(),
        "best_month": monthly.idxmin(),
    }


@app.get("/ranking", tags=["Analysis"], summary="Rank cities by pollutant")
def ranking(
    pollutant: Pollutant = Query(Pollutant.pm25, description="Pollutant to rank by"),
):
    """Cities ordered from highest to lowest average concentration."""
    means = df.groupby("city")[pollutant.value].mean().sort_values(ascending=False)
    return {
        "pollutant": pollutant.value,
        "ranking": [
            {"rank": i + 1, "city": c, "mean": _num(v)}
            for i, (c, v) in enumerate(means.items())
        ],
    }


# --------------------------------------------------------------------------
# Custom actions: data quality
# --------------------------------------------------------------------------
@app.get("/missing-report", tags=["Data Quality"], summary="Missing value report")
def missing_report(
    city: Optional[str] = Query(None, description="Optional city filter"),
):
    """Custom action 1: missing count and percentage for every pollutant column."""
    d = get_city_df(city) if city else df
    report = {
        c: {
            "missing": int(d[c].isna().sum()),
            "percent": round(float(d[c].isna().mean() * 100), 2),
        }
        for c in POLLUTANT_COLS
    }
    return {
        "scope": city.title() if city else "all cities",
        "rows": int(len(d)),
        "rows_with_any_missing": int(d[POLLUTANT_COLS].isna().any(axis=1).sum()),
        "columns": report,
    }


@app.get("/outliers/{city}", tags=["Data Quality"], summary="Detect outliers")
def outliers(
    city: str,
    pollutant: Pollutant = Query(Pollutant.pm25, description="Pollutant to check"),
    method: OutlierMethod = Query(OutlierMethod.iqr, description="iqr or zscore"),
    threshold: float = Query(3.0, ge=1.0, le=6.0, description="Z-score cut-off (zscore only)"),
    limit: int = Query(10, ge=1, le=100, description="Max outlier rows to return"),
):
    """Custom action 2: flag unusually high or low readings using IQR or Z-score."""
    s = get_city_df(city)[["date", pollutant.value]].dropna()
    vals = s[pollutant.value]
    if len(vals) < 4:
        raise HTTPException(status_code=422, detail="Not enough data to detect outliers.")

    if method == OutlierMethod.iqr:
        q1, q3 = vals.quantile(0.25), vals.quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        mask = (vals < lower) | (vals > upper)
    else:
        std = vals.std()
        if std == 0:
            raise HTTPException(status_code=422, detail="Zero variance; Z-score undefined.")
        z = (vals - vals.mean()) / std
        lower = vals.mean() - threshold * std
        upper = vals.mean() + threshold * std
        mask = z.abs() > threshold

    flagged = s[mask].sort_values(pollutant.value, ascending=False)
    return {
        "city": city.title(),
        "pollutant": pollutant.value,
        "method": method.value,
        "lower_bound": _num(lower),
        "upper_bound": _num(upper),
        "outlier_count": int(mask.sum()),
        "outlier_percent": round(float(mask.mean() * 100), 2),
        "examples": [
            {"date": r["date"].strftime("%Y-%m-%d"), "value": _num(r[pollutant.value])}
            for _, r in flagged.head(limit).iterrows()
        ],
    }


# --------------------------------------------------------------------------
# Custom action: AQI calculator (POST)
# --------------------------------------------------------------------------
@app.post("/aqi", response_model=AQIResponse, tags=["AQI"], summary="Calculate AQI")
def calculate_aqi(reading: AQIRequest):
    """Custom action 3: compute sub-indices, overall AQI (max), category and advice."""
    subs = {
        k: round(sub_index(k, getattr(reading, k)), 1)
        for k in POLLUTANT_COLS
        if getattr(reading, k) is not None
    }
    dominant = max(subs, key=subs.get)
    aqi = round(subs[dominant])
    category, advice = categorize(aqi)
    return AQIResponse(
        aqi=aqi,
        category=category,
        dominant_pollutant=dominant,
        sub_indices=subs,
        health_advice=advice,
    )
