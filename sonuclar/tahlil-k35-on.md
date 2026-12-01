# K3.5 ÖN hata analizi: ETTh1, H=96, rakip koşumları (yalnız VAL)

*Tarih: 2026-10-25 · Mod 1 (hata analizi, ön) · Yazan: deney-tahlilci*
*Betik: `scripts/tahlil_k35.py` (CPU, numpy/pandas, torch yok) · Ham çıktı: `sonuclar/tahlil-k35-on-cikti.txt` · Kırılım CSV: `sonuclar/tahlil-k35-on-kirilim.csv`*

## 0. Kapsam ve veri sağlaması

| Model | Tohumlar (biten) | val_mse (her tohum) | ort ± std |
|---|---|---|---|
| PatchTST | 2021, 2022 (`212030`), 2023 | 0.6941 / 0.6935 / 0.6964 | 0.6946 ± 0.0015 (n=3) |
| iTransformer | 2021, 2022 | 0.6732 / 0.6787 | 0.6760 ± 0.0039 (n=2) |
| DLinear | 2021, 2022 | 0.6767 / 0.6757 | 0.6762 ± 0.0007 (n=2) |

- Hariç tutulanlar: duman koşumları (`*-duman-test_s2021`) ve bitmemiş `20261025-192341_patchtst-…_s2022` (metrics.json yok; dokunulmadı).
- `preds_val.npz` içeriği: `pred` ve `true`, (2785, 96, 7) float16, train-ölçekli z uzayında (inverse=False). Her koşumda npz'den hesaplanan MSE `metrics.json` val_mse ile 1e-4 içinde aynı.
- **[S] Pencere sırası karışık.** TSLib `data_provider/data_factory.py:26` val yükleyicisini `shuffle=True` ile kuruyor, bu yüzden `preds_val.npz` pencere sırası her koşumda farklı (ilk indeksler: s2021 PatchTST 1529, 780, 46…). Toplam metrikler bundan etkilenmez. Zamana bağlı ya da eşleştirilmiş (pencere-pencere) her analizde koşumlar önce hizalanmalı. Betik bunu yapıyor: her `true` penceresini ham `ETTh1.csv`'den TSLib sınırlarıyla (val = satır 8544…11520, train-ölçekleyici) kurulan Y ile eşliyor. Sonuç 7/7 koşumda birebir eşleme, max|fark| 0.0019 (float16 yuvarlaması). Ham veri ile metrik hattı tutarlı, S-ihlali yok. K4c'de varyant–ebeveyn pencere eşleştirmesi için bu hizalama şart (I-eşleştirme tabanı).
- **[S] Veri artefaktı.** ETTh1'de 31 çeken her ayın 31. günü 24 saat boyunca özdeş satır (donmuş değer) içeriyor. Train'de 7×24 + 11 satır, val'de 2017-07-31 ile 2017-08-31 (48 satır), test'te 3×24 satır var. Bu bir kod hatası değil, benchmark'ın kendi verisi. Etkisi §6'da.

## 1. Naif kıyas ve genel düzey

| Tahminci | val MSE | q4 (adım 73–96) |
|---|---|---|
| Son değer tekrarı | 1.5608 | 1.8107 |
| Girdi ortalaması | 1.1465 | 1.3507 |
| Sıfır (train ortalaması) | 1.4955 | 1.4937 |
| Mevsimsel naif (son 24 sa tekrarı) | **0.8266** | 1.0683 |
| PatchTST / iTransformer / DLinear (tohum ort.) | 0.6946 / 0.6760 / 0.6762 | 0.9411 / 0.9217 / 0.8871 |

- **[D]** Üç model mevsimsel naifi yalnız %16–18 geçiyor. ETTh1-96 val'de modellerin öğrendiği yapının çoğu günlük döngü. Kalan hata büyük ölçüde öngörülemeyen seviye değişimi (§3–4).
- **[D] Val ve test ölçek farkı.** val_mse ≈ 0.68–0.69, test_mse ≈ 0.38–0.40. Neden val'in train-ölçekli z uzayında daha geniş olması: val std 1.04–1.54 (LUFL ort +0.58σ, std 1.54σ), test std'leri ise çoğunlukla <1. Ayrıca val'de donmuş gün pencereleri var. Bu bir arıza değil; val ve test mutlak değerleri kıyaslanamaz.
- **[I] Replikasyon bağlamı (yalnız rapor, karar gerekçesi değil).** Test sıralaması (PatchTST 0.384 ort, iTransformer 0.386, DLinear 0.398) val sıralamasının tersi: val'de PatchTST en kötü. Val seçimi test'e tam aktarılmayabilir (§Sınırlamalar).

## 2. Ufuk içi hata büyümesi

| Adım | 1 | 6 | 12 | 24 | 48 | 72 | 96 | q1 | q2 | q3 | q4 | q4/q1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PatchTST | **0.134** | 0.350 | 0.435 | 0.506 | 0.686 | 0.871 | 0.977 | 0.402 | 0.628 | 0.807 | 0.941 | 2.34 |
| iTransformer | 0.140 | **0.343** | **0.416** | **0.493** | **0.672** | 0.836 | 0.967 | **0.390** | **0.610** | 0.782 | 0.922 | 2.36 |
| DLinear | 0.199 | 0.381 | 0.443 | 0.505 | 0.675 | **0.815** | **0.914** | 0.418 | 0.624 | **0.776** | **0.887** | 2.12 |
| Son-değer naif | 0.174 | – | – | – | 0.768 | – | 1.068 | | | | | |

- **[D]** Hata ufuk boyunca tekdüze artıyor (q4/q1 ≈ 2.1–2.4), yani D-monotonluk sağlanıyor. Hata kütlesinin ~%63'ü ufkun ikinci yarısında: PatchTST'de (q3+q4)/Σq = 0.63, iTransformer'da 0.63, DLinear'da 0.61.
- **[D] Modeller ufuk içinde kesişiyor.** DLinear (ayrıştırmalı lineer) 1. adımda en kötü (0.199, PatchTST'nin +%48'i), ama **20. adımdan sonra PatchTST'yi** (96 adımın 58'inde daha iyi), **59. adımdan sonra iTransformer'ı** geçiyor. q4'te DLinear PatchTST'den −%5.7, iTransformer'dan −%3.8 iyi. Uzun ufuk ucunda açık trend dalı olan model avantajlı. H01 mekanizmasının ("q4 düşmeli") yönüyle uyumlu.
- PatchTST kısa adımda en iyi (adım 1 = 0.134). Uzun ufukta en hızlı kötüleşen model (adım 96 = 0.977).

## 3. Bileşen bazında hata: seviye/trend ve mevsimsel/yüksek frekans

Hata e = pred − true. Seviye = pencere-ortalama bias². MA25 = TSLib `series_decomp` (k=25, kenar tekrarı) ile hata trend ve mevsimsel parçalara ayrılıyor; MA doğrusal olduğu için bu, tahmin ve gerçeği ayrı ayrı ayrıştırıp farkını almakla eşdeğer. FFT payları = hata enerjisinin bant dağılımı (96 adım; k=4 ≈ 24 sa).

| | MSE | seviye (bias²) | seviye payı | MA25-trend | trend payı | MA25-mevs. | DC | k1–3 (≥32 sa) | k4 (24 sa) | k5–7 | k≥8 (≤12 sa) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PatchTST | 0.6946 | 0.3227 | 0.465 | **0.4485** | 0.646 | 0.2215 | 0.465 | 0.243 | 0.105 | 0.058 | 0.130 |
| iTransformer | 0.6760 | 0.3084 | 0.456 | 0.4324 | 0.640 | **0.2198** | 0.456 | 0.245 | 0.105 | 0.058 | 0.136 |
| DLinear | 0.6762 | 0.3059 | 0.452 | **0.4258** | 0.630 | 0.2272 | 0.452 | 0.238 | 0.110 | 0.057 | 0.142 |
| Mevs. naif | 0.8266 | 0.3376 | 0.408 | 0.4720 | 0.571 | 0.3321 | 0.408 | 0.200 | 0.153 | 0.047 | 0.191 |

- **[D] Hatanın baskın kısmı düşük frekanslı.** Seviye (DC) %45–47, ≥32 sa bandı %24. Yani hatanın ~%70'i seviye/trend. 24 sa bandı ~%10.5, ≤12 sa yüksek frekans ~%13–14. Temiz pencerelerde de aynı (§6): seviye payı 0.41–0.43, trend payı 0.59–0.61.
- **[D] Modeller bileşenlerde farklı yerde iyi.** DLinear trend hatasında en iyi (PatchTST'ye göre −%5.1). PatchTST trendde en kötü, mevsimselde iTransformer ile başa baş. iTransformer'ın kazancı mevsimsel tarafta.
- **[D] Tahminler aşırı düzgün.** Detrend edilmiş tahmin enerjisinin gerçeğe oranı (k≥8 / k=4 / k1–3): PatchTST 0.39 / **0.68** / 0.04, iTransformer 0.44 / 0.79 / 0.03, DLinear 0.26 / 0.76 / 0.02. PatchTST günlük döngü genliğini en çok küçültüyor (gerçeğin %68'i). Hiçbir model girdi-dışı yavaş trend hareketini (k1–3) tahmin etmiyor (oran ≤0.04).

## 4. Seviye kayması (girdi → hedef)

s = ort(Y) − ort(X), pencere×kanal bazında. Hata biasının s'ye eğimi: −1 = kaymayı hiç izlememek, 0 = tam izlemek.

| |s| beşte biri | sınır | PatchTST | iTransformer | DLinear |
|---|---|---|---|---|
| D1 | 0.00–0.10 | 0.241 | 0.233 | 0.231 |
| D2 | 0.10–0.20 | 0.302 | 0.290 | 0.292 |
| D3 | 0.20–0.33 | 0.407 | 0.392 | 0.394 |
| D4 | 0.33–0.55 | 0.523 | 0.500 | 0.504 |
| D5 | 0.55–3.57 | **2.001** | 1.966 | 1.960 |
| eğim bias~s (tümü / temiz) | | −0.79 / −0.82 | −0.77 / −0.79 | −0.81 / −0.84 |
| corr(bias, −s) | | 0.92 | 0.91 | 0.96 |
| D5'in toplam MSE payı | | 0.576 | 0.582 | 0.580 |

- **[D] Ana zayıflık 1: seviye kayması.** En büyük |s| beşte biri toplam MSE'nin **%58'ini** üretiyor. Üç modelin biası kaymanın ~%80'ini izlemiyor. Bu, ufuk içinde seviyenin nereye gideceğini öngörememe sorunu.
- **[D]** Örnek-içi normalizasyon kullanan (PatchTST, iTransformer `use_norm=1`) ve kullanmayan (TSLib DLinear) modeller arasında eğim farkı yok (−0.77…−0.81). Normalizasyon girdi seviyesini taşıyor ama girdiden hedefe kaymayı öngörmüyor. H04 için yorum: RevIN'in rolü train→val global kaymayı soğurmak. Bu pencere içi kayma onun hedefi değil.

## 5. Kanal bazında hata (alt_grup)

| Kanal | PatchTST | iTransformer | DLinear | Son-değer naif | Pay (PatchTST) |
|---|---|---|---|---|---|
| HUFL | 0.670 | **0.633** | 0.657 | 3.008 | 0.138 |
| HULL | 0.815 | 0.809 | **0.790** | 1.194 | 0.168 |
| MUFL | 0.663 | **0.634** | 0.660 | 3.339 | 0.136 |
| MULL | 0.773 | 0.783 | **0.759** | 1.167 | 0.159 |
| LUFL | 0.958 | **0.932** | 0.940 | 1.244 | **0.197** |
| LULL | 0.871 | 0.835 | **0.824** | 0.836 | 0.179 |
| OT | 0.112 | 0.105 | **0.103** | 0.137 | 0.023 |

- **[D]** En zor kanal LUFL: hatanın %20'si, ayrıca val'de en büyük train→val kayması (+0.58σ, std 1.54σ). LULL'da üç model de son-değer naifi zar zor geçiyor ya da geçemiyor (0.82–0.87 vs 0.84). OT hatanın yalnız %2'si.
- **[D]** Model–kanal deseni bileşen analiziyle tutarlı. iTransformer güçlü günlük döngülü HUFL/MUFL'da en iyi (mevsimsel). DLinear yavaş "useless load" kanallarında (HULL/MULL/LULL) ve OT'de en iyi (trend). PatchTST hiçbir kanalda en iyi değil.

## 6. Örnek bazlı dağılım ve zaman boyunca kayma

| Ay (pencere başlangıcı) | n | PatchTST | iTransformer | DLinear | OT ort (z) | kanal ort (z) |
|---|---|---|---|---|---|---|
| 2017-06 | 120 | 0.301 | 0.295 | 0.299 | 0.32 | −0.19 |
| 2017-07 | 744 | 0.879 | 0.841 | 0.852 | 0.43 | 0.15 |
| 2017-08 | 744 | 0.912 | 0.908 | 0.887 | −0.11 | 0.17 |
| 2017-09 | 720 | 0.445 | 0.435 | 0.451 | −0.42 | −0.52 |
| 2017-10 | 457 | 0.537 | 0.509 | 0.501 | −0.86 | −0.31 |

- Pencere MSE dağılımı ağır kuyruklu: PatchTST medyan 0.494, p90 1.418, max 4.69. En kötü %10 pencere toplam MSE'nin %30–32'si.
- **[D] Dağılım kayması var.** Temmuz–Ağustos MSE'si Eylül'ün ~2 katı. Bu dönemde seviye ve OT trendi değişiyor (OT +0.43σ → −0.86σ).
- **[I] Ana zayıflık 2: donmuş gün pencereleri** (I-dejenere birim). Hedefi bir donmuş 31. güne değen **238 pencere (%8.5)** MSE 1.70–1.77 veriyor (temiz pencerelerde 0.58–0.60). Bu pencereler toplam val MSE'nin **%21–22'sini** taşıyor. PatchTST'nin en kötü 5 penceresinin hepsi 2017-08-28/29, yani hedefleri 31 Ağustos'a değiyor. Donmuş hedef öngörülemez bir düz çizgi. Daha düzgün tahmin eden model (DLinear 1.696) burada ödüllendiriliyor. Bu gürültü hipotez Δ'larını seyreltiyor ve mekanizma okumasını çarpıtabilir. **Öneri:** K4c'de ana metrik değişmez (ön-kayıt), ama "temiz pencere val_mse" ikincil tanı olarak raporlansın. Sözleşme M7 kapsamında; eşik gevşetme değil.

**Temiz pencerelerde sağlamlık (n=2355):**

| | MSE | seviye payı | trend payı | q1 | q4 |
|---|---|---|---|---|---|
| PatchTST | 0.6003 | 0.426 | 0.605 | 0.367 | 0.823 |
| iTransformer | 0.5835 | 0.414 | 0.597 | 0.353 | 0.811 |
| DLinear | 0.5959 | 0.412 | 0.587 | 0.376 | 0.804 |

§2–4 bulguları temiz pencerelerde de geçerli. Artefakt bulguları yaratmıyor, yalnız şişiriyor.

## 7. Model farkları ve tohum varyansı

- Tohum std'leri küçük: PatchTST 0.0015 (n=3), iTransformer 0.0039 (n=2), DLinear 0.0007 (n=2). Tohumlar arası pencere-MSE korelasyonu 0.995–1.000. Tohum-ensemble kazancı: PatchTST −%1.2 (0.6946 → 0.6860), iTransformer −%0.7, DLinear ~0 (H07 için bilgi).
- **[I] Ayırt edilebilirlik.** %1 göreli Δ ≈ 0.007. Bu PatchTST'de ~4.6σ_tohum, iTransformer'da ~1.8σ_tohum (n=2; tahmin kararsız). H02/H04'te n=2 ön-uçuşta iTransformer için %1 altı Δ "ayrım yok" sayılmalı.
- Modeller arası hata korelasyonu 0.96–0.97: aynı pencerelerde yanılıyorlar. Pencere bazında en iyi model payı iTransformer 44%, DLinear 32%, PatchTST 24%. Eşit ağırlıklı 3-model ensemble 0.6630. Pencere-oracle 0.6218 (tavan, uygulanamaz).
- PatchTST − iTransformer pencere-MSE farkı +0.0148, blok-bootstrap (96'lık bloklar, 2000 tekrar) %95 CI [+0.0005, +0.0280]. Sınırda anlamlı: val'de PatchTST iTransformer'dan kötü. PatchTST − DLinear +0.0103 [−0.020, +0.040] ve iTransformer − DLinear −0.0045 [−0.030, +0.025] ayırt edilemiyor.
- **[D] Eğitim süresi (M7).** PatchTST epoch süresi koşumlar arasında 43–295 sn oynuyor (s2021 toplam 2616 sn, s2022 309 sn), aynı konfigürasyonla. Bu makine/GPU yükü kaynaklı; sonuca etkisi yok (val_mse'ler 0.0015 içinde). Süre ikincil metriği bu makinede güvenilmez. DLinear s2022 en iyi epoch'u 10 = tavan, yani hâlâ iyileşiyor olabilir (protokol sınırı; ihlal değil).

## 8. Bileşen takası vekili (H01/H02 için yön göstergesi; eğitim yok)

Çıktı uzayında MA25-trend(DLinear) + MA25-mevsimsel(omurga). Tohum-ortalama tahminler kullanıldı; blok-bootstrap pencere-Δ CI'ı var.

| Omurga | kendi | hibrit | göreli Δ | %95 CI (pencere-Δ) | q4 kendi → hibrit | temiz pencerede |
|---|---|---|---|---|---|---|
| PatchTST | 0.6860 | 0.6664 | **−%2.86** | [−0.051, +0.013] | 0.932 → 0.877 (−%5.9) | 0.6003 → 0.5863 (**−%2.3**) |
| iTransformer | 0.6712 | 0.6665 | −%0.71 | [−0.031, +0.022] | 0.917 → 0.878 | 0.5835 → 0.5852 (**+%0.3**) |

- **[D/I] Bu bir varyant değil, bir yön/tavan göstergesi.** H01'in gerçek düzenlemesi girdi ayrıştırması ve ortak eğitim; bu vekil ise iki bağımsız modelin çıktısını birleştiriyor. Yine de ön-kayıt beklentisiyle (H01: −%0…−2, H02: 0…−%1.5) aynı yönde ve büyüklükte. Literatürün üstünde değil (xPatch T7 −%1.8). CI'lar 0'ı kapsıyor (overlap'li pencereler, etkili n küçük), yani tek başına kanıt değil.

## 9. Zayıflık özeti (ölçülen sayı + hedefleyen aile)

| # | Zayıflık | Ölçüm | Hedefleyebilecek aile/kart |
|---|---|---|---|
| Z1 | Ufuk içi seviye/trend kayması izlenmiyor | Seviye payı %45–47, trend payı %63–65, D5 diliminin MSE payı %58, eğim −0.79 | A6 ayrıştırma (H01/H02, H06); kısmen A7 normalizasyon (H04 mekanizma) |
| Z2 | PatchTST'nin uzun ufuk trend hatası | Trend MSE DLinear'dan +%5.3; adım ≥20'de DLinear'a yeniliyor; q4 0.941 vs 0.887 | **H01** (doğrudan hedef) |
| Z3 | Günlük döngü genliği küçültülüyor (PatchTST) | 24 sa tahmin enerjisi gerçeğin %68'i (iTransformer %79) | A1 patch ızgarası (H03, ör. P=24/S=12); etki payı küçük (24 sa bandı hatanın %10.5'i) |
| Z4 | Donmuş gün pencereleri | %8.5 pencere → %21–22 MSE | Model kartı değil; değerlendirme tanısı (temiz-pencere ikincil metrik) |

## 10. Hipotez önerileri (taslak; karar orkestratör/kullanıcının)

> Not: Görev metninde H02 "patch uzunluğu/stride" diye geçiyor. Ön-kayıtlı kartlarda ise **H02 = iTransformer + MA ayrıştırma**, **H03 = PatchTST patch ızgarası**. Aşağıda kart numaraları dosyalardaki gibi; patch hipotezi H03 başlığı altında.

| Kart | Öneri | Gerekçe (kanıt) |
|---|---|---|
| **H01** PatchTST + MA25 ayrıştırma | **TUT** (tur 1, öncelik 1) | Hata kütlesi trend/seviyede (Z1). PatchTST trendde en zayıf (Z2). DLinear'ın trend dalıyla çıktı-takası tüm pencerelerde −%2.9, temiz pencerelerde −%2.3, q4'te −%5.9. Hepsi kartın beklenti aralığında ve mekanizmanın öngördüğü q4'te. Tohum σ küçük (0.0015), ön-uçuşta %1 ayırt edilebilir. Uyarı: CI 0'ı kapsıyor; kanıt yön gösteriyor, kesin değil. |
| **H02** iTransformer + MA25 ayrıştırma | **İNCELE** (tur 1'de kalsın, beklenti düşük) | iTransformer'ın trend hatası DLinear'a yakın (0.432 vs 0.426). Takası tüm pencerelerde −%0.7, temiz pencerelerde **+%0.3**. Kartın kendi öncülü (p≈0.4, "kazanç H01'den küçük") destekleniyor; muhtemel sonuç "ayrım yok". Omurga × ayrıştırma karşılaştırması için bilgi değeri yüksek ve ucuz (≤1 GPU-sa). n=2'de iTransformer σ 0.0039 olduğundan <%1 Δ ayırt edilemez, sonuç ÖLDÜR (etkisiz) yönüne kayabilir. |
| **H04** iTransformer normalizasyon kapalı | **TUT** (mekanizma kartı olarak) | Ölçülen val dağılım kayması gerçek (val ort −0.30…+0.58σ, std 1.04–1.54σ), yani RevIN'in soğurduğu olgu mevcut. Ancak pencere içi kayma izleme eğimi normalizasyonlu ve normalizasyonsuz (DLinear) modellerde aynı (−0.77…−0.81). Bu yüzden H01/H02 kazancının "ikinci bir kayma düzeltmesi" olup olmadığı bu kart olmadan yorumlanamaz. Beklenen bozulma yönü literatürle uyumlu (PatchTST T11 +%4.1). Bu analiz büyüklük için kanıt sağlamıyor. |
| **H03** PatchTST patch ızgarası | **İNCELE** (tur 2'de kalsın, öncelik düşük) | Yüksek frekans (≤12 sa) hata payı yalnız %13. 24 sa bandı %10.5. Kısa adımda PatchTST zaten en iyi (adım 1 = 0.134). Patch'in hedefleyebileceği hata kütlesi küçük. Tek işaret Z3: PatchTST günlük genliği küçültüyor (%68). P=24/S=12 kolu buna yönelik tek makul kol. SIRALAMA'daki "H03 yukarı çıkar" koşulu (kısa ufukta hata kütlesi) **tetiklenmedi**. |

Kırmızı bayrak: **0** (S-ihlali yok; npz ↔ metrics ↔ ham veri tutarlı). Uyarı bayrakları: 2. (i) Val shuffle sırası: eşleştirilmiş analizde hizalama zorunlu. (ii) Donmuş gün pencereleri: I-dejenere birim; ikincil tanı önerildi.

## Sınırlamalar

- Yalnız ETTh1, H=96. SIRALAMA'nın asıl sorusu olan uzun ufuk (H≥336) davranışı burada ölçülmedi; H=96'da ayrıştırma etkisi literatürde zaten küçük (DLinear T2). Bulgular H≥336'ya genellenmemeli; k3 bitince aynı betik `--ufuk` ile koşulmalı. H≠96 için preds_val yalnız ETTh* veride kaydediliyor (rakip_kos.py:202).
- n küçük: iTransformer ve DLinear 2 tohum. Tohum σ tahminleri kaba.
- Pencereler %99 örtüşüyor (stride 1, H=96). Etkili örnek sayısı 2785'ten çok küçük. CI'lar 96'lık blok-bootstrap ile; blok uzunluğu seçimine duyarlı.
- Bileşen takası (§8) eğitimsiz, çıktı-uzayında bir vekil. Ortak eğitilen ayrıştırmalı modelin sonucunu öngörmez, yalnız yön ve tavan gösterir.
- preds_val float16 (≈1e-3 yuvarlama). MSE'ye etkisi <1e-4.
- Val ve test sıralamaları farklı (§1). Val'de seçilen bir varyantın test'te aynı yönde çıkacağı garanti değil. Bu yalnız replikasyon bağlamında not edildi, karar gerekçesi yapılmadı.
- Tüm analiz val bölünmesinde. test_* değerleri yalnız §1'de bağlam olarak geçti.
