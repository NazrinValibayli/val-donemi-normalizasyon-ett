# Ayrıştırma ve Normalizasyon Uzun-Ufuk Tahminini Ne Zaman Güçlendirir? PatchTST/iTransformer Üzerine Bir İnceleme

[![Kod lisansı: MIT](https://img.shields.io/badge/kod-MIT-blue.svg)](LICENSE)
[![Kayıt lisansı: CC BY 4.0](https://img.shields.io/badge/kay%C4%B1tlar-CC%20BY%204.0-lightgrey.svg)](#lisans)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](ortam/README.md)
[![PyTorch 2.0.1 / TSLib](https://img.shields.io/badge/PyTorch-2.0.1%20%7C%20TSLib-0f766e.svg)](ortam/KURULUM.md)

Aşağıdaki çalışmanın eksiksiz deney kodu, bileşen varyantları, ön-kayıtlı hipotez kartları, deney kuyrukları, koşum kayıtları ve analiz çıktıları:

> **Ayrıştırma ve Normalizasyon Uzun-Ufuk Tahminini Ne Zaman Güçlendirir? PatchTST/iTransformer Üzerine Bir İnceleme**  
> **Yazar:** Nazrin VALIBAYLI (`250801904@ostimteknik.edu.tr`) · **Danışman:** İlker YONCACI — OSTİM Teknik Üniversitesi, Ankara, Türkiye

![iTransformer'da normalizasyonu kaldırmanın doğrulama ve test MSE'sine göreli etkisi](gorseller/sekil3_val_test_uyum.png)

*Makalenin 3. Şekli. iTransformer'da örnek-içi normalizasyonun kaldırılmasının (normsuz model) 5 veri seti ve 2 ufuktaki (H = 96, 720) doğrulama ve test Δ MSE [%] etkisi (3 tohum ort. ± std). Kırmızı gölgeli bölge doğrulamada iyileşip testte kötüleşen hücreleri (ETTh1-720 ve ETTm1-720) gösterir.*

---

## Çalışmanın özeti

Örnek-içi normalizasyon ve hareketli ortalama (MA) ayrıştırması uzun-ufuk Transformer modellerinin standart bileşenleridir; ancak hangi koşulda yarar sağladıkları çoğu kez tek bir sabit doğrulama dilimine bakılarak belirlenir. Bu çalışmada **ETTh1, ETTh2, ETTm1, ETTm2 ve Weather** veri setleri üzerinde ($L = 96$, 3 tohum, 129 tam koşum), iTransformer'dan normalizasyonu kaldıran ve PatchTST/iTransformer'a MA(25) ayrıştırma ekleyen tek-değişkenli manipülasyonları ön-kayıtlı, test-kilitli bir döngüde inceledik:

- **Normalizasyon 5 veri setinin 4'ünde test hatasını korur.** iTransformer'da örnek-içi normalizasyon kaldırıldığında, dört ETT veri setinin **8/8 hücresinde** test MSE'si **+%4.2 ile +%186.6** arasında artar (ETTh2-720: +%169.4, ETTm2-720: +%186.6). Gerekmediği tek veri seti **Weather**'dır: normsuz model testte *H* = 96'da **−%4.1** daha düşük hata verir (*p* = 0.029), *H* = 720'de fark anlamlı değildir (−%1.6, *p* = 0.488).
- **Doğrulama dilimi ters işaret verebilir.** Normalizasyonu kaldırmak ETTh1-720'de doğrulama MSE'sini **%16.3 düşürürken** test MSE'sini **%12.1 artırır** (aynı terslenme ETTm1-720'de de görülür: doğrulama −%8.2 → test +%11.0). Yalnız doğrulamaya bakan bir karar test hatasını artıran modeli seçerdi.
- **Model eğitmeden kayma oranı (ρ = K / M).** Yalnız veriden hesaplanan kayma oranının sırası, normsuz modelin göreli farkıyla *H* = 720'de doğrulamada **10/10** (τ = 1.00), testte **9/10** (τ = 0.80) çiftte uyumludur. *H* = 96'da uyum zayıflar (test 7/10); dolayısıyla ρ kesin bir eşik değil, uzun ufukta güçlü bir denetim sıralayıcısıdır.
- **MA(25) ayrıştırma kazancı temiz pencerede ve testte kaybolur.** PatchTST + MA(25)'in ETTh1-720 doğrulama kazancı (**−%1.80**, *p* = 0.022), ETTh1 doğrulamasındaki donmuş-veri günleri (48 saatlik birebir sensör tekrarı) dışlanıp 578 temiz pencerede yeniden hesaplandığında **−%0.05**'e (*p* = 0.87) iner ve kilitli testte gözlenmez (**+%1.02**, *p* = 0.482). iTransformer + MA(25) (H02) ise *H* = 96'da +%2.11 kötüleşerek ön deneyde elenmiştir.

---

## Problemin ve bulguların görsel kanıtları

### ETTh1 bölmeleri ve dönemler arası seviye hareketi

![ETTh1 bölmeleri ve seviye hareketi](gorseller/sekil1_etth1_bolme.png)

*TSLib 12/4/4 ay bölmelerinde eğitim ölçekli günlük ortalama seviye (OT hedef kanalı ve 7 kanal ortalaması). Doğrulama dönemi eğitim ortalamasından ortalama 0.27 std uzakta ama daha oynaktır (bölüm içi std 1.14×); test dönemi ise 0.43 std kaymalı ama daha sakindir (0.78×).*

### Model eğitmeden kayma oranı (ρ) ile normsuz model farkı (*H* = 720)

![Kayma oranı ve normsuz model farkı](gorseller/sekil4_kayma_orani.png)

*(a) Model eğitmeden yalnız veriden hesaplanan kayma oranı ρ = E[(m_y − m_x)²] / E[m_y²] (H = 720): tüm veri setlerinde doğrulama ρ'su testin 1.5×–12.9× katıdır (ETTh1: 1.875 vs 0.145). (b) Normalizasyonsuz iTransformer göreli MSE farkı (Δ): doğrulama sırası 10/10, test sırası 9/10 çiftte ρ sırasıyla uyumludur.*

### MA(25) ayrıştırma: tüm doğrulama, temiz pencereler ve kilitli test

![MA(25) ayrıştırma ablasyonu](gorseller/sekil2_ayristirma_etki.png)

*ETTh1'de MA(25) ayrıştırmanın ebeveyne göre göreli MSE farkı (negatif = iyileşme). PatchTST'deki tek anlamlı doğrulama hücresi (H = 720, −%1.80, 3/3) temiz pencerelerde sıfırlanır (−%0.05, yeşil üçgen) ve testte tekrarlanmaz (+%1.02, siyah elmas).*

### Nitel tahmin penceresi (ETTh1, *H* = 720, tohum 2021)

![Nitel tahmin penceresi](gorseller/sekil5_nitel_pencere.png)

*Medyan-temsili bir ETTh1 doğrulama penceresinde OT kanalı tahminleri. Normalizasyonsuz iTransformer tahmini eğitim ortalamasına doğru kayarak bu pencerede OT hatasını azaltır (0.200 vs 0.304), ancak yedi kanal ortalamasında ebeveynin gerisinde kalır (1.250 vs 1.100).*

---

## Ana bulgular

### iTransformer normalizasyon ablasyonu: doğrulama ve test (Tablo 3)

3 tohum (2021–2023) ort. ± std; Δ = (normsuz / ebeveyn) − 1 (negatif = normsuz daha iyi).

| Veri | *H* | Doğrulama Δ [%] | Doğr. *p* | Test Δ [%] | Test *p* | İşaret Uyumu |
|---|---:|---:|---:|---:|---:|:---:|
| ETTh1<sup>‡</sup> | 96 | +3.9 (0/3) | 0.002 | +4.2 (0/3) | 0.001 | Uyumlu |
| **ETTh1<sup>‡</sup>** | **720** | **−16.3 (3/3)** | **0.002** | **+12.1 (0/3)** | **0.044** | **Ters!** |
| ETTh2 | 96 | +30.9 (0/3) | 0.032 | +77.7 (0/3) | 0.039 | Uyumlu |
| ETTh2 | 720 | +19.5 (0/3) | <0.001 | **+169.4 (0/3)** | <0.001 | Uyumlu |
| ETTm1 | 96 | +25.9 (0/3) | 0.002 | +11.6 (0/3) | 0.009 | Uyumlu |
| **ETTm1** | **720** | **−8.2 (3/3)** | **0.004** | **+11.0 (0/3)** | **0.002** | **Ters!** |
| ETTm2 | 96 | +5.3 (0/3) | 0.191 | +25.1 (0/3) | 0.082 | Uyumlu |
| ETTm2 | 720 | +65.1 (0/3) | 0.012 | **+186.6 (0/3)** | 0.009 | Uyumlu |
| **Weather** | **96** | **−7.1 (3/3)** | **0.005** | **−4.1 (3/3)** | **0.029** | Uyumlu |
| Weather | 720 | −9.4 (3/3) | 0.005 | −1.6 (2/3) | 0.488 | Uyumlu (anlamsız) |

<sup>‡</sup> ETTh1: hipotezi doğuran keşifsel hücreler.

### Ayrıştırma ablasyonu ve temiz-pencere denetimi (ETTh1, Tablo 2)

| Model &amp; Kart | Bölüm | *H* | Ebeveyn MSE | +MA(25) MSE | Δ [%] (İyileşen) | *p* |
|---|---|---:|---:|---:|---:|---:|
| PatchTST (H01) | Doğrulama | 96 | 0.695 ± 0.002 | 0.692 ± 0.003 | −0.38 (2/3) | 0.276 |
| PatchTST (H01) | Doğrulama | 192 | 0.989 ± 0.001 | 0.987 ± 0.004 | −0.26 (2/3) | 0.468 |
| PatchTST (H01) | Doğrulama | 336 | 1.278 ± 0.008 | 1.276 ± 0.003 | −0.11 (2/3) | 0.800 |
| **PatchTST (H01)** | **Doğrulama** | **720** | **1.564 ± 0.008** | **1.536 ± 0.002** | **−1.80 (3/3)** | **0.022** |
| PatchTST (H01) | Temiz Pencereler (578) | 720 | — | — | **−0.05 (1/3)** | 0.87 |
| **PatchTST (H01)** | **Kilitli Test** | **720** | **0.520 ± 0.004** | **0.525 ± 0.008** | **+1.02 (1/3)** | **0.482** |
| iTransformer (H02) | Doğrulama (ön deney, *n*=2) | 96 | 0.676 ± 0.004 | 0.690 ± 0.001 | +2.11 (0/2) | — (Elendi) |

---

## Depo yapısı

| Klasör | İçerik |
|---|---|
| [`scripts/`](scripts/) | Deney koşucusu (`rakip_kos.py`), kayma oranı hesabı (`kayma_istatistik.py`), K3.5 tahlil ve K5 özet betikleri, protokol dosyası (`protokol.json`) |
| [`varyantlar/`](varyantlar/) | Tek-değişkenli bileşen uygulamaları: `revin_kapali.py` (normalizasyonsuz iTransformer alt sınıfı), `ayristirma.py` (MA(25) sarmalayıcısı) ve şekil doğrulama testi |
| [`on_kayit/`](on_kayit/) | Koşumlardan önce yazılmış ön-kayıtlı hipotez kartları (`H01.md`–`H07.md`, `H04b.md`, `H04c.md`) ve karar sıralaması |
| [`kuyruklar/`](kuyruklar/) | Her deney aşamasının tam komut kuyruğu (`.jsonl`) ve koşum öncesi beklenti dosyaları |
| [`sonuclar/`](sonuclar/) | Replikasyon raporları, tur özetleri, beklenti kontrolleri, kayma istatistikleri (`kayma-val-test.csv`) ve liderlik tabloları |
| [`kosumlar/`](kosumlar/) | 129 tam deney koşumunun hafif JSON yapılandırma ve metrik kayıtları arşivi (`kosum_kayitlari.zip`, 579 JSON; model ağırlıkları `.pth` içermez) |
| [`veri/`](veri/) | Veri seti manifestosu ve indirme kaynakları (`data_manifest.md`; ham CSV'ler paylaşılmaz) |
| [`ortam/`](ortam/) | Sabitlenmiş Python/PyTorch bağımlılıkları (`requirements.lock`), donanım profili ve kurulum kılavuzu |
| [`gorseller/`](gorseller/) | Bu README'de kullanılan 5 yüksek çözünürlüklü Türkçe bulgu grafiği |

Her klasörün içinde kısa bir Türkçe açıklama (`README.md`) bulunur.

---

## Kurulum

Windows üzerinde Python 3.11, PyTorch 2.0.1 ve NVIDIA GeForce MX330 (2 GB) ile test edilmiştir. Ayrıntılı kurulum için [`ortam/KURULUM.md`](ortam/KURULUM.md) dosyasına bakın.

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements-lock.txt
```

TSLib temel kod tabanı (sabitlenmiş commit `4e938a1767106324dd753b2a44832bf870a0252e`) ayrı olarak indirilir:

```bash
git clone https://github.com/thuml/Time-Series-Library.git rakip/tslib
cd rakip/tslib && git checkout 4e938a1767106324dd753b2a44832bf870a0252e
```

---

## Deneylerin yeniden üretilmesi

```bash
# 1. Varyant şekil ve ağırlık özdeşliği birim testi (GPU gerektirmez)
python varyantlar/_kontrol/sekil_kontrol.py

# 2. Tek bir deney koşumu (ebeveyn veya varyant)
python scripts/rakip_kos.py --help

# 3. Model eğitmeden kayma oranı (rho) istatistiklerinin hesabı
python scripts/kayma_istatistik.py

# 4. Çok veri setli özet ve doğrulama-test karşılaştırma tabloları
python scripts/k5_ozet.py
```

Tüm deneylerin birebir komutları ve tohumları [`kuyruklar/`](kuyruklar/) klasöründeki `.jsonl` dosyalarında kayıtlıdır.

---

## Deney kanıtları

| Kanıt Öğesi | Konum |
|---|---|
| Ön-kayıtlı hipotez kartları (H01–H07, H04b, H04c) | `on_kayit/` |
| Replikasyon kapısı raporları (PatchTST, DLinear, iTransformer) | `sonuclar/replikasyon-*.md` |
| Beklenti ihlali ve karar zinciri (H04 → H04b → H04c) | `sonuclar/beklenti-ihlali-k4-tur1.md`, `sonuclar/karar.md` |
| Kayma oranı tablosu (doğrulama ve test) | `sonuclar/kayma-val-test.csv`, `sonuclar/kayma-b2.md` |
| Her koşumun JSON metrik kayıtları (129 tam koşum, 579 JSON) | `kosumlar/kosum_kayitlari.zip` |

---

## Veri seti

Deneylerde kamuya açık **ETT** (ETTh1, ETTh2, ETTm1, ETTm2; <https://github.com/zhouhaoyi/ETDataset>) ve **Weather** (<https://www.bgc-jena.mpg.de/wetter/>) veri setleri kullanılmıştır. Ham CSV dosyaları depoya eklenmemiştir; dosya yolları, satır sayıları ve sağlama toplamları [`veri/data_manifest.md`](veri/data_manifest.md) dosyasında belgelenmiştir.

---

## Lisans

- **Kod (`scripts/`, `varyantlar/`):** MIT Lisansı (bkz. [`LICENSE`](LICENSE)).
- **Deney kayıtları, ön-kayıtlar, grafikler ve dokümantasyon:** Creative Commons Attribution 4.0 International (CC BY 4.0).

---

## Atıf

Makale değerlendirme aşamasındadır; yayınlandığında eksiksiz BibTeX künyesi buraya eklenecektir.
