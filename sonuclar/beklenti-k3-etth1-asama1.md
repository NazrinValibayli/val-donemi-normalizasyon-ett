# Beklenti Kapısı — kuyruk `k3-etth1` aşama 1 → **GEÇTİ**
*2026-10-25 18:38* · metrik `test_mse` (min) · beklenti: `k3-etth1.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| patchtst-etth1-96-duman-test | 1 | 0.4066 | 0.4066 | 250.4 |
| itransformer-etth1-96-duman-test | 1 | 0.3996 | 0.3996 | 41.7 |
| dlinear-etth1-96-duman-test | 1 | 0.4356 | 0.4356 | 18.0 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | patchtst-etth1-96-duman-test: ort 0.4066 ∈ [0.2, 1.2] (ETTh1 normalize ölçek; 1 epoch sonrası literatür ~0.38–0.45, şans/naif üstü sınır gevşek) |
| 🟢 OK | aralik | itransformer-etth1-96-duman-test: ort 0.3996 ∈ [0.2, 1.2] (ETTh1 normalize ölçek; 1 epoch sonrası literatür ~0.38–0.45, şans/naif üstü sınır gevşek) |
| 🟢 OK | aralik | dlinear-etth1-96-duman-test: ort 0.4356 ∈ [0.2, 1.2] (ETTh1 normalize ölçek; 1 epoch sonrası literatür ~0.38–0.45, şans/naif üstü sınır gevşek) |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
