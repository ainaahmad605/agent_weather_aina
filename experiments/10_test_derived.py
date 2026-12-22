import sys, os
sys.path.append(os.path.abspath("."))

import pandas as pd
from src.features import impute, add_time_features, add_derived_features

df = pd.read_csv("data/raw.csv", parse_dates=["time"])
df = impute(df)
df = add_time_features(df)
df = add_derived_features(df)

print("Shape:", df.shape)
print("Rows with any missing:", df.isna().any(axis=1).sum())   # first 24 rows (no history yet)

df = df.dropna().reset_index(drop=True)
print("After dropna:", df.shape)
print(df[["time", "us_aqi", "us_aqi_lag1", "us_aqi_lag24", "us_aqi_roll24", "us_aqi_diff1"]].head(3))