import sys, os
sys.path.append(os.path.abspath("."))
import pandas as pd
from src.hopsworks_utils import get_feature_store

project, fs = get_feature_store()

for name in ["lahore_raw", "lahore_features"]:
    df = fs.get_feature_group(name, version=1).read().sort_values("time")
    t = pd.to_datetime(df["time"])
    expected = int((t.max() - t.min()) / pd.Timedelta(hours=1)) + 1
    print(f"\n{name}: {len(df)} rows, {t.min()} to {t.max()}")
    print("  duplicate hours:", df["timestamp"].duplicated().sum())
    print("  missing hours:  ", expected - df["timestamp"].nunique())
    if "target_temperature_2m" in df.columns:
        print("  rows without target:", df["target_temperature_2m"].isna().sum(), "(should be 24 = newest day)")