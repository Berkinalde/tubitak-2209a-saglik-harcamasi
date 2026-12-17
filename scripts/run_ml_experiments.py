"""
TÜBİTAK 2209-A Sağlık Harcaması Projesi — 5. ve 6. Aşama: Altı ML Deneyi & Karşılaştırma

Hedef değişken: health_exp_next_year_pct_gdp (t+1 yılı sağlık harcaması, % GSYİH)
Zaman bölünmesi (sızıntısız):
  - Eğitim (Train):     t = 2015..2019 -> t+1 = 2016..2020 (130 satır)
  - Doğrulama (Val):    t = 2020       -> t+1 = 2021       (26 satır, hiperparametre seçimi)
  - Test (Holdout):     t = 2021       -> t+1 = 2022       (26 satır, nihai değerlendirme)

6 Ana Deney (Yapısal göstergeler):
  3 model (Doğrusal Regresyon, Random Forest, XGBoost) x 2 özellik seti (VZA'sız, VZA'lı)
Ek Karşılaştırma (Referans / Otokorelasyon kontrolü):
  Naive Persistence (ŷ_{t+1} = y_t) ve t yılı harcaması eklenmiş (Lag-1) modeller

Çıktılar:
  - results/ml_experiment_results.csv
  - results/test_predictions_2022.csv
"""

from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

ROOT = Path(__file__).resolve().parent.parent
IN_PATH = ROOT / "data" / "processed" / "panel_with_dea.csv"
RES_DIR = ROOT / "results"
RES_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "health_exp_next_year_pct_gdp"

BASE_FEATURES = [
    "pop_65_plus_pct",
    "gdp_per_capita_ppp",
    "obesity_pct",
    "physicians_per_1000",
    "hospital_beds_per_1000",
    "life_expectancy_years",
]

DEA_FEATURE = ["dea_bcc_input_score"]


def eval_metrics(y_true, y_pred):
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(root_mean_squared_error(y_true, y_pred)),
    }


def fit_and_select(model_name: str, X_tr, y_tr, X_val, y_val, X_trval, y_trval, X_te, y_te):
    if model_name == "LinearRegression":
        def make():
            return Pipeline([("scaler", StandardScaler()), ("lr", LinearRegression())])

        m_val = make().fit(X_tr, y_tr)
        val_m = eval_metrics(y_val, m_val.predict(X_val))

        m_te = make().fit(X_trval, y_trval)
        preds_te = m_te.predict(X_te)
        te_m = eval_metrics(y_te, preds_te)
        return val_m, te_m, preds_te, "default"

    if model_name == "RandomForest":
        grid = [
            {"n_estimators": 300, "max_depth": d, "min_samples_leaf": leaf, "random_state": 42}
            for d in [3, 5, 8, None]
            for leaf in [1, 2, 4]
        ]
        best_val = None
        best_params = None
        for params in grid:
            m = RandomForestRegressor(**params).fit(X_tr, y_tr)
            vm = eval_metrics(y_val, m.predict(X_val))
            if best_val is None or vm["rmse"] < best_val["rmse"]:
                best_val = vm
                best_params = params

        m_te = RandomForestRegressor(**best_params).fit(X_trval, y_trval)
        preds_te = m_te.predict(X_te)
        te_m = eval_metrics(y_te, preds_te)
        tag = f"depth={best_params['max_depth']},leaf={best_params['min_samples_leaf']}"
        return best_val, te_m, preds_te, tag

    if model_name == "XGBoost":
        grid = [
            {
                "n_estimators": n_est,
                "max_depth": d,
                "learning_rate": lr,
                "subsample": 0.85,
                "colsample_bytree": 0.85,
                "reg_lambda": 2.0,
                "random_state": 42,
                "verbosity": 0,
            }
            for n_est in [50, 100, 200]
            for d in [2, 3, 4]
            for lr in [0.03, 0.08]
        ]
        best_val = None
        best_params = None
        for params in grid:
            m = XGBRegressor(**params).fit(X_tr, y_tr)
            vm = eval_metrics(y_val, m.predict(X_val))
            if best_val is None or vm["rmse"] < best_val["rmse"]:
                best_val = vm
                best_params = params

        m_te = XGBRegressor(**best_params).fit(X_trval, y_trval)
        preds_te = m_te.predict(X_te)
        te_m = eval_metrics(y_te, preds_te)
        tag = f"n={best_params['n_estimators']},d={best_params['max_depth']},lr={best_params['learning_rate']}"
        return best_val, te_m, preds_te, tag

    raise ValueError(model_name)


def run_suite(df: pd.DataFrame, include_lag1: bool, suite_label: str):
    train = df[df["year"] <= 2019]
    val = df[df["year"] == 2020]
    trval = df[df["year"] <= 2020]
    test = df[df["year"] == 2021]

    y_tr = train[TARGET].to_numpy()
    y_val = val[TARGET].to_numpy()
    y_trval = trval[TARGET].to_numpy()
    y_te = test[TARGET].to_numpy()

    extra = ["health_exp_pct_gdp"] if include_lag1 else []
    feature_sets = [
        ("VZA_yok", extra + BASE_FEATURES),
        ("VZA_var", extra + BASE_FEATURES + DEA_FEATURE),
    ]

    rows = []
    test_preds = {}
    for model_name in ["LinearRegression", "RandomForest", "XGBoost"]:
        for fs_name, cols in feature_sets:
            val_m, te_m, preds_te, tag = fit_and_select(
                model_name,
                train[cols], y_tr,
                val[cols], y_val,
                trval[cols], y_trval,
                test[cols], y_te,
            )
            rows.append({
                "suite": suite_label,
                "model": model_name,
                "feature_set": fs_name,
                "n_features": len(cols),
                "val_mae": round(val_m["mae"], 4),
                "val_rmse": round(val_m["rmse"], 4),
                "test_mae": round(te_m["mae"], 4),
                "test_rmse": round(te_m["rmse"], 4),
                "best_params": tag,
            })
            test_preds[f"{suite_label}_{model_name}_{fs_name}"] = preds_te
    return rows, test_preds


def main():
    df = pd.read_csv(IN_PATH)
    test = df[df["year"] == 2021].copy().reset_index(drop=True)

    # Naive persistence baseline: y_hat(t+1) = y(t)
    naive_m = eval_metrics(test[TARGET], test["health_exp_pct_gdp"])

    rows_struct, preds_struct = run_suite(df, include_lag1=False, suite_label="Yapisal")
    rows_lag1, preds_lag1 = run_suite(df, include_lag1=True, suite_label="Lag1_Dahil")

    res_df = pd.DataFrame(rows_struct + rows_lag1)
    res_df.to_csv(RES_DIR / "ml_experiment_results.csv", index=False)

    pred_df = test[["iso3", "country", "year", "target_year", "health_exp_pct_gdp", TARGET, "dea_bcc_input_score"]].copy()
    for k, v in {**preds_struct, **preds_lag1}.items():
        pred_df[k] = np.round(v, 3)
    pred_df.to_csv(RES_DIR / "test_predictions_2022.csv", index=False)

    print("=== 6 ANA ML DENEYI (Yapisal Gostergeler: 2021 -> 2022 Test) ===")
    print(res_df[res_df["suite"] == "Yapisal"][["model", "feature_set", "val_mae", "val_rmse", "test_mae", "test_rmse", "best_params"]].to_string(index=False))

    print("\n=== VZA KATKISI (Yapisal — Test Hatasindaki Degisim: VZA_var - VZA_yok) ===")
    sub = res_df[res_df["suite"] == "Yapisal"]
    for m in ["LinearRegression", "RandomForest", "XGBoost"]:
        no_vza = sub[(sub["model"] == m) & (sub["feature_set"] == "VZA_yok")].iloc[0]
        w_vza = sub[(sub["model"] == m) & (sub["feature_set"] == "VZA_var")].iloc[0]
        d_mae = w_vza["test_mae"] - no_vza["test_mae"]
        d_rmse = w_vza["test_rmse"] - no_vza["test_rmse"]
        print(f"{m:<18} | ΔMAE: {d_mae:+.4f} | ΔRMSE: {d_rmse:+.4f}")

    print("\n=== EK REFERANS: Naive Persistence (y_hat = y_t) & Lag-1 Dahil Modeller ===")
    print(f"Naive Persistence (y_2022 = y_2021) -> Test MAE: {naive_m['mae']:.4f} | Test RMSE: {naive_m['rmse']:.4f}")
    print(res_df[res_df["suite"] == "Lag1_Dahil"][["model", "feature_set", "test_mae", "test_rmse"]].to_string(index=False))

    print("\n=== TURKIYE 2022 TAHMINI (Gercek: 3.703% GSYIH) ===")
    tr_row = pred_df[pred_df["iso3"] == "TUR"].iloc[0]
    for col in [c for c in pred_df.columns if c.startswith("Yapisal_")]:
        print(f"  {col:<35}: {tr_row[col]:.3f}% (Hata: {tr_row[col] - tr_row[TARGET]:+.3f})")


if __name__ == "__main__":
    main()
