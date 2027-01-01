import os
import pandas as pd
import matplotlib.pyplot as plt

files = ["results/classical_models.csv", "results/prophet_models.csv", "results/lstm.csv"]
allres = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
allres["metric"] = allres["target"].str.replace("target_", "", regex=False)

# best model per metric = lowest RMSE (MAE breaks ties)
best = (allres[allres["model"] != "naive"]
        .sort_values(["metric", "RMSE", "MAE"])
        .groupby("metric").head(1)
        .reset_index(drop=True))
naive = allres[allres["model"] == "naive"].set_index("metric")["RMSE"]
best["naive_RMSE"] = best["metric"].map(naive)
best["improvement_%"] = ((1 - best["RMSE"] / best["naive_RMSE"]) * 100).round(1)

print("All models:\n", allres.pivot(index="metric", columns="model", values="RMSE").round(3))
print("\nBest per metric:\n", best[["metric", "model", "RMSE", "naive_RMSE", "improvement_%"]])

os.makedirs("results", exist_ok=True)
allres.to_csv("results/all_models.csv", index=False)
best.to_csv("results/best_models.csv", index=False)

# chart: RMSE relative to naive (below 1 = better than naive)
pivot = allres.pivot(index="metric", columns="model", values="RMSE")
rel = pivot.div(pivot["naive"], axis=0).drop(columns="naive")
rel.plot(kind="bar", figsize=(12, 5))
plt.axhline(1, color="black", linestyle="--", label="naive")
plt.ylabel("RMSE / naive RMSE (lower is better)")
plt.title("Model comparison per metric")
plt.legend()
plt.tight_layout()
os.makedirs("plots", exist_ok=True)
plt.savefig("plots/model_comparison.png", dpi=120)
print("Saved plots/model_comparison.png")