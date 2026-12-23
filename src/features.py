import pandas as pd
import numpy as np


def impute(df):
    """
    Fill missing values. Strategy (for the report):
    1. Make sure every hour exists (add missing hours as empty rows).
    2. Small gaps (up to 3 hours): linear interpolation (values change smoothly).
    3. Bigger gaps: forward fill (repeat last known value).
    4. Anything still missing at the very start: back fill.
    """
    df = df.sort_values("time").set_index("time")
    df = df.asfreq("h")                                  # step 1: no missing hours

    for col in df.columns:
        gap = df[col].isna()
        gap_size = gap.groupby((~gap).cumsum()).transform("sum")
        small = gap & (gap_size <= 3)
        if col != "wind_direction_10m":
            df.loc[small, col] = df[col].interpolate(limit_area="inside")[small]
    df = df.ffill()
    df = df.bfill()
    return df.reset_index()


def add_time_features(df):
    """Time features. sin/cos make cycles smooth (hour 23 is close to hour 0)."""
    df = df.copy()
    t = df["time"]

    df["hour"] = t.dt.hour
    df["day_of_week"] = t.dt.dayofweek      # 0 = Monday
    df["month"] = t.dt.month
    df["day_of_year"] = t.dt.dayofyear

    df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
    df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)
    df["doy_sin"] = np.sin(2 * np.pi * df["day_of_year"] / 365)
    df["doy_cos"] = np.cos(2 * np.pi * df["day_of_year"] / 365)

    # Wind direction (degrees) -> sin/cos, so 359° and 1° look close
    rad = np.deg2rad(df["wind_direction_10m"])
    df["wind_dir_sin"] = np.sin(rad)
    df["wind_dir_cos"] = np.cos(rad)

    return df

BASE_COLS = ["temperature_2m", "relative_humidity_2m", "precipitation",
             "wind_speed_10m", "us_aqi", "uv_index"]


def add_derived_features(df):
    """Lags, rolling means and rate of change. Uses only PAST values (no cheating)."""
    df = df.sort_values("time").copy()
    new = {}
    for col in BASE_COLS:
        new[f"{col}_lag1"] = df[col].shift(1)
        new[f"{col}_lag3"] = df[col].shift(3)
        new[f"{col}_lag24"] = df[col].shift(24)
        new[f"{col}_roll3"] = df[col].rolling(3).mean()
        new[f"{col}_roll24"] = df[col].rolling(24).mean()
        new[f"{col}_diff1"] = df[col].diff(1)
    df = pd.concat([df, pd.DataFrame(new, index=df.index)], axis=1)
    return df

def add_targets(df):
    """Target = value 24 hours later. Last 24 rows get NaN (future unknown)."""
    df = df.sort_values("time").copy()
    for col in BASE_COLS:
        df[f"target_{col}"] = df[col].shift(-24)
    df["target_wind_dir_sin"] = df["wind_dir_sin"].shift(-24)
    df["target_wind_dir_cos"] = df["wind_dir_cos"].shift(-24)
    df["target_rain"] = (df["precipitation"].shift(-24) > 0.1).astype("float")
    df.loc[df["precipitation"].shift(-24).isna(), "target_rain"] = float("nan")
    return df


def build_features(raw):
    """Full pipeline: raw -> clean -> features -> targets."""
    df = impute(raw)
    df = add_time_features(df)
    df = add_derived_features(df)
    df = df.iloc[24:]          # drop first 24 rows (no lag history)
    df = add_targets(df)
    return df.reset_index(drop=True)