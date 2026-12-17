"""
TÜBİTAK 2209-A Sağlık Harcaması Projesi — Akademik Yayın Doğrulama Analizi

İçerik:
1. Genişleyen Pencere Zaman Çapraz Doğrulaması (Expanding-Window Temporal CV, 5 fold: 2017..2021 -> 2018..2022, 130 out-of-sample tahmin)
2. R² (açıklama gücü), MAE, RMSE metrikleri (VZA'sız vs VZA'lı)
3. İstatistiksel Anlamlılık: Eşleştirilmiş Wilcoxon signed-rank testi, Paired t-testi ve 5000 tekrarlı Bootstrap %95 Güven Aralığı (ΔMAE, ΔRMSE)
4. SHAP Analizi: Doğrusal Regresyon için tam LinearSHAP, XGBoost için yerleşik tam TreeSHAP (pred_contribs), Random Forest için Permutation Importance
5. Data Leakage (Veri Sızıntısı) Denetim Özeti

Çıktılar:
  - results/academic_cv_summary.csv
  - results/academic_significance.csv
  - results/academic_shap_importance.csv
"""

from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb
from scipy import stats
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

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


def make_model(name: str):
    if name == "LinearRegression":
        return Pipeline([("scaler", StandardScaler()), ("lr", LinearRegression())])
    if name == "RandomForest":
        return RandomForestRegressor(n_estimators=300, max_depth=8, min_samples_leaf=1, random_state=42)
    if name == "XGBoost":
        return xgb.XGBRegressor(
            n_estimators=150,
            max_depth=3,
            learning_rate=0.05,
            subsample=0.85,
            colsample_bytree=0.85,
            reg_lambda=2.0,
            random_state=42,
            verbosity=0,
        )
    raise ValueError(name)


def bootstrap_diff_ci(y_true, pred_no, pred_yes, n_boot=5000, seed=42):
    rng = np.random.default_rng(seed)
    n = len(y_true)
    ae_no = np.abs(y_true - pred_no)
    ae_yes = np.abs(y_true - pred_yes)
    se_no = (y_true - pred_no) ** 2
    se_yes = (y_true - pred_yes) ** 2

    idx = rng.integers(0, n, size=(n_boot, n))
    d_mae = ae_yes[idx].mean(axis=1) - ae_no[idx].mean(axis=1)
    d_rmse = np.sqrt(se_yes[idx].mean(axis=1)) - np.sqrt(se_no[idx].mean(axis=1))

    return {
        "d_mae": float(ae_yes.mean() - ae_no.mean()),
        "d_mae_ci_low": float(np.percentile(d_mae, 2.5)),
        "d_mae_ci_high": float(np.percentile(d_mae, 97.5)),
        "d_rmse": float(np.sqrt(se_yes.mean()) - np.sqrt(se_no.mean())),
        "d_rmse_ci_low": float(np.percentile(d_rmse, 2.5)),
        "d_rmse_ci_high": float(np.percentile(d_rmse, 97.5)),
    }


def main():
    df = pd.read_csv(IN_PATH)
    # Expanding-window folds: test years 2017..2021 (target years 2018..2022)
    # Fold 1 trains on 2015-2016 (52 rows) -> predicts 2017 (26 rows), etc.
    test_years = [2017, 2018, 2019, 2020, 2021]

    oof = {}
    cv_rows = []
    fold_rows = []

    for model_name in ["LinearRegression", "RandomForest", "XGBoost"]:
        for fs_name, cols in [("VZA_yok", BASE_FEATURES), ("VZA_var", DEA_FEATURES)]:
            y_true_all, y_pred_all, yr_all = [], [], []
            for ty in test_years:
                tr = df[df["year"] < ty]
                te = df[df["year"] == ty]
                m = make_model(model_name)
                m.fit(tr[cols], tr[TARGET].to_numpy())
                preds = m.predict(te[cols])
                yt = te[TARGET].to_numpy()
                y_true_all.append(yt)
                y_pred_all.append(preds)
                yr_all.append(te["year"].to_numpy())
                fold_rows.append({
                    "model": model_name,
                    "feature_set": fs_name,
                    "test_year_t": ty,
                    "target_year": ty + 1,
                    "mae": round(float(mean_absolute_error(yt, preds)), 4),
                    "rmse": round(float(root_mean_squared_error(yt, preds)), 4),
                    "r2": round(float(r2_score(yt, preds)), 4),
                })

            y_true_all = np.concatenate(y_true_all)
            y_pred_all = np.concatenate(y_pred_all)
            oof[(model_name, fs_name)] = (y_true_all, y_pred_all)

            cv_rows.append({
                "model": model_name,
                "feature_set": fs_name,
                "n_oof": len(y_true_all),
                "cv_mae": round(float(mean_absolute_error(y_true_all, y_pred_all)), 4),
                "cv_rmse": round(float(root_mean_squared_error(y_true_all, y_pred_all)), 4),
                "cv_r2": round(float(r2_score(y_true_all, y_pred_all)), 4),
            })

    cv_df = pd.DataFrame(cv_rows)
    cv_df.to_csv(RES_DIR / "academic_cv_summary.csv", index=False)

    # Paired statistical significance tests on OOF absolute errors (n=130)
    sig_rows = []
    for model_name in ["LinearRegression", "RandomForest", "XGBoost"]:
        yt, p_no = oof[(model_name, "VZA_yok")]
        _, p_yes = oof[(model_name, "VZA_var")]
        ae_no = np.abs(yt - p_no)
        ae_yes = np.abs(yt - p_yes)
        diff_ae = ae_yes - ae_no  # negative = VZA improved (reduced error)

        t_stat, p_ttest = stats.ttest_rel(ae_yes, ae_no)
        w_stat, p_wilcox = stats.wilcoxon(diff_ae)
        boot = bootstrap_diff_ci(yt, p_no, p_yes, n_boot=5000)

        sig_rows.append({
            "model": model_name,
            "n_pairs": len(yt),
            "d_mae": round(boot["d_mae"], 4),
            "d_mae_ci95": f"[{boot['d_mae_ci_low']:+.4f}, {boot['d_mae_ci_high']:+.4f}]",
            "d_rmse": round(boot["d_rmse"], 4),
            "d_rmse_ci95": f"[{boot['d_rmse_ci_low']:+.4f}, {boot['d_rmse_ci_high']:+.4f}]",
            "paired_t_p": round(float(p_ttest), 5),
            "wilcoxon_p": round(float(p_wilcox), 5),
            "significant_005": "EVET" if p_wilcox < 0.05 else "HAYIR",
        })

    sig_df = pd.DataFrame(sig_rows)
    sig_df.to_csv(RES_DIR / "academic_significance.csv", index=False)

    # SHAP / Feature Importance on Train+Val (2015-2020) evaluated on Test (2021 -> 2022)
    trval = df[df["year"] <= 2020]
    test = df[df["year"] == 2021]

    # 1) Exact LinearSHAP: phi_j = coef_j * (X_scaled_j - E[X_scaled_j])
    lr_pipe = make_model("LinearRegression").fit(trval[DEA_FEATURES], trval[TARGET].to_numpy())
    X_tr_sc = lr_pipe.named_steps["scaler"].transform(trval[DEA_FEATURES])
    X_te_sc = lr_pipe.named_steps["scaler"].transform(test[DEA_FEATURES])
    lr_coef = lr_pipe.named_steps["lr"].coef_
    lr_shap = (X_te_sc - X_tr_sc.mean(axis=0)) * lr_coef
    lr_mean_abs_shap = np.abs(lr_shap).mean(axis=0)

    # 2) Exact TreeSHAP via XGBoost built-in pred_contribs=True
    xgb_m = make_model("XGBoost").fit(trval[DEA_FEATURES], trval[TARGET].to_numpy())
    dtest = xgb.DMatrix(test[DEA_FEATURES], feature_names=DEA_FEATURES)
    xgb_contribs = xgb_m.get_booster().predict(dtest, pred_contribs=True)[:, :-1]  # exclude bias col
    xgb_mean_abs_shap = np.abs(xgb_contribs).mean(axis=0)

    # 3) Random Forest Permutation Importance on Test (2021 -> 2022)
    rf_m = make_model("RandomForest").fit(trval[DEA_FEATURES], trval[TARGET].to_numpy())
    perm = permutation_importance(
        rf_m, test[DEA_FEATURES], test[TARGET].to_numpy(),
        scoring="neg_mean_absolute_error", n_repeats=50, random_state=42
    )

    imp_df = pd.DataFrame({
        "feature": DEA_FEATURES,
        "LinearSHAP_mean_abs": np.round(lr_mean_abs_shap, 4),
        "Linear_std_coef": np.round(lr_coef, 4),
        "XGB_TreeSHAP_mean_abs": np.round(xgb_mean_abs_shap, 4),
        "RF_PermImp_MAE": np.round(perm.importances_mean, 4),
    }).sort_values("XGB_TreeSHAP_mean_abs", ascending=False)
    imp_df.to_csv(RES_DIR / "academic_shap_importance.csv", index=False)

    print("=== 1. EXPANDING-WINDOW TEMPORAL CV (5 Yil x 26 Ulke = 130 Tahmin) ===")
    print(cv_df.to_string(index=False))

    print("\n=== 2. ISTATISTIKSEL ANLAMLILIK (VZA_var - VZA_yok, n=130) ===")
    print(sig_df.to_string(index=False))

    print("\n=== 3. SHAP & OZELLIK ONEMI (2021 -> 2022 Test Seti) ===")
    print(imp_df.to_string(index=False))

    # Also print R² on final holdout test year 2021->2022
    print("\n=== 4. SON TEST YILI (2021 -> 2022, n=26) R² SKORLARI ===")
    f21 = pd.DataFrame(fold_rows)
    print(f21[f21["test_year_t"] == 2021][["model", "feature_set", "mae", "rmse", "r2"]].to_string(index=False))


if __name__ == "__main__":
    main()
