# Replikasyon Kapısı — YEŞİL
*2026-10-25 23:06* · metrik `test_mse` (düşük iyi)

| | değer |
|---|---|
| Literatür değeri/aralığı | 0.386 – 0.397 |
| Kaynak | Wu et al. ICLR 2023 TimesNet Tablo 13 / Liu et al. 2024 Tablo 10 (0.386); Wang et al. ICLR 2024 TimeMixer Tablo 13 (0.397) |
| Tolerans (mutlak) | ±0.01 → kabul aralığı [0.376, 0.407] |
| Bizim baseline (dlinear-etth1-96-rakip-test) | **0.3972 ± 0.00258** (n=3 seed: 2021, 2022, 2023) |
| Seed değerleri | 0.4002, 0.3957, 0.3957 |

**Karar:** YEŞİL — Baseline literatür aralığını tolerans içinde tekrarlıyor. Manipülasyon fazı açılabilir.

Bu tablo makalenin Deneysel Kurulum bölümüne "baseline replikasyonu" olarak girer
(literatür değeri `kaynak: literatur` etiketiyle evidence.json'a alınır).
