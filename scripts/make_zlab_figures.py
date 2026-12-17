"""
ZLab Figure & Table Guide uyumlu yayın kalitesinde grafik üretici.

Kurallar:
- Font: Arial / Helvetica (sans-serif), birincil metin ve eksenler saf siyah (#000000)
- Format: Vektör PDF + 300 DPI PNG (bbox_inches="tight", sıfır gereksiz beyaz boşluk)
- Palet: #483e8c (mor), #1b76d2 (mavi), #dc8969 (terakota)
- Keskin dikdörtgen çubuklar, hafif kesikli ızgara, yuvarlak temiz eksen işaretleri
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "processed" / "panel_with_dea.csv"
RES_DIR = ROOT / "results"
FIG_DIR = ROOT / "paper" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

PURPLE = "#483e8c"
BLUE = "#1b76d2"
TERRACOTTA = "#dc8969"
BLACK = "#000000"
GRAY_GRID = "#cccccc"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "text.color": BLACK,
    "axes.labelcolor": BLACK,
    "axes.edgecolor": BLACK,
    "xtick.color": BLACK,
    "ytick.color": BLACK,
    "axes.linewidth": 0.9,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def save_fig(fig, stem: str):
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.05)
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def make_fig1_dea_ranking():
    df = pd.read_csv(DATA_PATH)
    summary = (
        df.groupby("country")["dea_bcc_input_score"]
        .mean()
        .sort_values(ascending=True)
    )
    countries = summary.index.tolist()
    vals = summary.values
    colors = [TERRACOTTA if c == "Türkiye" else BLUE for c in countries]

    fig, ax = plt.subplots(figsize=(8.2, 6.2))
    ax.barh(countries, vals, color=colors, edgecolor=BLACK, linewidth=0.5, height=0.72)
    ax.axvline(1.0, color=BLACK, linestyle="--", linewidth=0.9)
    ax.set_xlim(0.0, 1.08)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel("Ortalama Girdi Yönelimli BCC VZA Verimlilik Skoru (2015-2021)")
    ax.grid(axis="x", linestyle="--", color=GRAY_GRID, alpha=0.7)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for i, (c, v) in enumerate(zip(countries, vals)):
        ax.text(v + 0.012, i, f"{v:.2f}", va="center", ha="left", fontsize=9, color=BLACK)

    save_fig(fig, "fig1_dea_ranking")


def make_fig2_model_and_covid():
    df = pd.read_csv(RES_DIR / "covid_and_extra_models.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.4))

    # Panel A: All-period Expanding-Window CV RMSE (VZA_yok vs VZA_var for core + extra)
    order = ["ExtraTrees", "RandomForest", "SVR_RBF", "XGBoost", "Ridge", "LinearRegression"]
    labels = ["ExtraTrees", "Random\nForest", "SVR\n(RBF)", "XGBoost", "Ridge", "Doğrusal\nRegresyon"]
    sub_all = df[df["period"] == "All_2018_2022"]
    naive_rmse = sub_all[sub_all["model"] == "Naive_Persistence"]["rmse"].iloc[0]

    no_vza = [sub_all[(sub_all["model"] == m) & (sub_all["feature_set"] == "VZA_yok")]["rmse"].iloc[0] for m in order]
    w_vza = [sub_all[(sub_all["model"] == m) & (sub_all["feature_set"] == "VZA_var")]["rmse"].iloc[0] for m in order]

    x = np.arange(len(order))
    w = 0.36
    ax1.bar(x - w / 2, no_vza, width=w, color=BLUE, edgecolor=BLACK, linewidth=0.5, label="VZA yok")
    ax1.bar(x + w / 2, w_vza, width=w, color=PURPLE, edgecolor=BLACK, linewidth=0.5, label="VZA var")
    ax1.axhline(naive_rmse, color=TERRACOTTA, linestyle="--", linewidth=1.2, label=f"Naive ({naive_rmse:.2f})")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=9.5)
    ax1.set_ylim(0.0, 1.4)
    ax1.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4])
    ax1.set_ylabel("CV RMSE (% GSYİH puanı)")
    ax1.set_title("(a) Tüm Dönem (2018-2022, n = 130)")
    ax1.grid(axis="y", linestyle="--", color=GRAY_GRID, alpha=0.7)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper left")

    # Panel B: Pre-COVID vs COVID+Post RMSE (VZA_yok)
    p_models = ["ExtraTrees", "SVR_RBF", "RandomForest", "XGBoost", "LinearRegression"]
    p_labels = ["ExtraTrees", "SVR\n(RBF)", "Random\nForest", "XGBoost", "Doğrusal\nRegresyon"]
    pre_vals = [df[(df["period"] == "PreCOVID_2018_2019") & (df["model"] == m) & (df["feature_set"] == "VZA_yok")]["rmse"].iloc[0] for m in p_models]
    cov_vals = [df[(df["period"] == "COVID_2020_2022") & (df["model"] == m) & (df["feature_set"] == "VZA_yok")]["rmse"].iloc[0] for m in p_models]

    x2 = np.arange(len(p_models))
    ax2.bar(x2 - w / 2, pre_vals, width=w, color=BLUE, edgecolor=BLACK, linewidth=0.5, label="COVID öncesi (2018-2019)")
    ax2.bar(x2 + w / 2, cov_vals, width=w, color=TERRACOTTA, edgecolor=BLACK, linewidth=0.5, label="COVID dönemi (2020-2022)")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(p_labels, fontsize=9.5)
    ax2.set_ylim(0.0, 1.4)
    ax2.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4])
    ax2.set_ylabel("CV RMSE (% GSYİH puanı)")
    ax2.set_title("(b) Pandemi Şoku Etkisi (VZA yok)")
    ax2.grid(axis="y", linestyle="--", color=GRAY_GRID, alpha=0.7)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper left")

    fig.tight_layout(w_pad=2.2)
    save_fig(fig, "fig2_model_comparison")


def make_fig3_shap_comparison():
    df = pd.read_csv(RES_DIR / "academic_shap_importance.csv")
    label_map = {
        "dea_bcc_input_score": "VZA verimlilik skoru",
        "obesity_pct": "Obezite oranı (%)",
        "pop_65_plus_pct": "65+ yaş nüfus (%)",
        "life_expectancy_years": "Yaşam beklentisi (yıl)",
        "gdp_per_capita_ppp": "Kişi başı GSYİH (PPP)",
        "physicians_per_1000": "Doktor (/1000 kişi)",
        "hospital_beds_per_1000": "Hastane yatağı (/1000)",
    }
    df["label"] = df["feature"].map(label_map)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.2))

    # Left: LinearSHAP
    d1 = df.sort_values("LinearSHAP_mean_abs", ascending=True)
    c1 = [TERRACOTTA if f == "dea_bcc_input_score" else PURPLE for f in d1["feature"]]
    ax1.barh(d1["label"], d1["LinearSHAP_mean_abs"], color=c1, edgecolor=BLACK, linewidth=0.5, height=0.65)
    ax1.set_xlim(0.0, 0.85)
    ax1.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8])
    ax1.set_xlabel("Ortalama |SHAP| (% GSYİH puanı)")
    ax1.set_title("(a) Doğrusal Regresyon (LinearSHAP)")
    ax1.grid(axis="x", linestyle="--", color=GRAY_GRID, alpha=0.7)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for i, v in enumerate(d1["LinearSHAP_mean_abs"]):
        ax1.text(v + 0.015, i, f"{v:.2f}", va="center", fontsize=9.5, color=BLACK)

    # Right: XGBoost TreeSHAP
    d2 = df.sort_values("XGB_TreeSHAP_mean_abs", ascending=True)
    c2 = [TERRACOTTA if f == "dea_bcc_input_score" else BLUE for f in d2["feature"]]
    ax2.barh(d2["label"], d2["XGB_TreeSHAP_mean_abs"], color=c2, edgecolor=BLACK, linewidth=0.5, height=0.65)
    ax2.set_xlim(0.0, 0.70)
    ax2.set_xticks([0.0, 0.2, 0.4, 0.6])
    ax2.set_xlabel("Ortalama |SHAP| (% GSYİH puanı)")
    ax2.set_title("(b) XGBoost (TreeSHAP)")
    ax2.grid(axis="x", linestyle="--", color=GRAY_GRID, alpha=0.7)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for i, v in enumerate(d2["XGB_TreeSHAP_mean_abs"]):
        ax2.text(v + 0.012, i, f"{v:.2f}", va="center", fontsize=9.5, color=BLACK)

    fig.tight_layout(w_pad=2.4)
    save_fig(fig, "fig3_shap_comparison")


def make_fig4_predictions_2022():
    df = pd.read_csv(RES_DIR / "test_predictions_2022.csv")
    y_true = df["health_exp_next_year_pct_gdp"]
    y_rf = df["Yapisal_RandomForest_VZA_var"]
    y_lr = df["Yapisal_LinearRegression_VZA_var"]

    fig, ax = plt.subplots(figsize=(7.6, 5.0))
    ax.plot([3, 13], [3, 13], color=BLACK, linestyle="--", linewidth=0.9, label="Mükemmel tahmin (y = x)")
    ax.scatter(y_true, y_rf, color=BLUE, edgecolor=BLACK, linewidth=0.5, s=55, label="Random Forest + VZA (R² = 0.84)", zorder=3)
    ax.scatter(y_true, y_lr, color=PURPLE, marker="^", edgecolor=BLACK, linewidth=0.5, s=50, alpha=0.85, label="Doğrusal Regresyon + VZA (R² = 0.74)", zorder=3)

    # Annotate concrete failure cases (ZLab S.10)
    for iso, offset in [("TUR", (0.35, -0.55)), ("NOR", (0.35, 0.45)), ("DEU", (-1.55, -0.55)), ("LUX", (0.35, -0.55))]:
        r = df[df["iso3"] == iso].iloc[0]
        xt = r["health_exp_next_year_pct_gdp"]
        yp = r["Yapisal_RandomForest_VZA_var"]
        ax.annotate(
            r["country"],
            xy=(xt, yp),
            xytext=(xt + offset[0], yp + offset[1]),
            fontsize=9.5,
            color=TERRACOTTA if iso in ("TUR", "NOR") else BLACK,
            arrowprops=dict(arrowstyle="->", color=BLACK, lw=0.7),
        )

    ax.set_xlim(3, 13)
    ax.set_ylim(3, 13)
    ax.set_xticks([4, 6, 8, 10, 12])
    ax.set_yticks([4, 6, 8, 10, 12])
    ax.set_xlabel("Gerçekleşen 2022 Sağlık Harcaması (% GSYİH)")
    ax.set_ylabel("Tahmin Edilen 2022 Sağlık Harcaması (% GSYİH)")
    ax.grid(True, linestyle="--", color=GRAY_GRID, alpha=0.7)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, loc="upper left")

    save_fig(fig, "fig4_predictions_2022")


if __name__ == "__main__":
    make_fig1_dea_ranking()
    make_fig2_model_and_covid()
    make_fig3_shap_comparison()
    make_fig4_predictions_2022()
    print("Generated 4 ZLab-compliant PDF + PNG figures in", FIG_DIR)
