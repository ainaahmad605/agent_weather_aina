import sys, os, time
sys.path.append(os.path.abspath("."))

import pandas as pd
from src.fetch import fetch_all

START = "2024-12-01"
END = (pd.Timestamp.today() - pd.Timedelta(days=6)).strftime("%Y-%m-%d")  # archive is a few days behind

all_months = []
month_starts = pd.date_range(START, END, freq="MS")   # 1st of every month

for m in month_starts:
    m_start = m.strftime("%Y-%m-%d")
    m_end = min(m + pd.offsets.MonthEnd(0), pd.Timestamp(END)).strftime("%Y-%m-%d")
    print("Fetching", m_start, "to", m_end)
    df = fetch_all(m_start, m_end)
    all_months.append(df)
    time.sleep(1)   # be polite to the free API

raw = pd.concat(all_months, ignore_index=True)
raw = raw.drop_duplicates(subset="time").sort_values("time")

print("Final shape:", raw.shape)
print("From", raw["time"].min(), "to", raw["time"].max())
print(raw.isna().sum())

os.makedirs("data", exist_ok=True)
raw.to_csv("data/raw.csv", index=False)
print("Saved data/raw.csv")

from src.features import build_features

feat = build_features(raw)
target_cols = [c for c in feat.columns if c.startswith("target_")]

train_ready = feat.dropna(subset=target_cols)        # has targets -> training
forecast_rows = feat[feat[target_cols].isna().all(axis=1)]  # newest 24h -> forecasting

print("Features:", feat.shape)
print("Training rows:", train_ready.shape)
print("Forecast rows:", forecast_rows.shape)
print("Rain hours %:", round(train_ready["target_rain"].mean() * 100, 1))

feat.to_csv("data/features.csv", index=False)
print("Saved data/features.csv")