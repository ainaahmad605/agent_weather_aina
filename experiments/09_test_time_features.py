import sys, os
sys.path.append(os.path.abspath("."))

import pandas as pd
from src.features import impute, add_time_features

df = pd.read_csv("data/raw.csv", parse_dates=["time"])
df = impute(df)
df = add_time_features(df)

print(df.shape)
print(df[["time", "hour", "hour_sin", "hour_cos", "month", "wind_direction_10m", "wind_dir_sin", "wind_dir_cos"]].head(6))