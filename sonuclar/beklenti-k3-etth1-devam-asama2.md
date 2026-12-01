# Beklenti Kapısı — kuyruk `k3-etth1-devam` aşama 2 → **GEÇTİ**
*2026-10-25 21:31* · metrik `test_mse` (min) · beklenti: `k3-etth1-devam.beklenti.json` · 5 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| patchtst-etth1-96-rakip-test | 1 | 0.3857 | 0.3857 | 370.3 |
| itransformer-etth1-96-rakip-test | 2 | 0.3861 | 0.3856, 0.3866 | 93.2 |
| dlinear-etth1-96-rakip-test | 2 | 0.3979 | 0.4002, 0.3957 | 31.1 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | itransformer-etth1-96-rakip-test: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | dlinear-etth1-96-rakip-test: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | aralik | patchtst-etth1-96-rakip-test: ort 0.3857 ∈ [0.363, 0.444] (notlar/literatur-cipa.md §5: PatchTST L=96 0.393–0.414 ±2×0.015) |
| 🟢 OK | aralik | itransformer-etth1-96-rakip-test: ort 0.3861 ∈ [0.366, 0.406] (notlar/literatur-cipa.md §5: iTransformer T10 0.386 ±2×0.010) |
| 🟢 OK | aralik | dlinear-etth1-96-rakip-test: ort 0.3979 ∈ [0.366, 0.417] (notlar/literatur-cipa.md §5: DLinear 0.386–0.397 ±2×0.010) |
| 🟢 OK | ikincil_aralik | patchtst-etth1-96-rakip-test/s2022 egitim_sure_sn=308.9 ∈ [5,3600] |
| 🟢 OK | ikincil_aralik | itransformer-etth1-96-rakip-test/s2021 egitim_sure_sn=77.2 ∈ [5,3600] |
| 🟢 OK | ikincil_aralik | itransformer-etth1-96-rakip-test/s2022 egitim_sure_sn=70.2 ∈ [5,3600] |
| 🟢 OK | ikincil_aralik | dlinear-etth1-96-rakip-test/s2021 egitim_sure_sn=18.4 ∈ [5,3600] |
| 🟢 OK | ikincil_aralik | dlinear-etth1-96-rakip-test/s2022 egitim_sure_sn=19.1 ∈ [5,3600] |
