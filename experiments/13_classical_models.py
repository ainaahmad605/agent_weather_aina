import sys, os
sys.path.append(os.path.abspath("."))
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import roc_auc_score, brier_score_loss
from src.hopsworks_utils import get_feature_store
from src.train_utils import load_training_data, feature_columns, time_split, scores, naive_prediction, TARGETS

project, fs = get_feature_store()
df = load_training_data(fs)
train, val = time_split(df)
X = feature_columns(df)
print("Train:", train.shape, "Val:", val.shape, "Features:", len(X))

rows = []
for t in TARGETS:
    rows.append({"target": t, "model": "naive", **scores(val[t], naive_prediction(val, t))})

    ridge = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(train[X], train[t])
    rows.append({"target": t, "model": "ridge", **scores(val[t], ridge.predict(val[X]))})

    rf = RandomForestRegressor(n_estimators=100, max_depth=15, min_samples_leaf=5,
                               n_jobs=-1, random_state=42).fit(train[X], train[t])
    rows.append({"target": t, "model": "random_forest", **scores(val[t], rf.predict(val[X]))})
    print("done:", t)

res = pd.DataFrame(rows).round(3)
print(res.to_string(index=False))

# Rain probability (classifier)
clf = RandomForestClassifier(n_estimators=100, max_depth=15, min_samples_leaf=5,
                             n_jobs=-1, random_state=42).fit(train[X], train["target_rain"])
p = clf.predict_proba(val[X])[:, 1]
y = val["target_rain"]
print("\nRain rate in validation:", round(y.mean(), 3))
print("RF classifier  AUC:", round(roc_auc_score(y, p), 3), " Brier:", round(brier_score_loss(y, p), 4))
print("Always 0%      Brier:", round(brier_score_loss(y, [0] * len(y)), 4))

os.makedirs("results", exist_ok=True)
res.to_csv("results/classical_models.csv", index=False)