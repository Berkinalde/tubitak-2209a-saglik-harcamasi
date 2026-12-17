# TÜBİTAK 2209-A Sağlık Harcaması Projeksiyonu — Kısa Teknik Rapor

## 1. Proje Özeti ve Veri Kapsamı

- **Amaç:** `t` yılında bilinen demografik, ekonomik ve sağlık sistemi göstergeleriyle `t+1` yılı sağlık harcamasının GSYİH içindeki payını (`% GSYİH`) tahmin etmek ve **Veri Zarflama Analizi (VZA)** teknik verimlilik skorunun tahmin hatasını azaltıp azaltmadığını ölçmek.
- **Kapsam:** **26 Avrupa OECD ülkesi** (Türkiye dahil; Birleşik Krallık hastane yatağı ve 2020+ 65+ yaş verisi eksikliği nedeniyle kapsam dışı).
- **Zaman Penceresi:** Girdiler `t = 2015–2021`, hedef değişken `t+1 = 2016–2022` → **182 tam gözlem (0 eksik, 0 interpolasyon)**.
- **Veri Kaynakları & Birimler:**
  - Sağlık harcaması (`% GSYİH`, hedef): OECD SHA
  - 65+ yaş nüfus (`%`): Eurostat
  - Kişi başına GSYİH (sabit PPP \$): World Bank (`NY.GDP.PCAP.PP.KD`)
  - Yetişkin obezite oranı (`%`, yıllık): WHO GHO (`NCD_BMI_30A`)
  - Doktor sayısı (`/ 1.000 kişi`): OECD (öncelikli) + World Bank (`SH.MED.PHYS.ZS`, OECD'de olmayan 5 ülke için)
  - Hastane yatağı (`/ 1.000 kişi`): OECD toplam yatak / World Bank nüfus (`SP.POP.TOTL`) × 1.000
  - Doğuşta yaşam beklentisi (`yıl`): OECD (`Sex: Total`)

---

## 2. VZA Verimlilik Skoru (3. Aşama)

- **Model:** Girdi yönelimli **BCC (VRS — Değişken Ölçeğe Göre Getiri)**, yıllık referans sınırı (*year-by-year*).
- **Girdiler:** `physicians_per_1000`, `hospital_beds_per_1000` | **Çıktı:** `life_expectancy_years`.
- **Hedef sızıntısı önlemi:** Sağlık harcaması VZA'ya dahil edilmemiştir; her yıl yalnızca kendi 26 ülkesi içinde çözülmüştür.
- **Özet (182 gözlem):** Min `0.408` | Medyan `0.848` | Ortalama `0.782` | Max `1.000` | Sınırda etkin (`1.00`): `43/182 (%23.6)`.
- **Türkiye notu:** Türkiye en düşük hekim yoğunluğuyla (`1.76–2.12 / 1.000`) ~78 yıl yaşam beklentisine ulaştığı için girdi-yönelimli sınırda `1.00` skoru almıştır. Bu skor hizmet kalitesini değil, **girdi başına teknik verimliliği** ifade eder.

---

## 3. ML Deneyleri ve Akademik Doğrulama (5. ve 6. Aşama)

### A. Genişleyen Pencere Zaman Çapraz Doğrulaması (Expanding-Window CV, 5 Yıl × 26 Ülke = 130 Tahmin)

| Model | VZA Yok (MAE / RMSE / $R^2$) | VZA Var (MAE / RMSE / $R^2$) | ΔRMSE (%95 Bootstrap GA) | Wilcoxon $p$ (MAE) |
|---|---|---|---|---|
| **Doğrusal Regresyon** | `0.938` / `1.169` / `0.695` | **`0.901` / `1.124` / `0.718`** | **`-0.0449` `[-0.0879, -0.0019]`** | `0.359` |
| **Random Forest** | **`0.563` / `0.758` / `0.872`** | `0.567` / `0.762` / `0.870` | `+0.0044` `[-0.0067, +0.0150]` | `0.372` |
| **XGBoost** | `0.609` / `0.803` / `0.856` | **`0.600` / `0.796` / `0.858`** | `-0.0070` `[-0.0376, +0.0244]` | `0.537` |

### B. Son Test Yılı (`2021 → 2022`, $n = 26$)

| Model | VZA Yok (MAE / RMSE / $R^2$) | VZA Var (MAE / RMSE / $R^2$) |
|---|---|---|
| **Doğrusal Regresyon** | `0.923` / `1.188` / `0.680` | **`0.857` / `1.071` / `0.740`** |
| **Random Forest** | `0.654` / `0.842` / `0.839` | **`0.654` / `0.838` / `0.841`** |
| **XGBoost** | `0.716` / `0.910` / `0.812` | **`0.673` / `0.901` / `0.816`** |

*(Naive Persistence referansı `ŷ_2022 = y_2021`: MAE `0.598`, RMSE `0.733`.)*

### C. SHAP ve Özellik Önemi (`2021 → 2022`)

- **Doğrusal Regresyon (LinearSHAP):** `dea_bcc_input_score` **1. sırada** (`mean |SHAP| = 0.723`, standart katsayı `+0.884`).
- **XGBoost (TreeSHAP) & Random Forest (Permutation):** En belirleyici değişkenler `obesity_pct` (`0.569`), `pop_65_plus_pct` (`0.567`), `life_expectancy_years` (`0.518`) ve `gdp_per_capita_ppp` (`0.446`); `dea_bcc_input_score` ağaç modellerinde son sıradadır (`XGB SHAP = 0.045`, `RF PermImp = -0.003`).

---

## 4. Ana Sonuçlar ve Sınırlılıklar

1. **En başarılı model:** **Random Forest** (`CV R² = 0.872`, `Test 2022 R² = 0.841`, `MAE = 0.654`).
2. **VZA skorunun katkısı:** VZA skoru, doktor–yatak–yaşam beklentisi arasındaki doğrusal olmayan verimlilik ilişkisini tek değişkende özetlediği için **Doğrusal Regresyon'da #1 SHAP özelliğidir** ve CV RMSE'sini **istatistiksel olarak anlamlı** biçimde düşürür (`%95 GA: [-0.088, -0.002]`, test $R^2$ `+6.0` puan). Random Forest ve XGBoost bu etkileşimi ham girdilerden doğrudan öğrenebildiği için VZA'nın ek katkısı istatistiksel olarak anlamlı değildir.
3. **Sızıntı kontrolü:** VZA'da sağlık harcaması kullanılmamış, yıllık sınır ve zaman sıralı Expanding-Window CV uygulanmış, ölçekleme yalnızca eğitim verisinde yapılmıştır.
4. **Sınırlılıklar:**
   - **COVID-19 şoku:** `2020–2021` harcamaları pandemiyle yükselmiş, `2022`'de normalleşmiştir (ör. Türkiye `4.56% → 3.70%`).
   - **Yayımlanma gecikmesi:** Yıllık VZA sınırı, `t` yılında diğer 25 ülkenin aynı yıl verilerinin bilindiğini varsayar.
   - **Otokorelasyon:** Sağlık harcaması yüksek süreklilik gösterdiğinden yalnızca yapısal göstergelerle Naive Persistence (`MAE = 0.598`) eşiğini aşmak zordur.

---

## 5. Tekrarlanabilirlik (Çalıştırma Sırası)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/build_panel.py
python scripts/compute_dea.py
python scripts/run_ml_experiments.py
python scripts/academic_evaluation.py
```
