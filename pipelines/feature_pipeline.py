import sys, os
sys.path.append(os.path.abspath("."))

from src.fetch import fetch_recent
from src.features import build_features
from src.hopsworks_utils import get_feature_store, add_keys, get_fg

raw = fetch_recent(past_days=int(os.getenv("PAST_DAYS", 3)))
print("Fetched:", raw.shape, raw["time"].min(), "to", raw["time"].max())

feat = build_features(raw)      # same function as the backfill
print("Features:", feat.shape)

project, fs = get_feature_store()

raw_fg = get_fg(fs, "lahore_raw", "Hourly raw observations, Open-Meteo, Lahore")
raw_fg.insert(add_keys(raw), write_options={"wait_for_job": False})

feat_fg = get_fg(fs, "lahore_features", "Hourly features + 24h targets, Lahore")
feat_fg.insert(add_keys(feat), write_options={"wait_for_job": False})

print("Inserted raw:", len(raw), "rows, features:", len(feat), "rows")