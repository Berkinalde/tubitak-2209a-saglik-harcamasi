"""
TÜBİTAK 2209-A — COVID Duyarlılık Analizi (Pre-COVID vs COVID) & Ek ML Modelleri Karşılaştırması

1. Pre-COVID (hedef 2018–2019, n=52 OOF) vs COVID & Sonrası (hedef 2020–2022, n=78 OOF) vs Tüm Dönem (n=130)
2. Ekstra ML model aileleri (VZA'sız saf yapısal göstergeler + VZA'lı):
   - Ridge Regression (L2 düzenli doğrusal)
   - ElasticNet (L1+L2 düzenli doğrusal)
   - SVR (RBF çekirdekli destek vektör regresyonu)
   - ExtraTreesRegressor (yüksek varyans azaltıcı ağaç topluluğu)
"""

from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.linear_model import ElasticNet, LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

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
DEA_FEATURES = BASE_FEATURES + ["dea_bcc_input_score"]


def get_models():
    return {
        "LinearRegression": lambda: Pipeline([("sc", StandardScaler()), ("m", LinearRegression())]),
        "Ridge": lambda: Pipeline([("sc", StandardScaler()), ("m", Ridge(alpha=5.0))]),
        "ElasticNet": lambda: Pipeline([("sc", StandardScaler()), ("m", ElasticNet(alpha=0.1, l1_ratio=0.5, random_state=42))]),
        "SVR_RBF": lambda: Pipeline([("sc", StandardScaler()), ("m", SVR(kernel="rbf", C=10.0, epsilon=0.1))]),
        "RandomForest": lambda: RandomForestRegressor(n_estimators=300, max_depth=8, min_samples_leaf=1, random_state=42),
        "ExtraTrees": lambda: ExtraTreesRegressor(n_estimators=300, max_depth=10, min_samples_leaf=1, random_state=42),
        "XGBoost": lambda: xgb.XGBRegressor(
            n_estimators=150, max_depth=3, learning_rate=0.05,
            subsample=0.85, colsample_bytree=0.85, reg_lambda=2.0,
            random_state=42, verbosity=0,
        ),
    }


def eval_expanding_cv(df: pd.DataFrame, test_years_t: list[int], cols: list[str], model_fn):
    y_true, y_pred = [], []
    for ty in test_years_t:
        tr = df[df["year"] < ty]
        te = df[df["year"] == ty]
        m = model_fn().fit(tr[cols], tr[TARGET].to_numpy())
        y_true.append(te[TARGET].to_numpy())
        y_pred.append(m.predict(te[cols]))
    yt = np.concatenate(y_true)
    yp = np.concatenate(y_pred)
    return {
        "mae": round(float(mean_absolute_error(yt, yp)), 4),
        "rmse": round(float(root_mean_squared_error(yt, yp)), 4),
        "r2": round(float(r2_score(yt, yp)), 4),
    }


def eval_naive(df: pd.DataFrame, test_years_t: list[int]):
    sub = df[df["year"].isin(test_years_t)]
    yt = sub[TARGET].to_numpy()
    yp = sub["health_exp_pct_gdp"].to_numpy()
    return {
        "mae": round(float(mean_absolute_error(yt, yp)), 4),
        "rmse": round(float(root_mean_squared_error(yt, yp)), 4),
        "r2": round(float(r2_score(yt, yp)), 4),
    }


def main():
    df = pd.read_csv(IN_PATH)
    models = get_models()

    # Periods (by input year t -> target year t+1):
    # Pre-COVID: t in [2017, 2018] -> target [2018, 2019] (n=52)
    # COVID+Post: t in [2019, 2020, 2021] -> target [2020, 2021, 2022] (n=78)
    # All: t in [2017..2021] -> target [2018..2022] (n=130)
    periods = {
        "PreCOVID_2018_2019": [2017, 2018],
        "COVID_2020_2022": [2019, 2020, 2021],
        "All_2018_2022": [2017, 2018, 2019, 2020, 2021],
    }

    rows = []
    for p_name, yrs in periods.items():
        nm = eval_naive(df, yrs)
        rows.append({"period": p_name, "model": "Naive_Persistence", "feature_set": "Lag1_only", **nm})
        for m_name, m_fn in models.items():
            for fs_name, cols in [("VZA_yok", BASE_FEATURES), ("VZA_var", DEA_FEATURES)]:
                res = eval_expanding_cv(df, yrs, cols, m_fn)
                rows.append({"period": p_name, "model": m_name, "feature_set": fs_name, **res})

    out_df = pd.DataFrame(rows)
    out_df.to_csv(RES_DIR / "covid_and_extra_models.csv", index=False)

    print("=== 1. PRE-COVID (Hedef 2018-2019, n=52) — 3 Ana Model + Naive ===")
    core = ["Naive_Persistence", "LinearRegression", "RandomForest", "XGBoost"]
    print(out_df[(out_df["period"] == "PreCOVID_2018_2019") & (out_df["model"].isin(core))].to_string(index=False))

    print("\n=== 2. COVID & SONRASI (Hedef 2020-2022, n=78) — 3 Ana Model + Naive ===")
    print(out_df[(out_df["period"] == "COVID_2020_2022") & (out_df["model"].isin(core))].to_string(index=False))

    print("\n=== 3. TUM MODELLER KARSILASTIRMASI (VZA'siz — Pre-COVID vs Tum Donem) ===")
    sub_all = out_df[(out_df["period"] == "All_2018_2022") & (out_df["feature_set"].isin(["VZA_yok", "Lag1_only"]))][["model", "mae", "rmse", "r2"]].rename(
        columns={"mae": "all_mae", "rmse": "all_rmse", "r2": "all_r2"}
    )
    sub_pre = out_df[(out_df["period"] == "PreCOVID_2018_2019") & (out_df["feature_set"].isin(["VZA_yok", "Lag1_only"]))][["model", "mae", "rmse", "r2"]].rename(
        columns={"mae": "pre_mae", "rmse": "pre_rmse", "r2": "pre_r2"}
    )
    merged = sub_pre.merge(sub_all, on="model").sort_values("all_rmse")
    print(merged.to_string(index=False))


if __name__ == "__main__":
    main()
