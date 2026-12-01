# Replikasyon Kapısı — YEŞİL
*2026-10-25 23:12* · metrik `test_mse` (düşük iyi)

| | değer |
|---|---|
| Literatür değeri/aralığı | 0.386 – 0.386 |
| Kaynak | Liu et al. ICLR 2024 (iTransformer) Tablo 10, L=96, H=96, ETTh1; arXiv:2310.06625 |
| Tolerans (mutlak) | ±0.01 → kabul aralığı [0.376, 0.396] |
| Bizim baseline (itransformer-etth1-96-rakip-test) | **0.3864 ± 0.000756** (n=3 seed: 2021, 2022, 2023) |
| Seed değerleri | 0.3856, 0.3866, 0.3871 |

**Karar:** YEŞİL — Baseline literatür aralığını tolerans içinde tekrarlıyor. Manipülasyon fazı açılabilir.

Bu tablo makalenin Deneysel Kurulum bölümüne "baseline replikasyonu" olarak girer
(literatür değeri `kaynak: literatur` etiketiyle evidence.json'a alınır).
