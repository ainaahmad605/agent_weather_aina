import sys, os, logging
sys.path.append(os.path.abspath("."))
import pandas as pd
from prophet import Prophet
from src.hopsworks_utils import get_feature_store
from src.train_utils import load_training_data, time_split, scores, TARGETS

logging.getLogger("cmdstanpy").setLevel(logging.WARNING)

project, fs = get_feature_store()
df = load_training_data(fs)
train, val = time_split(df)


def prophet_frame(d, target):
    """Prophet needs: ds = time we predict FOR (t + 24h, Lahore time, no timezone), y = target.
    Extra inputs: the value right now and its 24h average, so Prophet knows the recent level."""
    base = TARGETS[target]
    roll = f"{base}_roll24" if f"{base}_roll24" in d else base
    return pd.DataFrame({
        "ds": (d["time"] + pd.Timedelta(hours=24)).dt.tz_convert("Asia/Karachi").dt.tz_localize(None),
        "y": d[target].values,
        "now": d[base].values,
        "now_roll24": d[roll].values,
    })


rows = []
for target in TARGETS:
    tr, va = prophet_frame(train, target), prophet_frame(val, target)
    m = Prophet(daily_seasonality=True, weekly_seasonality=False, yearly_seasonality=True)
    m.add_regressor("now")
    m.add_regressor("now_roll24")
    m.fit(tr)
    pred = m.predict(va.drop(columns="y"))["yhat"].values
    rows.append({"target": target, "model": "prophet", **scores(va["y"], pred)})
    print("done:", target)

res = pd.DataFrame(rows).round(3)
print(res.to_string(index=False))
os.makedirs("results", exist_ok=True)
res.to_csv("results/prophet_models.csv", index=False)