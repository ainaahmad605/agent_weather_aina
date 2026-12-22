import pandas as pd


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

    num_cols = df.columns
    df[num_cols] = df[num_cols].interpolate(limit=3)     # step 2
    df[num_cols] = df[num_cols].ffill()                  # step 3
    df[num_cols] = df[num_cols].bfill()                  # step 4

    return df.reset_index()