import requests
import pandas as pd

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 31.55,
    "longitude": 74.34,
    "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m",
    "timezone": "Asia/Karachi",
}

data = requests.get(url, params=params).json()

# "hourly" is a dict of lists -> pandas turns it into a table
df = pd.DataFrame(data["hourly"])
df["time"] = pd.to_datetime(df["time"])   # text -> real date/time

print(df.head())        # first 5 rows
print(df.shape)         # (rows, columns)
print(df.dtypes)        # type of each column

df.to_csv("data/weather_forecast.csv", index=False)
print("Saved!")