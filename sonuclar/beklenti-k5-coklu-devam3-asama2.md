# Beklenti Kapısı — kuyruk `k5-coklu-devam3` aşama 2 → **GEÇTİ**
*2026-10-28 23:56* · metrik `val_mse` (min) · beklenti: `k5-coklu-devam3.beklenti.json` · 2 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| itransformer-weather-720-rakip-test | 1 | 0.7152 | 0.7152 | 903.9 |
| h04-itransformer-revin-kapali-weather-720 | 1 | 0.657 | 0.657 | 1384.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | ikincil_aralik | itransformer-weather-720-rakip-test/s2021 egitim_sure_sn=820.4 ∈ [5,5400] |
| 🟢 OK | ikincil_aralik | h04-itransformer-revin-kapali-weather-720/s2021 egitim_sure_sn=1238 ∈ [5,5400] |
| 🟢 OK | min_kosum | 2 başarılı koşum (en az 2) |
