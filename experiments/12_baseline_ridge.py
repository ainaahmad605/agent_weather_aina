import sys, os
sys.path.append(os.path.abspath("."))
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from src.hopsworks_utils import get_feature_store
from src.train_utils import load_training_data, feature_columns, time_split, scores, naive_prediction, TARGETS

project, fs = get_feature_store()
df = load_training_data(fs)                 # from Hopsworks
train, val = time_split(df)
X_cols = feature_columns(df)
print("Train:", train.shape, "Val:", val.shape, "Features:", len(X_cols))

rows = []
for target in TARGETS:
    rows.append({"target": target, "model": "naive", **scores(val[target], naive_prediction(val, target))})
    model = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    model.fit(train[X_cols], train[target])
    rows.append({"target": target, "model": "ridge", **scores(val[target], model.predict(val[X_cols]))})

res = pd.DataFrame(rows).round(3)
print(res.to_string(index=False))
os.makedirs("results", exist_ok=True)
res.to_csv("results/baseline_vs_ridge.csv", index=False)