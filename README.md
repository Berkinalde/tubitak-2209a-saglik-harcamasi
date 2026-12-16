# TÜBİTAK 2209-A Sağlık Harcaması Projesi

## Son Yol Haritası

### 1. Ham verileri inceleme

Beş dosyanın içerdiği değişkenleri, ülkeleri, yılları ve birimleri kontrol edeceğiz. Eksik, tekrarlı veya uyumsuz verileri listeleyeceğiz. Dosyalar veri kaynağıdır; yöntem kararlarını proje amacı ve veri yapısı belirler.

### 2. Ortak veri tablosu oluşturma

Her satır `ülke + yıl` olacak. Kullanılacak değişkenler:

- Sağlık harcaması: hedef değişken
- 65 yaş üstü nüfus oranı
- Kişi başına GSYİH
- Obezite oranı
- Doktor sayısı
- Hastane yatağı sayısı
- Yaşam beklentisi
- Gerekirse toplam nüfus

### 3. VZA verimlilik skoru

Doktor ve yatak sayısını girdi, yaşam beklentisini çıktı kabul ederek her ülke-yıl için teknik verimlilik skoru hesaplanacak. Sağlık harcaması VZA girdisi olarak kullanılmayacak.

### 4. Gelecek yıl tahmini tablosu

Model girdileri `t` yılından, hedef değişken `t+1` yılının sağlık harcamasından alınacak.

Örnek:

`2020 göstergeleri → 2021 sağlık harcaması`

Bu yapı, aynı yılı açıklamak yerine gelecek yıl tahminini ölçmemizi sağlayacak.

### 5. Altı ML deneyi

Üç model kullanılacak:

- Doğrusal Regresyon
- Random Forest
- XGBoost

Her model iki özellik setiyle çalıştırılacak:

1. VZA skoru olmadan
2. VZA skoru ile

Amaç, VZA skorunun gelecek yıl tahmin hatasını azaltıp azaltmadığını ölçmek.

### 6. Test ve kısa rapor

Geçmiş yıllar eğitim, sonraki yıllar doğrulama, son yıllar test için kullanılacak. Modeller MAE ve RMSE ile karşılaştırılacak.

Son raporda şunlar yer alacak:

- En başarılı model
- VZA skorunun katkısı
- Gelecek yıl tahmini
- Veri eksikleri ve sınırlılıklar

## Çalışma sırası

Önce yalnızca ham dosyaları inceleyeceğiz. Veri kapsamı netleşmeden modelleme veya kodlama aşamasına geçilmeyecek.
