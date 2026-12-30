import sys, os
sys.path.append(os.path.abspath("."))
import numpy as np
import pandas as pd
import torch
from torch import nn
from src.hopsworks_utils import get_feature_store
from src.train_utils import load_training_data, time_split, scores, TARGETS

torch.manual_seed(42); np.random.seed(42)
WINDOW = 24
INPUTS = ["temperature_2m", "relative_humidity_2m", "precipitation", "wind_speed_10m",
          "us_aqi", "uv_index", "wind_dir_sin", "wind_dir_cos",
          "hour_sin", "hour_cos", "doy_sin", "doy_cos"]
TARGET_COLS = list(TARGETS)

project, fs = get_feature_store()
df = load_training_data(fs)                    # sorted by time, no gaps
train_df, val_df = time_split(df)

# scale with TRAIN statistics only
x_mean, x_std = train_df[INPUTS].mean(), train_df[INPUTS].std()
y_mean, y_std = train_df[TARGET_COLS].mean(), train_df[TARGET_COLS].std()
X_all = ((df[INPUTS] - x_mean) / x_std).values.astype("float32")
Y_all = ((df[TARGET_COLS] - y_mean) / y_std).values.astype("float32")


def windows(idx):
    """For each row i: inputs = rows i-23..i (the last 24 hours), output = targets of row i."""
    idx = [i for i in idx if i >= WINDOW - 1]
    X = np.stack([X_all[i - WINDOW + 1:i + 1] for i in idx])
    return torch.tensor(X), torch.tensor(Y_all[idx]), idx

Xtr, Ytr, _ = windows(train_df.index)
Xva, Yva, va_idx = windows(val_df.index)

# last 10% of TRAIN for early stopping (validation is never used while training)
cut = int(len(Xtr) * 0.9)
Xfit, Yfit, Xes, Yes = Xtr[:cut], Ytr[:cut], Xtr[cut:], Ytr[cut:]


class LSTMModel(nn.Module):
    def __init__(self, n_in, n_out, hidden=64):
        super().__init__()
        self.lstm = nn.LSTM(n_in, hidden, batch_first=True)
        self.head = nn.Linear(hidden, n_out)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.head(out[:, -1, :])        # use the last hour's output


model = LSTMModel(len(INPUTS), len(TARGET_COLS))
opt = torch.optim.Adam(model.parameters(), lr=1e-3)
loss_fn = nn.MSELoss()
best, best_state, patience = 1e9, None, 0
for epoch in range(30):
    model.train()
    perm = torch.randperm(len(Xfit))
    for b in range(0, len(Xfit), 256):
        i = perm[b:b + 256]
        opt.zero_grad()
        loss = loss_fn(model(Xfit[i]), Yfit[i])
        loss.backward()
        opt.step()
    model.eval()
    with torch.no_grad():
        es_loss = loss_fn(model(Xes), Yes).item()
    print(f"epoch {epoch+1:2d}  early-stop loss {es_loss:.4f}")
    if es_loss < best - 1e-4:
        best, best_state, patience = es_loss, {k: v.clone() for k, v in model.state_dict().items()}, 0
    else:
        patience += 1
        if patience >= 4:
            break

model.load_state_dict(best_state)
model.eval()
with torch.no_grad():
    pred = model(Xva).numpy() * y_std.values + y_mean.values
true = df.loc[va_idx, TARGET_COLS].values
rows = [{"target": t, "model": "lstm", **scores(true[:, k], pred[:, k])} for k, t in enumerate(TARGET_COLS)]
res = pd.DataFrame(rows).round(3)
print(res.to_string(index=False))
os.makedirs("results", exist_ok=True)
res.to_csv("results/lstm.csv", index=False)