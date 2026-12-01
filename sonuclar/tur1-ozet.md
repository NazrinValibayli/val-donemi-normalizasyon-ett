# K4 Tur 1 — ara özet (2026-10-27 11:50; H01-720 ×3 eksik)

Kaynak: `sonuclar/leaderboard-k4-tur1.md` (val_mse, test KAPALI). Δ = 3-tohum ort. vs aynı-ufuk ebeveyn.

| Kart | 96 | 192 | 336 | 720 | Karar |
|---|---|---|---|---|---|
| H01 PatchTST + MA25 | −%0.4 | −%0.3 | −%0.1 | (bekliyor: k4-tur1g) | etki ≈ 0; tur eşiği %1'in altında |
| H02 iTransformer + MA25 | +%2.1 (n=2) | — | −%0.6 (n=2) | — | ÖLDÜR (ön-uçuş kill) |
| H04 iTransformer norm. kapalı | +%3.9 | — | −%10.2 (n=2, ön-uçuş) | — | REDDEDİLDİ (öngörü ters) → H04b |
| H04b (yeni hücreler) | +%3.9 | −%5.8 | −%8.2 (s2023) / −%9.6 (3 tohum) | **−%16.3** | DOĞRULANDI (ETTh1, val) |

## Dikkat çeken: val sıralaması ≠ test sıralaması
- Val'de normalizasyonsuz DLinear 192/336/720'de TÜM modellerden iyi (720: 1.268; H04b 1.304; ebeveynler ≈1.56).
- K3 test'te ise PatchTST 192/336'da en iyi, DLinear/iTransformer 720'de yakın (0.514 / 0.510 / 0.520).
- Yorum: ETTh1 val dönemi (train sonrası 4 ay) güçlü seviye kayması içeriyor (K3.5: en büyük kayma beşte biri MSE'nin %58'i).
  Normalizasyonsuz modeller bu dönemde avantajlı; bu avantajın test'e taşınıp taşınmadığı K5'te (test açılışı) ölçülecek.
  Risk: val'e göre seçim normalizasyonsuz varyantları kayırabilir → K5 test açılışında H04b varyantı da açılmalı
  (seçim değil, analiz bulgusu olarak).

## Tur 2 adayları (bütçe K4 tavanı ≈ 8 GPU-saat; PatchTST koşumu ~35–45 dk, iTransformer ~3–8 dk)
1. **H05 — PatchTST'de RevIN kapalı** (H04b mekanizmasının ikinci mimaride tekrarı; ön-kayıtlı ufka-bağlı beklenti). 12 koşum ≈ 7–9 GPU-saat → yalnız 96 + 720 × 3 tohum (6 koşum ≈ 4 saat).
2. **H06 — iTransformer'da yalnız ortalama çıkarma, std ölçekleme yok** veya ufka bağlı karma (ucuz: 8 koşum ≈ 40 dk).
3. H03 (patch uzunluğu) — K3.5 "İNCELE"; H01'in ≈0 etkisi sonrası öncelik düşük.

Durma kuralı (2 ardışık tur Δ < %1 → K5): Tur 1'de varyant-seçim kartlarının (H01/H02) en iyi Δ'sı < %1; H04b bir analiz kartı.
Tur 2 de < %1 kalırsa K5'e geçilir.
