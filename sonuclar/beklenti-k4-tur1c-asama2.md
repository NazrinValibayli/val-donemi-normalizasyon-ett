# Beklenti Kapısı — kuyruk `k4-tur1c` aşama 2 → **GEÇTİ**
*2026-10-26 23:18* · metrik `val_mse` (min) · beklenti: `k4-tur1c.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h01-patchtst-ayr-ma25-etth1-336 | 1 | 1.272 | 1.272 | 2174.8 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | ikincil_aralik | h01-patchtst-ayr-ma25-etth1-336/s2022 egitim_sure_sn=2125 ∈ [5,4500] |
| 🟢 OK | aralik | h01-patchtst-ayr-ma25-etth1-336: ort 1.272 ∈ [1.21717, 1.29404] (H01 kartı: tavan >%5 iyileşme (literatur-cipa §6.8; xPatch T7 PatchTST* −%1.91) · kill: hücre >%1 kötü · YER TUTUCU [0.3,3.0] (ETTh1 val ölçeği akıl sınırı) — scripts/beklenti_ebeveyn_doldur.py k3 ebeveyn ort.'dan doldurur) |
