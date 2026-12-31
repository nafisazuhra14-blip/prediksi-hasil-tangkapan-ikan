import json
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV

df = pd.read_csv("data_tangkapan_ikan.csv")
X = pd.get_dummies(df[["musim", "suhu_udara_c", "curah_hujan_mm",
                       "durasi_melaut_jam"]], columns=["musim"])
y = df["hasil_tangkapan_kg"]
kolom = list(X.columns)

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)


def evaluasi(model, nama):
    p = model.predict(X_te)
    return {
        "model": nama,
        "MAE": round(mean_absolute_error(y_te, p), 2),
        "RMSE": round(float(np.sqrt(mean_squared_error(y_te, p))), 2),
        "R2": round(r2_score(y_te, p), 4),
    }, p


# Baseline
lr = LinearRegression().fit(X_tr, y_tr)
hasil_lr, _ = evaluasi(lr, "Linear Regression")

# Random Forest + tuning
grid = GridSearchCV(
    RandomForestRegressor(random_state=42),
    {"n_estimators": [100, 200, 300],
     "max_depth": [None, 10, 20],
     "min_samples_leaf": [1, 3, 5]},
    cv=5, scoring="neg_mean_absolute_error", n_jobs=-1)
grid.fit(X_tr, y_tr)
rf = grid.best_estimator_
hasil_rf, pred = evaluasi(rf, "Random Forest Regression")
cv_r2 = cross_val_score(rf, X, y, cv=5, scoring="r2")

imp = pd.Series(rf.feature_importances_, index=kolom).sort_values()

metrik = {
    "parameter_terbaik": grid.best_params_,
    "n_data": len(df), "n_latih": len(X_tr), "n_uji": len(X_te),
    "hasil": [hasil_lr, hasil_rf],
    "cv5_r2_mean": round(float(cv_r2.mean()), 4),
    "cv5_r2_std": round(float(cv_r2.std()), 4),
    "feature_importance": {k: round(float(v), 4) for k, v in imp[::-1].items()},
}
json.dump(metrik, open("metrik.json", "w"), indent=2)
joblib.dump({"model": rf, "kolom": kolom}, "model_rf.pkl")

# Gambar 1: aktual vs prediksi
plt.figure(figsize=(4.2, 3.6))
plt.scatter(y_te, pred, s=10, alpha=0.6)
lim = [0, max(y_te.max(), pred.max()) * 1.05]
plt.plot(lim, lim, "r--", lw=1)
plt.xlabel("Aktual (kg)"); plt.ylabel("Prediksi (kg)")
plt.tight_layout(); plt.savefig("gambar_aktual_vs_prediksi.png", dpi=200); plt.close()

# Gambar 2: feature importance
plt.figure(figsize=(4.2, 3.6))
imp.plot(kind="barh")
plt.xlabel("Tingkat kepentingan fitur")
plt.tight_layout(); plt.savefig("gambar_feature_importance.png", dpi=200); plt.close()

print(json.dumps(metrik, indent=2))
