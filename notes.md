# Project notes (for the final report)

## Data sources
- All data comes from Open-Meteo (no API key needed).
- Weather: Historical Weather API (temperature, humidity, rain, wind speed, wind direction).
- Air quality and UV: Air Quality API (US AQI, PM2.5, PM10, UV Index). Values come from the CAMS model, not from a station in Lahore.
- AQICN not used: Open-Meteo already gives US AQI, and one less API means fewer failure points.
- Location: weather grid 31.529, 74.390; air quality grid 31.600, 74.300 (~11 km apart) -> accepted for merging.
- Both sources are merged on time, one row per hour (Asia/Karachi).

## Dataset
- Backfill: 2024-12-01 to 2026-12-16, 17,904 hourly rows, 0 missing values, no time gaps. Fetched month by month.
- After features: 17,880 rows, 65 columns (first 24 rows dropped because they have no 24h history).
- 17,856 rows for training. The newest 24 rows have no target and are used for forecasting only.

## Imputation strategy
1. Add any missing hours as empty rows, so every hour exists.
2. Small gaps (up to 3 hours): linear interpolation, because weather changes smoothly over a few hours.
3. Bigger gaps: forward fill (repeat the last known value), because a straight line over many hours would be a guess.
4. Wind direction: always forward fill. Interpolating between 350 and 10 degrees gives 180, which is the opposite direction.
5. Anything still missing at the very start: back fill.
- The history had no missing values, so this is mainly for live data.

## Data findings
- AQI goes up to 542, but the official US AQI scale tops out at 500. It is probably extreme smog, so I kept it. Alerts will treat anything above 300 as "Hazardous".
- Rain is imbalanced: only about 5.3% of hours have rain (more than 0.1 mm). Compare the rain model with "always predict no rain", which will look surprisingly good.

## Issues and fixes
- pip.exe blocked by Windows App Control -> used `python -m pip`
- Typed .gitignore contents into terminal by mistake -> created the file in VS Code instead
- to_csv failed, data folder missing -> added os.makedirs("data", exist_ok=True)
- Air quality forecast had 5-6 missing values in one run, 0 in the next -> pipeline must always impute
- Air quality forecast is 5 days (120 h), weather is 7 days (168 h) -> used inner merge on time
- First impute() also interpolated the first 3 hours of long gaps, and averaged wind direction wrongly -> now checks the gap size first, and wind direction is forward filled
- Hopsworks needs pandas below 2.4, but I had 3.1.2 -> installed "pandas<2.4"

## To do
- Weather history API is a few days behind -> use the Forecast API with past_days for the hourly job
- Add a wind direction chart to the EDA
Hopsworks sign-up failed in normal browser ('account could not be initialized'), worked in Incognito.
- Hopsworks client 5.3.1 vs server 5.2.5 -> installed hopsworks 5.2.*; this also fixed the confluent_kafka DLL block
- Host is eu-west.cloud.hopsworks.ai (not run.hopsworks.ai)
- HUDI insert works: 10 rows, materialization job ~2.5 min, read back (10, 67)
- Hopsworks check 29 Dec: raw 18,207 rows, features 18,183 rows, 0 duplicates, 0 missing hours, 24 rows without target (newest day)
- Don't start a new insert while a materialization job is running (Hopsworks skips the new job)
- GitHub Action hourly (minute 17) green on 30 Dec, ~1m20s per run. First run failed: secrets missing.
Ridge beats naive on RMSE for all 8 targets:

Metric	Naive	Ridge	Improvement
AQI	40.3	29.5	27% better (biggest win)
Wind speed	3.00	2.35	22%
Precipitation	0.46	0.34	26% (but R² still below 0)
Humidity	7.71	7.09	8%
UV	0.36	0.34	5%
Temperature	1.35	1.33	1.5% (naive is already very good)


## Model results (validation 1 Oct to 28 Dec 2026, RMSE, lower is better)

| Metric | Naive | Ridge | Random Forest | Prophet | Best |
|---|---|---|---|---|---|
| Temperature | 1.353 | 1.333 | 1.296 | 1.780 | Random Forest |
| Humidity | 7.705 | 7.089 | 7.170 | 7.221 | Ridge |
| Precipitation | 0.463 | 0.343 | 0.343 | 0.385 | Random Forest (lower MAE) |
| Wind speed | 3.004 | 2.346 | 2.510 | 2.643 | Ridge |
| Wind dir sin | 0.861 | 0.686 | 0.710 | 0.746 | Ridge |
| Wind dir cos | 0.685 | 0.540 | 0.546 | 0.553 | Ridge |
| AQI | 40.261 | 29.481 | 37.204 | 44.169 | Ridge |
| UV | 0.360 | 0.342 | 0.308 | 0.378 | Random Forest |

- Rain probability (RF classifier): rain in 4.1% of validation hours, AUC 0.712, Brier 0.0393 vs 0.0409 for "always 0%"
- Random Forest is worse for AQI: it cannot predict above the values it saw in training, and Nov-Dec 2026 smog went higher
- Data read from Hopsworks (lahore_features), 16,008 train rows, 2,149 validation rows, 55 features
- Prophet (inputs: time + value now + 24h average) won no metric. It is worse than naive for temperature and AQI: it models smooth daily/yearly cycles, but the next 24h depends mostly on recent values.
- Prophet warning: yearly seasonality with less than 2 years of training data (about 22 months) -> accepted as a known limit.

Final scoreboard (validation 1 Oct to 28 Dec, RMSE):

Metric	Naive	Ridge	RF	Prophet	LSTM	Winner
Temperature	1.353	1.333	1.296	1.780	1.797	Random Forest
Humidity	7.705	7.089	7.170	7.221	7.267	Ridge
Precipitation	0.463	0.343	0.343	0.385	0.329	LSTM
Wind speed	3.004	2.346	2.510	2.643	2.324	LSTM
Wind dir sin	0.861	0.686	0.710	0.746	0.686	LSTM (lower MAE)
Wind dir cos	0.685	0.540	0.546	0.553	0.532	LSTM
AQI	40.261	29.481	37.204	44.169	35.206	Ridge
UV	0.360	0.342	0.308	0.378	0.390	Random Forest