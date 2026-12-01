# Beklenti İhlali — k4-tur1 ön-uçuş (aşama 2) · 2026-10-26

Kapı: `sonuclar/beklenti-k4-tur1-devam2-asama2.md` → rc=2 (İHLAL). Metrik `val_mse` (validation; test kapalı).
Not: kuyruk aşama 2'nin son satırı (h01-336 s2022) bellek baskısıyla iki kez öldürüldüğü için kapı elle koşuldu.

## İhlal 1 — H02 (iTransformer + MA25 ayrıştırma), H=96

| Hücre | Ebeveyn (2 tohum) | Varyant | Δ |
|---|---|---|---|
| H=96 | 0.67597 | 0.6902 (0.6897, 0.6907) | **+%2.1** (kapı üst 1.01× = 0.68273) |
| H=336 | 1.27456 | 1.2670 (1.2704, 1.2636) | −%0.6 |

Hata hipotezleri: (a) kurulum — `varyantlar/ayristirma.py` H01'de PatchTST ile aynı kod yolunda ebeveyne yakın sonuç
veriyor (H=96 Δ −%0.3), şekil denetimi geçti → olası değil; (b) tohum — iki tohum aynı yönde → değil.
**Karar: H02 DUR** (kartın ön-uçuş kill kuralı: H96 2-tohum ort. > 1.01 × ebeveyn). Tam aşama koşulmaz.
H=336'daki küçük kazanç keşifsel not olarak kalır (ön-kayıtlı iddia değildir).

## İhlal 2 — H04 (iTransformer, örnek-içi normalizasyon kapalı), H=336

| Hücre | Ebeveyn | Varyant | Δ | q1 Δ | q4 Δ |
|---|---|---|---|---|---|
| H=96 | 0.67597 | 0.7021 (0.7011, 0.7032) | +%3.9 (beklenen aralıkta) | +%22…+25 | −%4…−5 |
| H=336 | 1.27456 | **1.1450** (1.1513, 1.1389) | **−%10.2** (beklenen: kötüleşme) | — | — |

H04 kartı "ebeveynden iyi → İNCELE: normalizasyon gerçekten kalktı mı? çıktı ölçeği?" diyor. İnceleme:
1. **Kod:** `varyantlar/revin_kapali.py` yalnız `forecast` override eder; TSLib `models/iTransformer.py:52–55` (çıkar)
   ve `65–66` (geri ekle) satırları yok, embedding/encoder/projection aynı → normalizasyon gerçekten kalkmış. ✔
2. **Çıktı ölçeği:** iki model de aynı global StandardScaler (yalnız train'e fit) ölçeğinde tahmin üretir, metrik aynı
   `rakip_kos.py` yolunda hesaplanır → ölçek farkı yok. ✔
3. **Sızıntı:** normalizasyonu kaldırmak hedef bilgisine yol açmaz; val pencereleri değişmedi. ✔
4. **Tohum/şans:** iki tohum −%10.0 / −%10.3 → tutarlı. ✔
5. **Dış tutarlılık:** normalizasyonsuz DLinear val_mse 336'da 1.123 (iTransformer ebeveyn 1.276) → normalizasyonsuz
   modellerin bu val döneminde uzun ufukta iyi olması bağımsız olarak da görülüyor. ✔

**Sonuç:** kurulum hatası bulunmadı; gözlem gerçek görünüyor. Ufka bağlı bir etki (kısa ufukta zarar, uzun ufukta
kazanç). **Karar:** H04 kartı değiştirilmez; gözlem yeni kart **H04b**'yi doğurdu (`hipotezler/H04b.md`, ön-kayıt
2026-10-26 18:20), doğrulayıcı kanıt yalnız yeni hücrelerden (H=192, H=720, s2023; K5'te diğer veri setleri).
Makalede: ihlal ve kartın yeniden yazımı şeffaf beyan edilir (sonradan uydurulmuş hipotez riski).

## H01 (PatchTST + MA25) — ön-uçuş eksik
H=96 2 tohum: 0.6919 vs 0.6938 (Δ −%0.3, kapı içi). H=336: yalnız s2021 (1.2782 vs 1.2852, −%0.5); s2022 iki kez
bellek baskısıyla öldürüldü → `k4-tur1b` aşama 2'de tamamlanır, H01 tam aşaması aşama 3'te.
