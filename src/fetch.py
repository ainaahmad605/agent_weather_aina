import requests
import pandas as pd
import time

LAT, LON = 31.55, 74.34
TZ = "Asia/Karachi"
WEATHER_VARS = "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m"
AQI_VARS = "us_aqi,pm2_5,pm10,uv_index"

def get_json(url, params, tries=3):
    """Call the API. If it fails, wait and try again (3 tries in total)."""
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, params=params, timeout=30)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:
            print(f"API try {attempt} of {tries} failed: {e}")
            if attempt == tries:
                raise
            time.sleep(10 * attempt)

        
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

def fetch_recent(past_days=3):
    """Latest hours for the live pipeline (forecast API includes recent past hours)."""
    w = get_json("https://api.open-meteo.com/v1/forecast", {
        "latitude": LAT, "longitude": LON,
        "past_days": past_days, "forecast_days": 1,
        "hourly": WEATHER_VARS, "timezone": TZ,
    })
    a = get_json("https://air-quality-api.open-meteo.com/v1/air-quality", {
        "latitude": LAT, "longitude": LON,
        "past_days": past_days, "forecast_days": 1,
        "hourly": AQI_VARS, "timezone": TZ,
    })

    weather = pd.DataFrame(w["hourly"])
    aqi = pd.DataFrame(a["hourly"])
    weather["time"] = pd.to_datetime(weather["time"])
    aqi["time"] = pd.to_datetime(aqi["time"])
    df = pd.merge(weather, aqi, on="time", how="inner")

    # keep only hours that already happened (drop future forecast hours)
    now = pd.Timestamp.now(tz=TZ).floor("h").tz_localize(None)
    return df[df["time"] <= now].reset_index(drop=True)