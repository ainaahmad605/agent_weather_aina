import os
import requests
import pandas as pd

LAT, LON = 31.55, 74.34
START, END = "2026-12-01", "2026-12-07"

# 1) Past weather (archive API)
w = requests.get("https://archive-api.open-meteo.com/v1/archive", params={
    "latitude": LAT, "longitude": LON,
    "start_date": START, "end_date": END,
    "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m",
    "timezone": "Asia/Karachi",
}).json()
weather = pd.DataFrame(w["hourly"])

# 2) Past air quality (same API as before, now with dates)
a = requests.get("https://air-quality-api.open-meteo.com/v1/air-quality", params={
    "latitude": LAT, "longitude": LON,
    "start_date": START, "end_date": END,
    "hourly": "us_aqi,pm2_5,pm10,uv_index",
    "timezone": "Asia/Karachi",
}).json()
aqi = pd.DataFrame(a["hourly"])

# 3) Same steps as before: datetime + merge
weather["time"] = pd.to_datetime(weather["time"])
aqi["time"] = pd.to_datetime(aqi["time"])
df = pd.merge(weather, aqi, on="time", how="inner")

print("Weather:", weather.shape, "AQI:", aqi.shape, "Merged:", df.shape)
print(df.head())
print(df.isna().sum())

os.makedirs("data", exist_ok=True)
df.to_csv("data/history_test_week.csv", index=False)
print("Saved!")