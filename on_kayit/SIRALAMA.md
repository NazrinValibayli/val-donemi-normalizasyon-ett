# Hipotez Sıralaması — K4 (ön-kayıt 2026-10-25 18:40)

Hata analizi (K3.5) henüz yok (k3-etth1 koşuyor); sıralama literatür çıpası + maliyetle yapıldı. K3.5 hata
kütlesini uzun ufukta (H≥336) gösterirse ayrıştırma kartları (trend sapması) önceliğini korur; kısa ufukta
gösterirse H03 (patch) yukarı çıkar — bu durumda SIRALAMA yeni tarihle güncellenir, kartlar değişmez.

Öncelik = beklenen kazanç × başarı olasılığı / maliyet (GPU-saat, tam aşama dahil üst sınır).

| Sıra | Kart | Aile | Beklenen (val_mse göreli) | p(başarı) | Maliyet (GPU-sa) | Skor | Tur |
|---|---|---|---|---|---|---|---|
| 1 | H01 PatchTST + MA ayrıştırma | A6 | −%0…−2 (orta −1.0) | 0.55 | 2.6 | 0.21 | 1 |
| 2 | H02 iTransformer + MA ayrıştırma | A6 | 0…−%1.5 (orta −0.7) | 0.40 | 1.0 | 0.28 | 1 |
| 3 | H04 iTransformer normalizasyon kapalı | A7 (mekanizma ablasyonu) | +%3…+15 (kötüleşme beklenir) | — (bilgi değeri) | 1.0 | — | 1 |
| 4 | H05 iTransformer MAE kaybı | A5 | MSE ±%1, MAE −%1…−3 | 0.50 (MAE) | 1.0 | MSE ~0 | 2 |
| 5 | H03 PatchTST patch ızgarası | A1 | 0…−%1.5 | 0.35 | 4.4 | 0.06 | 2 |
| 6 | H06 DFT ayrıştırma (koşullu) | A6 | 0…−%2 | 0.35 (H01/H02 TUT ise) | 1.0–2.6 | 0.1–0.3 | 3 |
| 7 | H07 tohum ensemble | A9 | −%0.3…−1 | 0.6 | 0.8–2.4 | son itme | 5+ |

**Neden bu sıra:** Makalenin katkısı "ayrıştırma × omurga" sorusudur (konu başlığı) → H01/H02 ilk tur. H02 skoru
yüksek ama başarı olasılığı düşük; H01 en iyi çıpalı (xPatch T7). H04 kazanç kartı değil, H01/H02'nin yorumunu
(ayrıştırma kazancı = ikinci bir kayma düzeltmesi mi?) mümkün kılan ucuz kontrol → tur 1'e eklendi. H03 en pahalı
(3 kol) ve literatür "P'nin etkisi küçük" diyor → tur 2. H06 H01/H02 sonucuna koşullu. H07 katkı değil, tablo
kapatıcı (A9).

**Tur planı ve bütçe (toplam 20 GPU-sa; K3 ETTh1 ~3 sa, K3 ETTh2 ~3 sa, K5 5-veri doğrulaması için ≥6 sa ayrılır → K4 tavanı ≈ 8 GPU-sa):**
- Tur 1 (`k4-tur1`): H01, H02, H04 — ön-uçuş ≈ 1.4 sa, tamamı geçerse +2.9 sa → ≤ 4.3 GPU-sa.
- Tur 2 (`k4-tur2`): H05 + H03 — ≤ 5.4 GPU-sa; K4 tavanını aşacaksa H03 ön-uçuşu tek tohuma DEĞİL, 2 kola (8/4, 24/12) indirilir (yeni kart H03b ile).
- Tur 3: H06 (koşullu). Tur 4: birleşim kartı (yalnız iki ayrı aile TUT almışsa, örn. H01 × H03). Tur 5+: H07 / ETTh2 doğrulaması.
- Durma kuralı (kullanıcı): ardışık 2 tur ortalama MSE Δ < %1 → K5.

Kullanıcı onayı gerektiren kart: **yok** (hiçbiri split/metrik/veri seti değiştirmiyor).

## Güncelleme 2026-10-27 16:40 (kartlar değişmedi; yalnız tur planı)
- **Bütçe durumu:** K3 8.72 + K4 8.53 = **17.2 GPU-sa / 20** (K4'ün 1.9 sa'i bellek kesintileriyle kaybedildi). H01-720 ×3 (k4-tur1h, ~2.5 sa) bitince ≈ 19.7 sa.
- **Tur 1 sonucu:** H01 ≈ 0 (−%0.4…+%0.0), H02 ÖLDÜR, H04 REDDEDİLDİ → H04b DOĞRULANDI (720: −%16.3). Varyant-seçim kartlarında en iyi Δ < %1.
- **H06 düşer:** koşulu (H01/H02 TUT) sağlanmadı.
- **Tur 2 (öneri, bütçeye bağlı):** H05 (iTransformer MAE kaybı, ≤1.0 GPU-sa) ve yeni kart **H08 — PatchTST RevIN kapalı** (H04b mekanizmasının ikinci omurgada tekrarı, 96+720 × 3 tohum ≈ 4 GPU-sa). H03 (4.4 GPU-sa, p=0.35) ertelenir.
- **Karar noktası:** 20 GPU-sa tavanı içinde Tur 2 ve K5 çok-veri doğrulaması birlikte sığmaz. Öneri: Tur 2'yi atla, K5'i yalın koş
  (ETTh2/ETTm1/ETTm2/Weather × H∈{96,720} × {iTransformer, iTransformer-normsuz, DLinear} × 3 tohum + mevcut ETTh1 test açılışı) ≈ 4–6 GPU-sa → tavan ~3–6 sa aşılır; KULLANICI ONAYI gerekir (bütçe kullanıcı kararıdır).
