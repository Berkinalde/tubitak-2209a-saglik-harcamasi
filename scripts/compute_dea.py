"""
TÜBİTAK 2209-A Sağlık Harcaması Projesi — 3. Aşama (SAG-6): VZA Verimlilik Skoru

Model: Girdi Yönelimli BCC (VRS — Değişken Ölçeğe Göre Getiri)
Referans Sınırı: Yıllık (Year-by-Year; her t yılı yalnızca o yılın 26 ülkesi içinde çözülür)
Girdiler (Inputs): physicians_per_1000, hospital_beds_per_1000
Çıktı (Output): life_expectancy_years
Not: Sağlık harcaması VZA girdisi olarak kullanılmaz (veri sızıntısı önlenir).

Çıktı: data/processed/panel_with_dea.csv
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent.parent
IN_PATH = ROOT / "data" / "processed" / "panel_euro_oecd.csv"
OUT_PATH = ROOT / "data" / "processed" / "panel_with_dea.csv"


def solve_bcc_input_oriented(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """
    Solve input-oriented BCC (VRS) DEA for all DMUs in a single cross-section.
    Decision vector: z = [theta, lambda_1, ..., lambda_n]
    """
    n, m = X.shape
    scores = np.empty(n, dtype=float)

    c = np.zeros(n + 1, dtype=float)
    c[0] = 1.0  # minimize theta

    # Equality constraint: sum(lambda_j) = 1 (BCC / VRS convexity)
    A_eq = np.ones((1, n + 1), dtype=float)
    A_eq[0, 0] = 0.0
    b_eq = np.array([1.0], dtype=float)

    bounds = [(0.0, None)] * (n + 1)

    for o in range(n):
        # Inequality constraints (m inputs + 1 output):
        # 1) sum_j lambda_j * X[j, k] - theta * X[o, k] <= 0
        # 2) -sum_j lambda_j * y[j] <= -y[o]
        A_ub = np.zeros((m + 1, n + 1), dtype=float)
        b_ub = np.zeros(m + 1, dtype=float)

        for k in range(m):
            A_ub[k, 0] = -X[o, k]
            A_ub[k, 1:] = X[:, k]
            b_ub[k] = 0.0

        A_ub[m, 0] = 0.0
        A_ub[m, 1:] = -y
        b_ub[m] = -y[o]

        res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
        if not res.success:
            raise RuntimeError(f"DEA LP failed for DMU index {o}: {res.message}")

        theta = float(res.x[0])
        # Clamp tiny floating-point overshoot (e.g. 1.0000000000000002)
        if theta > 1.0 and theta < 1.0 + 1e-7:
            theta = 1.0
        if not (0.0 < theta <= 1.0):
            raise ValueError(f"Invalid DEA score {theta} for DMU index {o}")
        scores[o] = round(theta, 6)

    return scores


def main():
    df = pd.read_csv(IN_PATH)
    df["dea_bcc_input_score"] = np.nan

    for year, grp in df.groupby("year", sort=True):
        X = grp[["physicians_per_1000", "hospital_beds_per_1000"]].to_numpy(dtype=float)
        y = grp["life_expectancy_years"].to_numpy(dtype=float)
        scores = solve_bcc_input_oriented(X, y)
        df.loc[grp.index, "dea_bcc_input_score"] = scores

    assert df["dea_bcc_input_score"].isna().sum() == 0, "NaN DEA scores found!"
    df.to_csv(OUT_PATH, index=False)

    print(f"Saved: {OUT_PATH} ({len(df)} rows, 0 missing)")
    s = df["dea_bcc_input_score"]
    n_eff = int((s >= 0.999999).sum())
    print(
        f"DEA BCC Input Score -> Min: {s.min():.4f} | Median: {s.median():.4f} | "
        f"Mean: {s.mean():.4f} | Max: {s.max():.4f} | Frontier (1.00): {n_eff}/{len(df)} ({100*n_eff/len(df):.1f}%)"
    )

    print("\n--- Ülke Bazında Ortalama VZA Skoru (2015-2021) ---")
    summary = (
        df.groupby("country")["dea_bcc_input_score"]
        .agg(["mean", "min", "max", lambda x: int((x >= 0.999999).sum())])
        .rename(columns={"<lambda_0>": "eff_years"})
        .sort_values("mean", ascending=False)
    )
    for country, row in summary.iterrows():
        print(f"{country:<18} | Mean: {row['mean']:.4f} | Min: {row['min']:.4f} | Max: {row['max']:.4f} | Etkin Yıl: {int(row['eff_years'])}/7")

    print("\n--- Türkiye Yıllık VZA Skoru (2015-2021) ---")
    tr = df[df["iso3"] == "TUR"][["year", "physicians_per_1000", "hospital_beds_per_1000", "life_expectancy_years", "dea_bcc_input_score"]]
    for _, r in tr.iterrows():
        print(
            f"{int(r['year'])} | Doktor: {r['physicians_per_1000']:.3f} | Yatak: {r['hospital_beds_per_1000']:.3f} | "
            f"Yaşam Bekl.: {r['life_expectancy_years']:.1f} | VZA: {r['dea_bcc_input_score']:.4f}"
        )


if __name__ == "__main__":
    main()
