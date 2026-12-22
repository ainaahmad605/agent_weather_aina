import sys, os
sys.path.append(os.path.abspath("."))

import numpy as np
import pandas as pd
from src.features import impute

df = pd.read_csv("data/raw.csv", parse_dates=["time"])

test = df.copy()
test.loc[100:101, "us_aqi"] = np.nan        # 2-hour gap  -> interpolation
test.loc[500:509, "temperature_2m"] = np.nan  # 10-hour gap -> forward fill
test = test.drop(index=[1000, 1001])          # 2 missing hours

print("Before:", test.shape, test.isna().sum().sum(), "missing")
fixed = impute(test)
print("After: ", fixed.shape, fixed.isna().sum().sum(), "missing")
