import sys, os
sys.path.append(os.path.abspath("."))

import pandas as pd
from src.hopsworks_utils import get_feature_store, add_keys, get_fg

project, fs = get_feature_store()

raw = add_keys(pd.read_csv("data/raw.csv", parse_dates=["time"]))
feat = add_keys(pd.read_csv("data/features.csv", parse_dates=["time"]))
print("Raw:", raw.shape, "Features:", feat.shape)

raw_fg = get_fg(fs, "lahore_raw", "Hourly raw observations, Open-Meteo, Lahore")
raw_fg.insert(raw, write_options={"wait_for_job": True})
print("Raw uploaded")

feat_fg = get_fg(fs, "lahore_features", "Hourly features + 24h targets, Lahore")
feat_fg.insert(feat, write_options={"wait_for_job": True})
print("Features uploaded")

print("Check raw:", raw_fg.read().shape)
print("Check features:", feat_fg.read().shape)