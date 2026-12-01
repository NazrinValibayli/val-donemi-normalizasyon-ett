# Beklenti Kapısı — kuyruk `k4-tur1` aşama 1 → **GEÇTİ**
*2026-10-26 12:56* · metrik `val_mse` (min) · beklenti: `k4-tur1.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h01-patchtst-ayr-ma25-etth1-96-duman | 1 | 0.7783 | 0.7783 | 134.6 |
| h02-itransformer-ayr-ma25-etth1-96-duman | 1 | 0.8324 | 0.8324 | 22.1 |
| h04-itransformer-revin-kapali-etth1-96-duman | 1 | 1.033 | 1.033 | 19.5 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | h01-patchtst-ayr-ma25-etth1-96-duman: ort 0.7783 ∈ [0.3, 5.0] (ETTh1 val normalize ölçek; 50 batch sonrası kaba akıl sınırı (k3 duman ölçeği)) |
| 🟢 OK | aralik | h02-itransformer-ayr-ma25-etth1-96-duman: ort 0.8324 ∈ [0.3, 5.0] (ETTh1 val normalize ölçek; 50 batch sonrası kaba akıl sınırı (k3 duman ölçeği)) |
| 🟢 OK | aralik | h04-itransformer-revin-kapali-etth1-96-duman: ort 1.033 ∈ [0.3, 5.0] (ETTh1 val normalize ölçek; 50 batch sonrası kaba akıl sınırı (k3 duman ölçeği)) |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
