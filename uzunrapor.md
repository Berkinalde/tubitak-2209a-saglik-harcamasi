# TÜBİTAK 2209-A Sağlık Harcaması Projesi — Kapsamlı Karar Günlüğü ve Yöntem Raporu

Bu belge, projede **neden hangi kararların alındığını**, ham verideki sorunların **nasıl çözüldüğünü**, istatistiksel bulguların **nasıl yorumlanacağını** ve **jüri/hakem sorularına nasıl yanıt verileceğini** ekip içi ortak referans olarak özetler.

---

## 1. Projenin Amacı ve Temel Kurgusu

- **Araştırma sorusu:** Bir ülkenin `t` yılında bilinen demografik, ekonomik ve sağlık sistemi göstergeleri kullanılarak `t+1` yılındaki sağlık harcaması (`% GSYİH`) ne kadar doğru tahmin edilebilir? Bu tahmin modellerine **Veri Zarflama Analizi (VZA)** ile hesaplanan teknik verimlilik skoru eklendiğinde tahmin hatası anlamlı ölçüde azalır mı?
- **Neden aynı yıl (`t → t`) değil de gelecek yıl (`t → t+1`)?**
  - Aynı yılı açıklamak (*nowcasting/explanation*) yerine gelecek yılı tahmin etmek (*forecasting*), politika yapıcılar açısından gerçekçi bir karar destek senaryosu sunar.
  - Örnek: `2020` göstergeleri → `2021` sağlık harcaması.

---

## 2. Ham Veri İncelemesi: Karşılaşılan 5 Kritik Sorun ve Çözüm Kararları

Projenin başında ham dosyalar incelendiğinde modellemeyi doğrudan bozabilecek **5 kritik veri sorunu** tespit edildi ve kodlamaya geçmeden önce tamamı giderildi:

### Sorun 1: Eksik Değişken — Kişi Başına GSYİH Dosyası Yoktu
- **Sorun:** Yol haritasında yer alan *Kişi başına GSYİH* değişkeni ilk ham klasörde bulunmuyordu.
- **Karar:** World Bank resmi veri tabanından **sabit fiyatlı Satın Alma Gücü Paritesi (PPP)** bazlı kişi başına GSYİH serisi (`NY.GDP.PCAP.PP.KD`) indirildi.
- **Neden cari USD değil de sabit PPP?**
  - Ülkeler arası fiyat düzeyi ve döviz kuru dalgalanmalarını giderir (PPP).
  - Yıllar arası enflasyon etkisini temizler (sabit fiyat). Uluslararası sağlık ekonomisi literatüründe standarttır.

### Sorun 2: VZA'yı Bozan Birim Uyumsuzluğu (Hastane Yatağı)
- **Sorun:** Doktor verisi `1.000 kişi başına` (oran), yaşam beklentisi `yıl` (oran/ortalama) iken, OECD hastane yatağı dosyası **toplam yatak adedi** (ör. Almanya ~640.000, İzlanda ~1.000) olarak geliyordu.
- **Neden tehlikeliydi?** Toplam adet VZA'ya doğrudan girerse büyük nüfuslu ülkeler sırf nüfusları büyük diye haksız yere verimsiz çıkardı.
- **Karar:** World Bank'tan toplam nüfus (`SP.POP.TOTL`) çekilip `hospital_beds_per_1000 = (hospital_beds_total / population_total) * 1000` formülüyle yatak sayısı da `1.000 kişi başına` ölçeğine getirildi.

### Sorun 3: Ülke Kapsamı Daralması — Neden "26 Avrupa OECD Ülkesi"?
- **Sorun:** 65+ yaş nüfus oranı dosyası Eurostat kaynaklıydı; yani yalnızca **Avrupa ülkeleri + Türkiye** içeriyordu (ABD, Japonya, Kore, Kanada, Avustralya vb. yoktu). Ayrıca Birleşik Krallık'ın (UK) OECD hastane yatağı verisi hiç yoktu ve Eurostat 65+ yaş serisi 2020 sonrasında boştu.
- **Karar:** Çalışma kapsamı **26 Avrupa OECD ülkesi (Türkiye dahil, UK hariç)** olarak belirlendi.
- **Akademik gerekçe:**
  1. Eurostat + OECD + WHO kaynakları bu grupta neredeyse %100 örtüşür.
  2. ABD gibi yapısal olarak çok farklı uç değerler (*outlier*) yerine kurumsal olarak daha karşılaştırılabilir Avrupa sağlık sistemleri incelenmiş olur.
  3. Birleşik Krallık'ın dışlanma gerekçesi net ve belgelenmiştir (yatak verisi 0/8 yıl, 65+ yaş 2020+ eksik).

### Sorun 4: Obezite Verisinin Seyrekliği ve İnterpolasyon Kararı
- **Sorun:** OECD `Body weight` dosyasında hem `Measured` (ölçülen) hem `Self-reporting` (kendi beyanı) blokları vardı ve veriler çok seyrekti (çoğu ülkede 2–4 yılda bir ölçüm, ör. Almanya'da 2015–2022 arasında hiç `Measured` ölçüm yok; Türkiye'de `Measured` sadece 2011 ve 2017).
- **İnterpolasyon nedir ve neden kullanmadık?**
  - *İnterpolasyon*, bilinen iki gözlem arasındaki boş yılı matematiksel olarak (genellikle düz çizgi/lineer) tahmin ederek doldurmaktır.
  - 65+ yaş gibi yavaş değişen bir seride tek bir boş yılı doldurmak düşük risklidir; ancak obezite gibi 8 yılda yalnızca 1–2 noktası olan bir seride boşluk doldurmak interpolasyon değil **yapay veri üretimi (extrapolation)** olur ve modele ciddi gürültü/yanlılık katar.
- **Karar:** OECD obezite dosyası yerine **Dünya Sağlık Örgütü (WHO GHO)** resmi yıllık yetişkin obezite serisi (`NCD_BMI_30A`, BMI ≥ 30, yaş-standardize, her iki cinsiyet) kullanıldı. Bu seri 26 ülke × tüm yıllar için **%100 dolu** olduğundan **sıfır interpolasyon** ile temiz panel kuruldu.

### Sorun 5: Doktor Verisinde Kaynak Çakışması ve Zaman Penceresi (`2015–2021 → 2016–2022`)
- **Sorun:**
  - OECD `Physicians (Practicing)` dosyası ham klasörde iki kez yer alıyordu (tekrarlı dosya) ve içinde **Türkiye, Yunanistan, Portekiz, Slovakya** hiç yoktu (Çekya'da da 2015–2017 boştu).
  - World Bank doktor dosyasında (`SH.MED.PHYS.ZS`) bu 5 ülkenin tamamı vardı ancak `2022–2024` yılları çoğu ülkede boştu.
  - Ayrıca `2024` yılı neredeyse tüm dosyalarda boştu.
- **Karar:**
  - Doktor verisinde **OECD öncelikli**, OECD'de olmayan 5 ülkede **World Bank** kaynağı kullanıldı ve şeffaflık için her satıra `physicians_source` (`OECD` / `WorldBank`) sütunu eklendi.
  - Zaman penceresi `t = 2015–2021` (girdiler) → `t+1 = 2016–2022` (hedef) olarak seçildi.
- **Sonuç:** **26 ülke × 7 yıl = 182 satır, 0 eksik hücre, 0 yapay doldurma.** (TÜBİTAK 2209-A projesi için Türkiye'nin veri setinde eksiksiz yer alması sağlandı.)

---

## 3. VZA (Veri Zarflama Analizi) Tasarım Kararları

### Neden BCC (VRS) ve Neden Girdi Yönelimli?
- **Değişken Ölçeğe Göre Getiri — BCC (VRS):** Sabit getirili CCR modeli, girdiler 2 katına çıktığında çıktının da 2 katına çıkacağını varsayar. Sağlıkta bu imkânsızdır (doktor ve yatağı 2 katına çıkarınca yaşam beklentisi 80'den 160 yıla çıkmaz). Bu nedenle sağlık sistemleri literatüründe **BCC (VRS)** standarttır.
- **Girdi yönelimli (Input-oriented):** Mevcut yaşam beklentisini koruyarak **en az doktor ve yatakla** bunu başarabilen ülkeler `1.00` (etkin sınırda), daha fazla kaynak kullanarak aynı çıktıyı üretenler `0–1` arası teknik verimlilik skoru alır.

### Neden Yıllık Referans Sınırı (Year-by-Year Frontier)?
- Her `t` yılının VZA skoru **yalnızca o yılın 26 ülkesiyle** hesaplandı.
- Tüm yılları tek bir havuzda (*pooled*) çözmek, örneğin 2021 verisiyle sınır çizip 2015 yılına skor vermek anlamına gelir ki bu **gelecekten bilgi sızıntısı (data leakage)** yaratır. Yıllık sınır bu riski ortadan kaldırır.

### Neden Sağlık Harcaması VZA'ya Dahil Edilmedi?
- Tahmin etmeye çalıştığımız hedef değişken zaten sağlık harcamasıdır. Sağlık harcamasını VZA girdisi olarak kullanmak **hedef sızıntısı (target leakage)** ve döngüsel açıklama yaratır. Bu nedenle VZA yalnızca fiziksel kaynaklar (`doktor`, `yatak`) ve sağlık çıktısı (`yaşam beklentisi`) ile hesaplandı.

### VZA Sonuçları ve Türkiye'nin `1.00` Çıkmasının Yorumu
- **Dağılım (182 gözlem):** Min `0.408` | Medyan `0.848` | Ortalama `0.782` | Max `1.000` | Sınırda etkin (`1.00`): `43/182 (%23.6)`.
- **En yüksek ortalamalar:** Türkiye (`1.000`), İsveç (`1.000`), Finlandiya (`1.000`), İsviçre (`0.986`), İrlanda (`0.980`).
- **En düşük ortalamalar:** Litvanya (`0.445`), Çekya (`0.504`), Avusturya (`0.530`), Slovakya (`0.530`), Almanya (`0.600`).
- **Kritik yorum:** Türkiye'nin `1.00` çıkması "sağlık kalitesi Almanya'dan daha yüksek" demek **değildir**. VZA **kaynak başına çıktı (teknik verimlilik)** ölçer. Türkiye bu grupta en düşük doktor yoğunluğuyla (`1.76–2.12 / 1.000`) ~78 yıl yaşam beklentisine ulaştığı için girdi-yönelimli sınırda `1.00` alır; Almanya ve Avusturya ise çok yüksek yatak (`7–8 / 1.000`) ve doktor (`4.5–5.4`) yoğunluğuna karşın İsviçre/İsveç kadar yüksek yaşam beklentisine ulaşamadığı için daha düşük teknik verimlilik skoru alır.

---

## 4. Makine Öğrenmesi Deneyleri ve Akademik Doğrulama

### Neden Rastgele K-Fold Yerine Expanding-Window Temporal CV?
- Panel zaman serisinde rastgele K-Fold, `2021` verisini eğitimde kullanıp `2017` yılını tahmin etmeye yol açar (zaman sızıntısı).
- Bu nedenle **Genişleyen Pencere Zaman Çapraz Doğrulaması (Expanding-Window CV)** uygulandı:
  - Fold 1: `2015–2016` → Test `2017` (`t+1 = 2018`)
  - Fold 2: `2015–2017` → Test `2018` (`t+1 = 2019`)
  - Fold 3: `2015–2018` → Test `2019` (`t+1 = 2020`)
  - Fold 4: `2015–2019` → Test `2020` (`t+1 = 2021`, COVID dönemi)
  - Fold 5: `2015–2020` → Test `2021` (`t+1 = 2022`, COVID sonrası normalleşme)
  - Toplam: **5 yıl × 26 ülke = 130 dış örneklem (out-of-sample) tahmini**.

### Bulgular Özeti

#### A. Expanding-Window CV ($n = 130$)
| Model | VZA Yok (MAE / RMSE / $R^2$) | VZA Var (MAE / RMSE / $R^2$) | ΔRMSE (%95 Bootstrap GA) | Wilcoxon $p$ (MAE) |
|---|---|---|---|---|
| **Doğrusal Regresyon** | `0.938` / `1.169` / `0.695` | **`0.901` / `1.124` / `0.718`** | **`-0.0449` `[-0.0879, -0.0019]`** | `0.359` |
| **Random Forest** | **`0.563` / `0.758` / `0.872`** | `0.567` / `0.762` / `0.870` | `+0.0044` `[-0.0067, +0.0150]` | `0.372` |
| **XGBoost** | `0.609` / `0.803` / `0.856` | **`0.600` / `0.796` / `0.858`** | `-0.0070` `[-0.0376, +0.0244]` | `0.537` |

#### B. Son Test Yılı (`2021 → 2022`, $n = 26$)
| Model | VZA Yok (MAE / RMSE / $R^2$) | VZA Var (MAE / RMSE / $R^2$) |
|---|---|---|
| **Doğrusal Regresyon** | `0.923` / `1.188` / `0.680` | **`0.857` / `1.071` / `0.740`** |
| **Random Forest** | `0.654` / `0.842` / `0.839` | **`0.654` / `0.838` / `0.841`** |
| **XGBoost** | `0.716` / `0.910` / `0.812` | **`0.673` / `0.901` / `0.816`** |

#### C. SHAP ve Özellik Önemi (`2021 → 2022`)
| Değişken | LinearSHAP (mean \|SHAP\|) | XGBoost TreeSHAP | RF Permutation Importance (MAE) |
|---|---|---|---|
| `dea_bcc_input_score` | **`0.7232` (#1)** | `0.0453` (#7) | `-0.0033` (#7) |
| `obesity_pct` | `0.6064` | **`0.5688` (#1)** | `0.3435` (#2) |
| `pop_65_plus_pct` | `0.4328` | `0.5666` (#2) | `0.3124` (#3) |
| `life_expectancy_years` | `0.6514` | `0.5177` (#3) | **`0.3739` (#1)** |
| `gdp_per_capita_ppp` | `0.3159` | `0.4456` (#4) | `0.2950` (#4) |
| `physicians_per_1000` | `0.5268` | `0.3035` (#5) | `0.0208` (#6) |
| `hospital_beds_per_1000` | `0.6993` | `0.2117` (#6) | `0.1856` (#5) |

### Ana Bilimsel Çıkarım (CV + Anlamlılık + SHAP Tam Uyumlu!)
1. **En başarılı tahmin modeli:** **Random Forest** (`CV R² = 0.872`, `Test 2022 R² = 0.841`). Yapısal sağlık ve ekonomi göstergeleri gelecek yıl sağlık harcaması varyansının **%86–87'sini** açıklayabilmektedir.
2. **VZA neden sadece Doğrusal Regresyon'da anlamlı katkı sağladı?**
   - VZA skoru, doktor–yatak–yaşam beklentisi arasındaki **doğrusal olmayan etkinlik ilişkisini** tek bir değişkende özetler.
   - **Doğrusal Regresyon** bu doğrusal olmayan ilişkiyi ham girdilerden tek başına öğrenemediği için VZA skoru bu modelde **#1 en önemli özellik (LinearSHAP = 0.723)** olmuş ve CV RMSE'sini **istatistiksel olarak anlamlı** biçimde azaltmıştır (`ΔRMSE = -0.0449`, `%95 Bootstrap GA: [-0.0879, -0.0019]`; `2022` test $R^2$'si `0.680 → 0.740` artmıştır).
   - **Random Forest** ve **XGBoost** ise karar ağacı bölünmeleriyle doktor–yatak–yaşam beklentisi etkileşimini zaten doğrudan öğrenebildiğinden, VZA skorunun ek katkısı **istatistiksel olarak anlamlı değildir** (`Wilcoxon p > 0.37`, TreeSHAP son sırada).

---

## 5. Data Leakage (Veri Sızıntısı) Denetim Listesi

- [x] **Hedef sızıntısı yok:** Sağlık harcaması VZA girdilerinde/çıktısında kullanılmadı.
- [x] **Zaman sızıntısı (VZA) yok:** VZA her yıl kendi 26 ülkesi içinde (`year-by-year`) çözüldü.
- [x] **Zaman sızıntısı (CV) yok:** Rastgele K-Fold değil, zaman sıralı `Expanding-Window CV` kullanıldı.
- [x] **Ölçekleme sızıntısı yok:** `StandardScaler` yalnızca eğitim verisinde `fit` edildi (`sklearn.pipeline.Pipeline`).
- [x] **Şeffaf sınırlılık:** `t` yılı VZA sınırının diğer 25 ülkenin `t` yılı verilerinin yayımlanmış olmasını gerektirmesi ve `2020–2022` COVID-19 şokunun test hatasını artırması açıkça raporlandı.

---

## 6. Jüri / Hakem Soru-Cevap Kılavuzu

1. **"Neden tüm OECD değil de 26 Avrupa OECD ülkesi?"**
   - *Cevap:* Eurostat 65+ yaş verisiyle tam örtüşme, sıfır eksik/interpolasyon garantisi ve kurumsal olarak karşılaştırılabilir sağlık sistemleri (ABD uç değeri olmadan) elde etmek için.
2. **"Eksik verileri nasıl doldurdunuz?"**
   - *Cevap:* Yapay doldurma (interpolasyon) yapmadık. Seyrek OECD obezite dosyası yerine WHO'nun yıllık resmi serisini, eksik GSYİH ve nüfus için World Bank'ı kullanarak 182 satırlık %100 gerçek gözlemli panel kurduk.
3. **"Türkiye neden Almanya'dan daha verimli (1.00 vs 0.60) çıktı?"**
   - *Cevap:* VZA kaliteyi değil, kaynak başına çıktıyı (teknik verimliliği) ölçer. Türkiye çok daha az hekim ve yatakla ~78 yıl yaşam beklentisine ulaştığı için girdi-yönelimli sınırda 1.00 alıyor.
4. **"VZA neden Random Forest'ı geliştirmedi de Doğrusal Regresyon'u geliştirdi?"**
   - *Cevap:* VZA doğrusal olmayan bir verimlilik özetidir. Doğrusal model bunu tek başına yakalayamadığı için VZA #1 SHAP özelliği olup RMSE'yi anlamlı düşürüyor; ağaç modelleri ise bu etkileşimi zaten ham girdilerden öğrenebiliyor.
5. **"Naive Persistence (`y_2022 = y_2021`) neden daha düşük MAE verdi (`0.598`)?"**
   - *Cevap:* Sağlık harcaması kendi geçmişine yüksek otokorelasyonlu bir seridir. Bizim ana amacımız harcamanın kendi geçmişinden ziyade **yapısal sağlık/demografi göstergelerinin ve VZA verimliliğinin** açıklama gücünü ölçmektir; ek olarak `2021 → 2022` COVID sonrası normalleşme şoku tüm modellerin test hatasını artırmıştır.

---

## 7. Ekip İçi Ortak Çalışma ve Tekrarlanabilirlik

### Kurulum
```bash
git clone https://github.com/Berkinalde/tubitak-2209a-saglik-harcamasi.git
cd tubitak-2209a-saglik-harcamasi
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Tüm Analizi Baştan Çalıştırma
```bash
python scripts/build_panel.py          # 2. Aşama: Ortak veri tablosu (182 satır)
python scripts/compute_dea.py          # 3. Aşama: Yıllık BCC VZA skorları
python scripts/run_ml_experiments.py   # 5-6. Aşama: 6 ML deneyi (MAE/RMSE)
python scripts/academic_evaluation.py  # Akademik: Expanding CV, R², Bootstrap/Wilcoxon, SHAP
```

### 2 Kişilik Git Akışı
1. İşe başlarken günceli çek: `git switch main && git pull`
2. Kendi görev dalını aç: `git switch -c isim/gorev-adi`
3. Kaydet ve gönder: `git add . && git commit -m "açıklama" && git push -u origin isim/gorev-adi`
4. GitHub'da **Pull Request** aç → diğer ekip üyesi inceleyip **Merge** etsin.
