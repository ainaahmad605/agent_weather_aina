import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# What we predict (regression). Rain probability is handled separately (classifier).
TARGETS = {
    "target_temperature_2m": "temperature_2m",
    "target_relative_humidity_2m": "relative_humidity_2m",
    "target_precipitation": "precipitation",
    "target_wind_speed_10m": "wind_speed_10m",
    "target_wind_dir_sin": "wind_dir_sin",
    "target_wind_dir_cos": "wind_dir_cos",
    "target_us_aqi": "us_aqi",
    "target_uv_index": "uv_index",
}

SPLIT_DATE = "2026-10-01"   # train before, validate from here (Oct to Dec: includes smog start)
NOT_FEATURES = {"time", "city", "timestamp"}


def load_training_data(fs=None, path="data/features.csv"):
    """From Hopsworks if fs is given (the brief), else from the CSV. Only rows with targets."""
    if fs is not None:
        df = fs.get_feature_group("lahore_features", version=1).read()
        df["time"] = pd.to_datetime(df["time"], utc=True)
    else:
        df = pd.read_csv(path, parse_dates=["time"])
        df["time"] = df["time"].dt.tz_localize("Asia/Karachi").dt.tz_convert("UTC")
    df = df.sort_values("time").reset_index(drop=True)
    target_cols = [c for c in df.columns if c.startswith("target_")]
    return df.dropna(subset=target_cols).reset_index(drop=True)


def feature_columns(df):
    """Every column except keys, time and targets. All values are known at time t."""
    return [c for c in df.columns if c not in NOT_FEATURES and not c.startswith("target_")]


def time_split(df, split_date=SPLIT_DATE, gap_hours=24):
    """Time-based split, no shuffling. A 24h gap stops train targets peeking into validation."""
    split = pd.Timestamp(split_date, tz="Asia/Karachi").tz_convert("UTC")
    train = df[df["time"] < split - pd.Timedelta(hours=gap_hours)]
    val = df[df["time"] >= split]
    return train, val


def scores(y_true, y_pred):
    return {
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "R2": float(r2_score(y_true, y_pred)),
    }


def naive_prediction(df, target):
    """Naive baseline: tomorrow at this hour = value right now (= 24h before the target time)."""
    return df[TARGETS[target]]