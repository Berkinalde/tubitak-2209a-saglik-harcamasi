"""
TÜBİTAK 2209-A Sağlık Harcaması Projesi — 2. Aşama: Ortak Veri Tablosu Oluşturma

Çıktı: data/processed/panel_euro_oecd.csv
Kapsam: 26 Avrupa OECD ülkesi (Birleşik Krallık yatak ve 65+ yaş eksiği nedeniyle hariç)
Yıllar: t = 2015..2021 (hedef değişken: t+1 = 2016..2022 sağlık harcaması, % GSYİH)
Toplam satır: 26 ülke x 7 yıl = 182 tam gözlem (0 eksik, 0 interpolasyon)
"""

import csv
import re
import statistics
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)

EURO_OECD_26 = [
    ("AUT", "Austria"),
    ("BEL", "Belgium"),
    ("CZE", "Czechia"),
    ("DNK", "Denmark"),
    ("EST", "Estonia"),
    ("FIN", "Finland"),
    ("FRA", "France"),
    ("DEU", "Germany"),
    ("GRC", "Greece"),
    ("HUN", "Hungary"),
    ("ISL", "Iceland"),
    ("IRL", "Ireland"),
    ("ITA", "Italy"),
    ("LVA", "Latvia"),
    ("LTU", "Lithuania"),
    ("LUX", "Luxembourg"),
    ("NLD", "Netherlands"),
    ("NOR", "Norway"),
    ("POL", "Poland"),
    ("PRT", "Portugal"),
    ("SVK", "Slovak Republic"),
    ("SVN", "Slovenia"),
    ("ESP", "Spain"),
    ("SWE", "Sweden"),
    ("CHE", "Switzerland"),
    ("TUR", "Türkiye"),
]

YEARS_T = list(range(2015, 2022))  # 2015..2021 (t+1 covers 2016..2022)

NAME_ALIASES = {
    "Slovakia": "Slovak Republic",
    "Turkiye": "Türkiye",
    "Turkey": "Türkiye",
}


def norm_country(name):
    if not name:
        return None
    s = str(name).strip().lstrip("·").strip()
    return NAME_ALIASES.get(s, s)


def parse_num(val):
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if not s or s in (":", ".."):
        return None
    s = re.sub(r"^[A-Za-z,]+\s+", "", s).replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def col_to_idx(col_letters: str) -> int:
    idx = 0
    for ch in col_letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx


def read_xlsx_sheet1(path: Path) -> dict:
    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as zf:
        shared = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root.findall("a:si", ns):
                shared.append("".join(t.text or "" for t in si.findall(".//a:t", ns)))
        root = ET.fromstring(zf.read("xl/worksheets/sheet1.xml"))
        grid = {}
        for c in root.findall(".//a:c", ns):
            m = re.match(r"([A-Z]+)(\d+)", c.attrib["r"])
            col = col_to_idx(m.group(1))
            row = int(m.group(2))
            t = c.attrib.get("t")
            v_el = c.find("a:v", ns)
            if v_el is None:
                is_el = c.find("a:is", ns)
                if is_el is None:
                    continue
                val = "".join(x.text or "" for x in is_el.findall(".//a:t", ns))
            else:
                val = shared[int(v_el.text)] if t == "s" else v_el.text
            grid[(row, col)] = val
    return grid


def load_csv_var(filename: str) -> dict:
    res = {}
    with (RAW_DIR / filename).open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = norm_country(r["country"])
            y = int(r["year"])
            v = parse_num(r["value"])
            if v is not None:
                res[(c, y)] = v
    return res


def load_oecd(filename: str, header_row: int, start_row: int, stop_at: str, unit_col=None, unit_match=None) -> dict:
    grid = read_xlsx_sheet1(RAW_DIR / filename)
    max_row = max(r for r, _ in grid)
    max_col = max(c for _, c in grid)
    year_cols = {
        int(str(grid[(header_row, col)]).strip()): col
        for col in range(1, max_col + 1)
        if (header_row, col) in grid and str(grid[(header_row, col)]).strip().isdigit()
    }
    res = {}
    for row in range(start_row, max_row + 1):
        c_raw = grid.get((row, 2))
        if c_raw and stop_at in str(c_raw):
            break
        if unit_col and unit_match:
            u = grid.get((row, unit_col))
            if not u or unit_match not in str(u):
                continue
        c = norm_country(c_raw)
        if not c:
            continue
        for y, col in year_cols.items():
            v = parse_num(grid.get((row, col)))
            if v is not None:
                res[(c, y)] = v
    return res


def load_eurostat_65() -> dict:
    grid = read_xlsx_sheet1(RAW_DIR / "eurostat_pop_65_plus.xlsx")
    max_col = max(c for _, c in grid)
    year_cols = {
        int(str(grid[(8, col)]).strip()): col
        for col in range(1, max_col + 1)
        if (8, col) in grid and str(grid[(8, col)]).strip().isdigit()
    }
    res = {}
    for row in range(10, 62):
        c = norm_country(grid.get((row, 1)))
        if not c:
            continue
        for y, col in year_cols.items():
            v = parse_num(grid.get((row, col)))
            if v is not None:
                res[(c, y)] = v
    return res


def main():
    health_exp = load_oecd("oecd_health_expenditure_pct_gdp.xlsx", header_row=6, start_row=8, stop_at="Non-OECD")
    beds_total = load_oecd("oecd_hospital_beds_total.xlsx", header_row=5, start_row=7, stop_at="Non-OECD")
    life_exp = load_oecd("oecd_life_expectancy.xlsx", header_row=7, start_row=10, stop_at="Sex: Female")
    phys_oecd = load_oecd(
        "oecd_physicians.xlsx", header_row=6, start_row=8, stop_at="Non-OECD",
        unit_col=3, unit_match="Per 1 000"
    )
    phys_wb = load_csv_var("wb_physicians_per_1000.csv")
    pop65 = load_eurostat_65()
    pop_total = load_csv_var("wb_population_total.csv")
    gdp_ppp = load_csv_var("wb_gdp_per_capita_ppp_const.csv")
    obesity = load_csv_var("who_obesity_adult_pct.csv")

    rows = []
    missing_cells = []

    for iso3, country in EURO_OECD_26:
        for year in YEARS_T:
            key = (country, year)
            next_key = (country, year + 1)

            if key in phys_oecd:
                phys_val = phys_oecd[key]
                phys_src = "OECD"
            elif key in phys_wb:
                phys_val = phys_wb[key]
                phys_src = "WorldBank"
            else:
                phys_val = None
                phys_src = "MISSING"

            b_tot = beds_total.get(key)
            pop = pop_total.get(key)
            beds_per_1000 = round((b_tot / pop) * 1000.0, 4) if (b_tot is not None and pop) else None

            record = {
                "iso3": iso3,
                "country": country,
                "year": year,
                "target_year": year + 1,
                "health_exp_pct_gdp": health_exp.get(key),
                "health_exp_next_year_pct_gdp": health_exp.get(next_key),
                "pop_65_plus_pct": pop65.get(key),
                "gdp_per_capita_ppp": round(gdp_ppp[key], 2) if key in gdp_ppp else None,
                "obesity_pct": round(obesity[key], 2) if key in obesity else None,
                "physicians_per_1000": round(phys_val, 4) if phys_val is not None else None,
                "physicians_source": phys_src,
                "hospital_beds_total": round(b_tot, 2) if b_tot is not None else None,
                "population_total": int(round(pop)) if pop is not None else None,
                "hospital_beds_per_1000": beds_per_1000,
                "life_expectancy_years": life_exp.get(key),
            }

            for col, val in record.items():
                if val is None:
                    missing_cells.append((country, year, col))
            rows.append(record)

    out_path = OUT_DIR / "panel_euro_oecd.csv"
    fieldnames = list(rows[0].keys())
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"Saved: {out_path}")
    print(f"Rows: {len(rows)} ({len(EURO_OECD_26)} countries x {len(YEARS_T)} years)")
    print(f"Missing cells: {len(missing_cells)}")
    if missing_cells:
        print("MISSING:", missing_cells[:10])

    # Summary stats for key numeric variables
    num_cols = [
        "health_exp_pct_gdp",
        "health_exp_next_year_pct_gdp",
        "pop_65_plus_pct",
        "gdp_per_capita_ppp",
        "obesity_pct",
        "physicians_per_1000",
        "hospital_beds_per_1000",
        "life_expectancy_years",
    ]
    print(f"\n{'Variable':<30} | {'Min':>10} | {'Median':>10} | {'Mean':>10} | {'Max':>10}")
    print("-" * 82)
    for col in num_cols:
        vals = [r[col] for r in rows if r[col] is not None]
        print(
            f"{col:<30} | {min(vals):>10.2f} | {statistics.median(vals):>10.2f} | "
            f"{statistics.mean(vals):>10.2f} | {max(vals):>10.2f}"
        )

    # Show Türkiye sample rows
    print("\n--- Türkiye Örnek Satırlar ---")
    for r in rows:
        if r["iso3"] == "TUR":
            print(
                f"{r['year']}->{r['target_year']} | Exp:{r['health_exp_pct_gdp']}->{r['health_exp_next_year_pct_gdp']} | "
                f"65+:{r['pop_65_plus_pct']} | GDP:{r['gdp_per_capita_ppp']} | Obs:{r['obesity_pct']} | "
                f"Phys:{r['physicians_per_1000']}({r['physicians_source']}) | Beds/1k:{r['hospital_beds_per_1000']} | LE:{r['life_expectancy_years']}"
            )


if __name__ == "__main__":
    main()
