# Lab 3: AirWatch India API

**Student name:** <Chris Abraham Blessan>
**Registration number:** <24215207>
**Course:** B.Sc. Data Science, Third Year

## 1. Problem Statement and Objectives

Air pollution is a major public-health problem in Indian cities, but raw sensor data is messy: it has missing readings, sensor glitches and no easy way to interpret a pile of concentrations as "is today's air safe?".

This project builds a FastAPI service that lets a user explore daily air-quality data, check its quality, and convert pollutant readings into an Air Quality Index (AQI).

Objectives:
- Build a RESTful API with GET and POST endpoints.
- Implement data-science custom actions (missing-value report, outlier detection, AQI calculation).
- Validate inputs and handle errors with proper HTTP status codes.
- Use the auto-generated OpenAPI specification and Swagger UI for testing.

## 2. Dataset Description

`data/air_quality.csv` has 2,196 rows: daily readings for 6 cities (Delhi, Mumbai, Kolkata, Chennai, Bengaluru, Hyderabad) for 2024.

| Column | Meaning | Unit |
|---|---|---|
| date | Day of reading | YYYY-MM-DD |
| city | City name | - |
| pm25, pm10 | Particulate matter | ug/m3 |
| no2, so2, o3 | Gases | ug/m3 |
| co | Carbon monoxide | mg/m3 |

**Important:** the data is **simulated** by `data/generate_data.py` (seasonal pattern plus random noise, fixed seed). About 3% of values are deliberately missing and 15 PM2.5 spikes were injected so the data-quality endpoints have something to detect. It is not real measurement data. To use real data (e.g. CPCB from https://data.gov.in), replace the CSV, keeping the same column names.

## 3. Installation and Execution

```bash
git clone <your-repo-url>
cd Lab03-FastAPI-DataScience
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open:
- http://127.0.0.1:8000/docs (Swagger UI)
- http://127.0.0.1:8000/redoc
- http://127.0.0.1:8000/openapi.json

Export the OpenAPI specification to a file: `python export_openapi.py`

(If `data/air_quality.csv` is missing, run `python data/generate_data.py`.)

## 4. API Endpoints and Custom Actions

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Welcome message and links |
| GET | `/cities` | Cities, row counts, date range |
| GET | `/summary/{city}?pollutant=pm25` | Descriptive statistics |
| GET | `/trend/{city}?pollutant=pm25` | Monthly average, best and worst month |
| GET | `/ranking?pollutant=pm25` | Cities ranked by average level |
| GET | `/missing-report?city=Delhi` | **Custom action 1:** missing values per column |
| GET | `/outliers/{city}?pollutant=pm25&method=iqr` | **Custom action 2:** outlier detection (IQR or Z-score) |
| POST | `/aqi` | **Custom action 3:** AQI calculator |

### Validation and error handling
- Unknown city: `404` with the list of valid cities.
- Invalid pollutant or method: `422` (restricted to enums).
- `threshold` outside 1-6, `limit` outside 1-100: `422`.
- `/aqi`: negative values `422`; fewer than 3 pollutants `422`; neither PM2.5 nor PM10 `422`.

### AQI method
Each pollutant concentration is converted to a 0-500 sub-index by linear interpolation between breakpoints (CPCB-style bands). The overall AQI is the **highest** sub-index, and that pollutant is the *dominant pollutant*. This is a simplified educational version, not an official AQI.

## 5. Sample Inputs and Outputs

**GET** `/outliers/Delhi?pollutant=pm25&method=iqr&limit=3`
```json
{
  "city": "Delhi", "pollutant": "pm25", "method": "iqr",
  "lower_bound": -69.01, "upper_bound": 290.57,
  "outlier_count": 5, "outlier_percent": 1.39,
  "examples": [
    {"date": "2024-11-18", "value": 848.58},
    {"date": "2024-03-03", "value": 698.65},
    {"date": "2024-10-10", "value": 529.59}
  ]
}
```

**POST** `/aqi`
```json
{"pm25": 145, "pm10": 260, "no2": 62, "so2": 14, "co": 1.4}
```
Response:
```json
{
  "aqi": 319, "category": "Very Poor", "dominant_pollutant": "pm25",
  "sub_indices": {"pm25": 319.2, "pm10": 210.0, "no2": 77.5, "so2": 17.5, "co": 70.0},
  "health_advice": "Respiratory illness on prolonged exposure."
}
```

**Invalid input** `POST /aqi` with `{"pm25": 10, "no2": 5}` returns `422` ("Provide at least 3 pollutant values.").

**GET** `/summary/Atlantis` returns `404` with the available cities.

## 6. Results and Learning Outcomes

- Delhi has the highest average PM2.5 (about 119 ug/m3), Bengaluru the lowest (about 37), in the simulated data.
- Winter months are the most polluted; monsoon months the cleanest.
- PM2.5 in Delhi is strongly right-skewed (skewness about 4), which the outlier endpoint helps explain.
- Learned how FastAPI generates OpenAPI documentation automatically from type hints and Pydantic models, and how validation gives clear 422 errors without extra code.

## 7. Repository Structure

```
main.py              FastAPI application
requirements.txt     Dependencies
openapi.json         Generated OpenAPI specification
export_openapi.py    Script that writes openapi.json
data/                air_quality.csv + generate_data.py
screenshots/         Swagger UI testing screenshots
reflection.md        Learning reflection
```
