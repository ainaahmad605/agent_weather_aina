import os
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/raw.csv", parse_dates=["time"])
os.makedirs("plots", exist_ok=True)

cols = ["temperature_2m", "relative_humidity_2m", "precipitation",
        "wind_speed_10m", "us_aqi", "uv_index"]

fig, axes = plt.subplots(len(cols), 1, figsize=(14, 16), sharex=True)
for ax, col in zip(axes, cols):
    ax.plot(df["time"], df[col], linewidth=0.5)
    ax.set_title(col)
plt.tight_layout()
plt.savefig("plots/raw_timeseries.png", dpi=120)
print("Saved plots/raw_timeseries.png")

print(df[cols].describe().round(1))   # min, max, mean for each column