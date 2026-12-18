import pandas as pd

weather = pd.read_csv("data/weather_forecast.csv", parse_dates=["time"])
aqi = pd.read_csv("data/air_quality_forecast.csv", parse_dates=["time"])

print("Weather:", weather.shape)
print("AQI:", aqi.shape)

# inner = keep only hours present in BOTH tables
df = pd.merge(weather, aqi, on="time", how="inner")

print("Merged:", df.shape)
print(df.head())
print(df.isna().sum())

df.to_csv("data/merged_forecast.csv", index=False)
print("Saved!")