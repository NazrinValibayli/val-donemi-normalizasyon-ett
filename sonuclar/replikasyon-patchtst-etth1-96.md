# Replikasyon Kapısı — YEŞİL
*2026-10-25 21:56* · metrik `test_mse` (düşük iyi)

| | değer |
|---|---|
| Literatür değeri/aralığı | 0.393 – 0.414 |
| Kaynak | PatchTST L=96: Liu et al. ICLR 2024 Tablo 10 (0.414); Stitsyuk&Choi AAAI 2025 xPatch Tablo 7 (0.393); Nie et al. ICLR 2023 Tablo 9 L=96 (0.393) |
| Tolerans (mutlak) | ±0.015 → kabul aralığı [0.378, 0.429] |
| Bizim baseline (patchtst-etth1-96-rakip-test) | **0.3845 ± 0.00579** (n=3 seed: 2021, 2022, 2023) |
| Seed değerleri | 0.3783, 0.3857, 0.3897 |

**Karar:** YEŞİL — Baseline literatür aralığını tolerans içinde tekrarlıyor. Manipülasyon fazı açılabilir.

Bu tablo makalenin Deneysel Kurulum bölümüne "baseline replikasyonu" olarak girer
(literatür değeri `kaynak: literatur` etiketiyle evidence.json'a alınır).
