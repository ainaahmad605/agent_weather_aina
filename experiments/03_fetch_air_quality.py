import os
import requests
import pandas as pd

url = "https://air-quality-api.open-meteo.com/v1/air-quality"
params = {
    "latitude": 31.55,
    "longitude": 74.34,
    "hourly": "us_aqi,pm2_5,pm10,uv_index",
    "timezone": "Asia/Karachi",
}

data = requests.get(url, params=params).json()

df = pd.DataFrame(data["hourly"])
df["time"] = pd.to_datetime(df["time"])

print(data["hourly_units"])   # units of each column
print(df.head(15))
print(df.shape)
print(df.isna().sum())        # how many missing values per column

os.makedirs("data", exist_ok=True)
df.to_csv("data/air_quality_forecast.csv", index=False)
print("Saved!")
print(data["latitude"], data["longitude"])