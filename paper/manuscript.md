# Sağlık Sisteminde Teknik Verimlilik Gelecek Yıl Harcamasını Öngörür mü? Avrupa OECD Ülkelerinde VZA ve Makine Öğrenmesi Analizi

**Berkin Aldemir, Pelin**  
*TÜBİTAK 2209-A Üniversite Öğrencileri Araştırma Projeleri Destekleme Programı*  
*Kod ve Veri Deposu:* https://github.com/Berkinalde/tubitak-2209a-saglik-harcamasi

---

## Öz

Sağlık harcamalarının gayrisafi yurt içi hasıla (GSYİH) içindeki payını bir yıl önceden öngörmek, kamu bütçesi ve sağlık politikası planlaması için temel bir gereksinimdir. Bu çalışmada, 26 Avrupa Ekonomik İşbirliği ve Kalkınma Örgütü (OECD) ülkesinin 2015 ile 2021 yılları arasındaki yapısal göstergeleri kullanılarak 2016 ile 2022 yıllarına ait sağlık harcamaları tahmin edilmektedir. Çalışmanın temel amacı, Veri Zarflama Analizi (VZA) ile hesaplanan teknik verimlilik skorunun makine öğrenmesi modellerinde gelecek yıl tahmin hatasını azaltıp azaltmadığını veri sızıntısı olmadan test etmektir. Hedef sızıntısını önlemek için VZA girdilerine sağlık harcaması dahil edilmemiş, her yılın verimlilik sınırı yalnızca o yılın ülkeleriyle çözülmüş ve zaman sıralı genişleyen pencere çapraz doğrulaması uygulanmıştır. Bulgular, yapısal göstergelerin gelecek yıl sağlık harcaması varyansının %86 ile %91'ini açıkladığını göstermektedir. VZA skoru, Doğrusal Regresyon modelinde en önemli özellik olup hata kareler ortalamasının karekökünü (RMSE) istatistiksel olarak anlamlı biçimde azaltmaktadır (%95 bootstrap güven aralığı [-0.088, -0.002]). Buna karşın Random Forest, ExtraTrees ve XGBoost gibi ağaç tabanlı modellerde VZA skorunun ek katkısı istatistiksel olarak anlamlı değildir.

## Abstract

Forecasting next-year health expenditure as a share of gross domestic product (GDP) supports fiscal planning and health system budgeting. We evaluate whether Data Envelopment Analysis (DEA) technical efficiency scores reduce next-year prediction errors across 26 European Organisation for Economic Co-operation and Development (OECD) countries over 182 complete country-year observations (inputs from 2015 to 2021, targets from 2016 to 2022). To prevent data leakage, health expenditure is excluded from DEA inputs, efficiency frontiers are computed separately for each year, and models are assessed via expanding-window temporal cross-validation. Structural health and economic indicators explain 86% to 91% of next-year expenditure variance, with ExtraTrees achieving the lowest overall error (RMSE = 0.64, R² = 0.91). Adding the DEA efficiency score yields a statistically significant RMSE reduction in Linear Regression (95% bootstrap CI [-0.088, -0.002]) and ranks first in LinearSHAP importance. In contrast, tree ensembles learn non-linear resource interactions directly from raw inputs, leaving no statistically significant gain from DEA.

---

## 1. Giriş

Sağlık harcamaları, yaşlanan nüfus ve artan kronik hastalık yükü nedeniyle Avrupa ülkelerinde kamu bütçelerinin en hızlı büyüyen kalemlerinden biridir. Gelecek yılın sağlık harcamasını mevcut yılın yapısal göstergelerinden öngörmek, mali sürdürülebilirlik planlaması açısından doğrudan önem taşır. Literatürde demografik ve ekonomik göstergelerle sağlık harcaması arasındaki ilişkiler sıkça incelense de, sağlık sisteminin mevcut kaynaklarını ne kadar verimli kullandığının gelecek yıl harcamasını tahmin etmedeki rolü yeterince sınanmamıştır.

Bu çalışmada iki temel soruya yanıt arıyoruz. İlk olarak, yalnızca yapısal sağlık, demografi ve ekonomi göstergeleri kullanılarak bir sonraki yılın sağlık harcaması ne ölçüde öngörülebilir? İkinci olarak, doktor ve hastane yatağı kaynaklarının yaşam beklentisine dönüşümünü ölçen VZA teknik verimlilik skoru eklendiğinde makine öğrenmesi modellerinin gelecek yıl tahmin hatası azalır mı? Bu soruları yanıtlamak için 26 Avrupa OECD ülkesini kapsayan, eksiksiz ve yapay doldurma içermeyen bir panel veri seti kuruyoruz.

Çalışmanın üç somut katkısı bulunmaktadır. Birincisi, sağlık harcamasını VZA girdilerinin dışında bırakan ve her yılı kendi referans sınırında çözen sızıntısız bir gelecek yıl tahmin kurgusu sunuyoruz. İkincisi, genişleyen pencere zaman çapraz doğrulaması, bootstrap güven aralıkları ve SHAP değerleri aracılığıyla VZA skorunun doğrusal ve doğrusal olmayan modellerdeki farklı etkisini ortaya koyuyoruz. Üçüncüsü, pandemi şokunun tahmin hatalarını nasıl büyüttüğünü ve hangi ülkelerde modellerin yanıldığını açıkça raporluyoruz.

---

## 2. Veri ve Kapsam

Çalışma, 26 Avrupa OECD ülkesini (Avusturya, Belçika, Çekya, Danimarka, Estonya, Finlandiya, Fransa, Almanya, Yunanistan, Macaristan, İzlanda, İrlanda, İtalya, Letonya, Litvanya, Lüksemburg, Hollanda, Norveç, Polonya, Portekiz, Slovakya, Slovenya, İspanya, İsveç, İsviçre ve Türkiye) kapsamaktadır. Avrupa OECD kapsamının seçilme nedeni, Eurostat 65+ yaş verisiyle tam örtüşme sağlaması ve sağlık sistemleri arasında kurumsal karşılaştırılabilirliği korumasıdır. Birleşik Krallık, OECD hastane yatağı verisinin tüm yıllarda eksik olması ve 2020 sonrası Eurostat 65+ yaş verisinin bulunmaması nedeniyle kapsam dışı bırakılmıştır.

Ham veri incelemesinde üç önemli uyuşmazlık tespit edilerek modelleme öncesinde giderilmiştir. İlk olarak, OECD hastane yatağı verisi toplam adet olarak raporlandığı için World Bank toplam nüfus serisine (SP.POP.TOTL) bölünerek 1.000 kişi başına yatak sayısına dönüştürülmüştür. İkinci olarak, OECD vücut ağırlığı dosyasında yıllık gözlemler çok seyrek olduğundan yapay interpolasyon yapmak yerine Dünya Sağlık Örgütü (WHO) resmi yıllık yetişkin obezite serisi (NCD_BMI_30A) kullanılmıştır. Üçüncü olarak, kişi başına GSYİH için enflasyon ve kur farklarından arındırılmış sabit fiyatlı Satın Alma Gücü Paritesi (PPP) serisi (NY.GDP.PCAP.PP.KD) eklenmiştir.

Doktor yoğunluğu için OECD verisi öncelikli alınmış, OECD aktif hekim serisinde yer almayan beş ülkede (Türkiye, Yunanistan, Portekiz, Slovakya ve Çekya 2015–2017) World Bank hekim serisi (SH.MED.PHYS.ZS) kullanılmıştır. Girdi yılları 2015 ile 2021, hedef sağlık harcaması yılları ise 2016 ile 2022 olarak eşleştirildiğinde 26 ülke ve 7 yıl boyunca toplam 182 satırlık, sıfır eksik hücreli ve sıfır interpolasyonlu bir panel tablosu elde edilmiştir. Tablo 1, tüm değişkenlerin kaynaklarını, birimlerini ve dağılım özetlerini göstermektedir.

| Değişken | Rol | Kaynak | Birim | Min | Medyan | Max |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: |
| Sağlık harcaması (t+1) | Hedef | OECD SHA | % GSYİH | 3.7 | 9.1 | 12.7 |
| 65+ yaş nüfus oranı | Girdi (ML) | Eurostat | % Nüfus | 8.0 | 19.0 | 23.5 |
| Kişi başına GSYİH | Girdi (ML) | World Bank | Sabit PPP \$ | 25,985 | 49,758 | 136,772 |
| Yetişkin obezite oranı | Girdi (ML) | WHO GHO | % Nüfus | 10.3 | 19.8 | 29.9 |
| Doktor yoğunluğu | Girdi (VZA, ML) | OECD / WB | / 1.000 kişi | 1.8 | 3.9 | 6.4 |
| Hastane yatağı | Girdi (VZA, ML) | OECD / WB | / 1.000 kişi | 2.0 | 4.4 | 8.1 |
| Yaşam beklentisi | Çıktı (VZA) / Girdi | OECD | Yıl | 73.1 | 81.5 | 84.0 |

*Tablo 1. Avrupa OECD panel veri setinin (26 ülke, 2015–2021 girdileri ve 2016–2022 hedefleri, n = 182) değişken tanımları, kaynakları ve temel özet istatistikleri. Veri setinde eksik gözlem veya yapay interpolasyon bulunmamaktadır.*

---

## 3. Sızıntısız VZA Tasarımı

### Verimlilik Modeli

Her ülke ve yıl için teknik verimlilik skoru, girdi yönelimli Banker-Charnes-Cooper (BCC) modeli ile hesaplanmıştır. Girdiler 1.000 kişi başına doktor sayısı ve hastane yatağı sayısı, çıktı ise doğuşta yaşam beklentisidir. Sağlık sistemlerinde fiziksel kaynaklar iki katına çıktığında yaşam beklentisinin doğrusal olarak iki katına çıkması mümkün olmadığından, sabit ölçeğe göre getiri (CCR) yerine değişken ölçeğe göre getiri (BCC) varsayımı tercih edilmiştir.

Hedef sızıntısını engellemek için sağlık harcaması VZA modeline hiçbir aşamada dahil edilmemiştir. Zaman sızıntısını engellemek için ise tüm yıllar tek bir havuzda çözülmemiş, her yılın verimlilik sınırı yalnızca o yılın 26 ülkesi kullanılarak ayrı ayrı hesaplanmıştır. Tek metodolojik varsayım, t yılına ait sınırın hesaplanabilmesi için diğer 25 ülkenin aynı yılki doktor, yatak ve yaşam beklentisi verilerinin yayımlanmış olmasıdır.

### Ülke Bazlı Verimlilik Bulguları

182 gözlem genelinde VZA skorları 0.41 ile 1.00 arasında dağılmakta olup medyan değer 0.85, ortalama değer 0.78'dir. Gözlemlerin %23.6'sı (43/182) verimlilik sınırında (1.00) yer almaktadır. Şekil 1, 26 Avrupa OECD ülkesinin 2015–2021 dönemi ortalama VZA verimlilik sıralamasını sunmaktadır.

![Şekil 1: Avrupa OECD ülkelerinin ortalama VZA teknik verimlilik skorları](figures/fig1_dea_ranking.png)

*Şekil 1. 26 Avrupa OECD ülkesinin 2015–2021 dönemi ortalama girdi yönelimli BCC VZA teknik verimlilik skorları. Kesikli dikey çizgi tam teknik verimlilik sınırını (1.00) gösterir. Türkiye, en düşük hekim yoğunluğu ile 78 yıl civarında yaşam beklentisine ulaştığı için tüm yıllarda sınırda (1.00) yer alırken, yüksek yatak ve hekim yoğunluğuna sahip Almanya (0.60) ve Avusturya (0.53) daha düşük teknik verimlilik skorları almaktadır.*

Şekil 1'deki sıralama yorumlanırken teknik verimlilik ile klinik bakım kalitesi birbirinden ayrılmalıdır. Türkiye'nin 1.00 skoru alması, Avrupa'daki en yüksek sağlık kalitesine sahip olduğu anlamına gelmez; aksine mevcut en düşük doktor yoğunluğu (1.8–2.1 / 1.000 kişi) ile 78 yıl yaşam beklentisine ulaştığını gösterir. Buna karşılık Almanya ve Avusturya gibi yüksek yatak kapasiteli sistemler, benzer yaşam beklentisi için daha yoğun fiziksel kaynak kullandıklarından girdi yönelimli sınırın gerisinde kalmaktadır.

---

## 4. VZA Tahmini İyileştiriyor mu?

### Deney ve Doğrulama Kurgusu

Gelecek yıl sağlık harcamasını tahmin etmek için önce üç ana model (Doğrusal Regresyon, Random Forest ve XGBoost) hem VZA skoru olmadan (6 yapısal gösterge) hem de VZA skoru eklenerek (7 gösterge) değerlendirilmiştir. Farklı algoritma ailelerinin davranışını görmek amacıyla ek olarak Ridge, ElasticNet, Radyal Tabanlı Destek Vektör Regresyonu (SVR-RBF) ve ExtraTrees modelleri ile sıfır öğrenmeli Naive Persistence referansı ($\hat{y}_{t+1} = y_t$) karşılaştırılmıştır.

Panel zaman serisinde rastgele K-Fold çapraz doğrulama gelecek yıllardan eğitim setine bilgi sızdırır. Bu nedenle 2017 ile 2021 girdi yıllarını (2018–2022 hedeflerini) kapsayan 5 katmanlı genişleyen pencere zaman çapraz doğrulaması (Expanding-Window CV, toplam n = 130 dış örneklem tahmini) uygulanmıştır. Doğrusal ve çekirdek tabanlı modellerde standartlaştırma işlemi yalnızca eğitim katmanlarında yapılmıştır.

### Karşılaştırmalı Performans ve Anlamlılık

Tablo 2 ve Şekil 2(a), genişleyen pencere çapraz doğrulamasında tüm modellerin hata ve açıklama gücü ($R^2$) sonuçlarını göstermektedir. Yapısal göstergeler gelecek yıl sağlık harcaması varyansının %86 ile %91'ini açıklamaktadır. En düşük genel hatayı ExtraTrees (MAE = 0.47, RMSE = 0.64, $R^2$ = 0.91) elde ederken, ana üçlü içinde Random Forest (RMSE = 0.76, $R^2$ = 0.87) ilk sırada yer almaktadır.

| Model | VZA Yok (MAE / RMSE / $R^2$) | VZA Var (MAE / RMSE / $R^2$) | ΔRMSE (%95 Bootstrap GA) | Wilcoxon p |
| :--- | :---: | :---: | :---: | :---: |
| Doğrusal Regresyon | 0.94 / 1.17 / 0.70 | **0.90 / 1.12 / 0.72** | **-0.045 [-0.088, -0.002]** | 0.359 |
| Random Forest | **0.56 / 0.76 / 0.87** | 0.57 / 0.76 / 0.87 | +0.004 [-0.007, +0.015] | 0.372 |
| XGBoost | 0.61 / 0.80 / 0.86 | **0.60 / 0.80 / 0.86** | -0.007 [-0.038, +0.024] | 0.537 |
| ExtraTrees *(Ek)* | **0.47 / 0.64 / 0.91** | 0.47 / 0.64 / 0.91 | +0.000 *(ek karşılaştırma)* | — |
| SVR-RBF *(Ek)* | **0.55 / 0.78 / 0.87** | 0.55 / 0.78 / 0.86 | +0.006 *(ek karşılaştırma)* | — |

*Tablo 2. Genişleyen pencere zaman çapraz doğrulaması (2018–2022 hedefleri, n = 130) sonuçları ve VZA katkısının 5.000 tekrarlı bootstrap %95 güven aralıkları ile eşleştirilmiş Wilcoxon işaretli sıra testi p-değerleri. Naive Persistence referansı MAE = 0.40, RMSE = 0.58, R² = 0.93 değerindedir.*

İstatistiksel anlamlılık testleri çarpıcı bir ayrışma ortaya koymaktadır. Doğrusal Regresyon modelinde VZA skorunun eklenmesi CV RMSE değerini 0.045 puan düşürmekte ve %95 bootstrap güven aralığı [-0.088, -0.002] sıfırı kesmemektedir. Son test yılı olan 2022'de Doğrusal Regresyon'un $R^2$ değeri VZA ile 0.68'den 0.74'e yükselmektedir. Buna karşılık Random Forest, XGBoost, ExtraTrees ve SVR modellerinde VZA'nın hata üzerindeki etkisi sıfıra yakındır ve istatistiksel olarak anlamlı değildir (p > 0.37).

![Şekil 2: Model karşılaştırması ve pandemi şoku duyarlılık analizi](figures/fig2_model_comparison.png)

*Şekil 2. (a) Tüm dönem genişleyen pencere çapraz doğrulamasında (n = 130) altı makine öğrenmesi modelinin VZA'sız ve VZA'lı RMSE karşılaştırması ile Naive Persistence referansı (kesikli çizgi). (b) Pandemi öncesi dönem (2018–2019, n = 52) ile COVID-19 ve sonrası dönemin (2020–2022, n = 78) RMSE karşılaştırması. Pandemi şoku tüm modellerde tahmin hatasını yaklaşık 2.5 kat artırmaktadır.*

---

## 5. Sinyal Nerede?

VZA skorunun neden yalnızca Doğrusal Regresyon'da anlamlı iyileşme sağladığını anlamak için 2022 test seti üzerinde SHAP (SHapley Additive exPlanations) analizi uygulanmıştır. Doğrusal Regresyon için kesin LinearSHAP değerleri, XGBoost için ise kesin TreeSHAP değerleri hesaplanmıştır. Şekil 3, iki model ailesindeki özellik önemi sıralamasını yan yana göstermektedir.

![Şekil 3: Doğrusal Regresyon LinearSHAP ve XGBoost TreeSHAP özellik önemi karşılaştırması](figures/fig3_shap_comparison.png)

*Şekil 3. 2022 test seti üzerinde ortalama mutlak SHAP değerleri (% GSYİH puanı). (a) Doğrusal Regresyon'da VZA verimlilik skoru (terakota) 0.72 ile birinci sırada yer almaktadır. (b) XGBoost modelinde en yüksek katkıyı obezite (0.57), 65+ yaş nüfus (0.57) ve yaşam beklentisi (0.52) sağlarken VZA skoru 0.05 ile son sırada kalmaktadır.*

SHAP bulguları, çapraz doğrulama ve anlamlılık testleriyle birebir tutarlıdır. VZA skoru, doktor, yatak ve yaşam beklentisi arasındaki doğrusal olmayan verimlilik oranını tek bir değişkende özetler. Doğrusal Regresyon bu etkileşimi ham girdilerden tek başına öğrenemediği için VZA skoru bu modelde en güçlü tahmin edici konumuna geçmektedir. Ağaç tabanlı XGBoost ve Random Forest ise aynı kaynak etkileşimlerini kendi bölünme kurallarıyla doğrudan yakaladığından, tahmin gücünü kronik hastalık yükü (obezite), demografik yaşlanma (65+ yaş) ve ekonomik refah (kişi başı GSYİH) değişkenlerinden almaktadır.

---

## 6. Pandemi Şoku ve Hata Vakaları

Şekil 2(b)'de görüldüğü gibi, tahmin hatalarının büyük bölümü COVID-19 döneminden kaynaklanmaktadır. Pandemi öncesi yıllarda (2018–2019 hedefleri, n = 52) yapısal göstergelerle ExtraTrees $R^2$ = 0.99 (MAE = 0.17), SVR-RBF $R^2$ = 0.98 (MAE = 0.20), XGBoost $R^2$ = 0.96 ve Random Forest $R^2$ = 0.95 düzeyine ulaşmaktadır. Pandemi ve normalleşme yıllarında (2020–2022, n = 78) ise ani kamu harcaması artışları ve GSYİH daralmaları nedeniyle tüm modellerin hatası iki kattan fazla büyümektedir.

![Şekil 4: 2022 gerçekleşen ve tahmin edilen sağlık harcamaları ile hata vakaları](figures/fig4_predictions_2022.png)

*Şekil 4. 2022 test yılında (n = 26) gerçekleşen ve tahmin edilen sağlık harcamaları (% GSYİH). Kesikli çizgi mükemmel tahmini (y = x) gösterir. Türkiye (gerçek %3.7, RF tahmini %5.4) ve Norveç (gerçek %7.9, RF tahmini %9.8), 2022 yılındaki makroekonomik payda şokları nedeniyle en yüksek aşırı tahmin hatasının oluştuğu başlıca hata vakalarıdır.*

Şekil 4, 2022 test setindeki somut hata vakalarını görünür kılmaktadır. Modeller Avrupa genelindeki harcama sıralamasını başarıyla yakalasa da, iki ülkede belirgin sapmalar ortaya çıkmıştır. Türkiye'de sağlık harcamasının GSYİH payı 2021'de %4.6 iken 2022'de %3.7'ye gerilemiş, eğitim seti pandemi dönemini gördüğü için modeller %4.6 ile %5.4 arasında yüksek tahmin üretmiştir. Benzer biçimde Norveç'te 2022 enerji fiyat artışıyla GSYİH paydasının hızla büyümesi harcama oranını %9.8'den %7.9'a çekmiş ve yapısal modeller bu ani makroekonomik şoku öngörememiştir.

---

## 7. İlgili Çalışmalar

**Sağlık sistemlerinde VZA uygulamaları.** Charnes, Cooper ve Rhodes (1978) tarafından geliştirilen ve Banker, Charnes ve Cooper (1984) ile değişken ölçeğe göre getiriye genişletilen VZA, sağlık sistemlerinin teknik verimliliğini ölçmede yaygın biçimde kullanılmaktadır. Önceki çalışmaların çoğu belirli bir kesit yılındaki ülke sıralamalarına odaklanırken, bu çalışma VZA skorunu sızıntısız yıllık sınırlarla bir sonraki yılın harcama tahminine girdi olarak taşımaktadır.

**Sağlık harcaması öngörüsü ve makine öğrenmesi.** Klasik panel ekonometrisi doğrusal ilişkiler üzerine kurulurken, Breiman (2001) tarafından önerilen Random Forest, Geurts, Ernst ve Wehenkel (2006) tarafından geliştirilen ExtraTrees, Drucker ve arkadaşları (1997) tarafından sunulan Destek Vektör Regresyonu ve Chen ile Guestrin (2016) tarafından geliştirilen XGBoost yüksek doğrusal olmayan tahmin gücü sunmaktadır. Bu çalışmada Lundberg ve Lee (2017) tarafından önerilen SHAP çerçevesi kullanılarak, VZA'nın doğrusal ve ağaç tabanlı modellerde neden farklı davrandığı açıklanabilir biçimde gösterilmiştir.

---

## 8. Sonuç ve Tartışma

Bu çalışma, 26 Avrupa OECD ülkesinde yapısal sağlık, demografi ve ekonomi göstergelerinin gelecek yıl sağlık harcamasını yüksek açıklama gücüyle ($R^2$ = 0.87–0.91, pandemi öncesi 0.95–0.99) öngörebildiğini göstermektedir. Temel yöntemsel bulgumuz, VZA verimlilik skorunun tahmin katkısının kullanılan model ailesine bağlı olduğudur. VZA skoru, yorumlanabilir Doğrusal Regresyon modelinde en önemli özellik olarak RMSE'yi istatistiksel olarak anlamlı biçimde düşürürken, ağaç tabanlı topluluk modellerinde ham kaynak göstergelerinden ek bir anlamlı kazanç sağlamamaktadır.

Politika açısından bakıldığında, SHAP analizi Avrupa'da sağlık harcamalarını sürükleyen başlıca yapısal güçlerin obezite oranı ve 65+ yaş nüfus artışı olduğunu göstermektedir. Türkiye özelinde değerlendirildiğinde, düşük hekim yoğunluğuna karşın yüksek teknik verimlilik (VZA = 1.00) ve düşük GSYİH payı (%3.7–4.6) kısa vadede maliyet avantajı gibi görünse de, yüksek obezite oranı (%29.5) ve hızla yaşlanan nüfus (%8.0'dan %9.5'e) orta vadede sağlık bütçesi üzerinde güçlü bir yukarı yönlü baskı oluşturmaktadır.

Çalışmanın üç temel sınırlılığı gelecek araştırmalar için yol göstermektedir. Birincisi, sağlık harcaması serisi güçlü otokorelasyon taşıdığından yalnızca yapısal göstergelerle Naive Persistence referansını (MAE = 0.40) geçmek zordur; gelecek çalışmalarda gecikmeli harcama ile makroekonomik payda şoklarını birlikte modelleyen hibrit yapılar test edilebilir. İkincisi, yıllık VZA sınırı diğer ülkelerin aynı yıl verilerinin yayımlanmış olmasını gerektirmektedir; gerçek zamanlı politika uygulamalarında bir yıl gecikmeli referans sınırı sınanmalıdır. Üçüncüsü, 2023 ve sonrası pandemi-sonrası veriler eklendikçe panel ufku genişletilerek yapısal modellerin uzun dönem kararlılığı daha güçlü biçimde test edilebilir.

---

## Kaynakça

1. Banker, R. D., Charnes, A., & Cooper, W. W. (1984). Some models for estimating technical and scale inefficiencies in data envelopment analysis. *Management Science*, 30(9), 1078–1092.
2. Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32.
3. Charnes, A., Cooper, W. W., & Rhodes, E. (1978). Measuring the efficiency of decision making units. *European Journal of Operational Research*, 2(6), 429–444.
4. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *KDD*.
5. Drucker, H., Burges, C. J. C., Kaufman, L., Smola, A., & Vapnik, V. (1997). Support vector regression machines. *NeurIPS*.
6. Geurts, P., Ernst, D., & Wehenkel, L. (2006). Extremely randomized trees. *Machine Learning*, 63(1), 3–42.
7. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *NeurIPS*.
