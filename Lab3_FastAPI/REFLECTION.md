# Learning Reflection


## 1. Why did you select this particular application?
Air quality is a real, current problem in Indian cities and it fits data science well: it has time-series data, missing values, outliers and a meaningful derived metric (AQI). I wanted something different from the usual student or sales examples.

## 2. How does your API address a data science problem?
It covers the early stages of a data science workflow behind HTTP endpoints: descriptive statistics, data-quality checks (missing values and outliers), trend analysis and ranking. It also turns raw concentrations into an interpretable AQI category with health advice.

## 3. What custom actions did you implement?
- **Missing-value report** (`GET /missing-report`): count and percentage of missing values per pollutant.
- **Outlier detection** (`GET /outliers/{city}`): IQR and Z-score methods with adjustable threshold.
- **AQI calculator** (`POST /aqi`): sub-index interpolation, dominant pollutant, category and advice.

## 4. What is the significance of the OpenAPI specification?
It is a machine-readable description of the API (endpoints, parameters, request/response schemas). FastAPI generates it from the code, so documentation never goes out of date. It powers Swagger UI and ReDoc for testing, and other tools can use it to generate client code or tests.

## 5. What challenges did you encounter, and how did you resolve them?
NaN values in JSON: pandas returns NaN for missing data, and JSON can't represent it. I fixed it with a _num() helper that converts NaN to None.
Missing and outlier data: the dataset has gaps and spikes, so stats like the mean were skewed (Delhi PM2.5 has skewness around 4). Using dropna() and the IQR and Z-score methods addressed it.
Validating the AQI input: a number can be valid on its own and still be an invalid request, such as fewer than 3 pollutants or no PM. I used Pydantic Field(ge=0) plus a model_validator, and learned that failures return a 422.
Understanding 404 vs 422: an unknown city is a 404 (not found), while a bad parameter type or range is a 422 (invalid input).
Dropdown inputs: using Enum classes for pollutant and method restricts the choices and shows a dropdown in Swagger.

## 6. What improvements would you make in the future?
- Replace the simulated data with real CPCB data and add automated tests.
- Add a CSV upload endpoint so users can analyse their own datasets.
- Add a forecasting model for next-week PM2.5.
- Use a database instead of a CSV loaded at startup, and add date-range filters.
