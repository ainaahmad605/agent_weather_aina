import requests
import pandas as pd

LAT, LON = 31.55, 74.34
TZ = "Asia/Karachi"
WEATHER_VARS = "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m"
AQI_VARS = "us_aqi,pm2_5,pm10,uv_index"


def fetch_weather(start, end):
    """Past weather from the archive API. Dates like '2026-12-01'."""
    r = requests.get("https://archive-api.open-meteo.com/v1/archive", params={
        "latitude": LAT, "longitude": LON,
        "start_date": start, "end_date": end,
        "hourly": WEATHER_VARS, "timezone": TZ,
    }, timeout=60)
    r.raise_for_status()          # stop with a clear error if the API fails
    df = pd.DataFrame(r.json()["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    return df


def fetch_aqi(start, end):
    """Past air quality + UV. Dates like '2026-12-01'."""
    r = requests.get("https://air-quality-api.open-meteo.com/v1/air-quality", params={
        "latitude": LAT, "longitude": LON,
        "start_date": start, "end_date": end,
        "hourly": AQI_VARS, "timezone": TZ,
    }, timeout=60)
    r.raise_for_status()
    df = pd.DataFrame(r.json()["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    return df


def fetch_all(start, end):
    """Weather + air quality merged, one row per hour."""
    return pd.merge(fetch_weather(start, end), fetch_aqi(start, end), on="time", how="inner")