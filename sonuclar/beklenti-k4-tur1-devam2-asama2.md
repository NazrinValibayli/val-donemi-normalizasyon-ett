# Beklenti Kapısı — kuyruk `k4-tur1-devam2` aşama 2 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-26 18:04* · metrik `val_mse` (min) · beklenti: `k4-tur1-devam2.beklenti.json` · 8 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| h02-itransformer-ayr-ma25-etth1-96 | 2 | 0.6902 | 0.6897, 0.6907 | 182.6 |
| h04-itransformer-revin-kapali-etth1-96 | 2 | 0.7021 | 0.7011, 0.7032 | 125.1 |
| h02-itransformer-ayr-ma25-etth1-336 | 2 | 1.267 | 1.27, 1.264 | 278.3 |
| h04-itransformer-revin-kapali-etth1-336 | 2 | 1.145 | 1.151, 1.139 | 255.3 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | h02-itransformer-ayr-ma25-etth1-96: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | h04-itransformer-revin-kapali-etth1-96: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | h02-itransformer-ayr-ma25-etth1-336: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | h04-itransformer-revin-kapali-etth1-336: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | ikincil_aralik | h02-itransformer-ayr-ma25-etth1-96/s2021 egitim_sure_sn=164.4 ∈ [5,4500] |
| 🟢 OK | ikincil_aralik | h04-itransformer-revin-kapali-etth1-96/s2021 egitim_sure_sn=127.3 ∈ [5,4500] |
| 🟢 OK | ikincil_aralik | h02-itransformer-ayr-ma25-etth1-96/s2022 egitim_sure_sn=115.2 ∈ [5,4500] |
| 🟢 OK | ikincil_aralik | h04-itransformer-revin-kapali-etth1-96/s2022 egitim_sure_sn=61.8 ∈ [5,4500] |
| 🟢 OK | ikincil_aralik | h02-itransformer-ayr-ma25-etth1-336/s2021 egitim_sure_sn=110.9 ∈ [5,4500] |
| 🟢 OK | ikincil_aralik | h04-itransformer-revin-kapali-etth1-336/s2021 egitim_sure_sn=239 ∈ [5,4500] |
| 🟢 OK | ikincil_aralik | h02-itransformer-ayr-ma25-etth1-336/s2022 egitim_sure_sn=401.7 ∈ [5,4500] |
| 🟢 OK | ikincil_aralik | h04-itransformer-revin-kapali-etth1-336/s2022 egitim_sure_sn=222.2 ∈ [5,4500] |
| 🔴 İHLAL | aralik | h02-itransformer-ayr-ma25-etth1-96: ort 0.6902 ∉ [0.64218, 0.68273] (H02 kartı: tavan >%5 iyileşme (literatur-cipa §6.8) · kill: hücre >%1 kötü · YER TUTUCU [0.3,3.0] (ETTh1 val ölçeği akıl sınırı) — scripts/beklenti_ebeveyn_doldur.py k3 ebeveyn ort.'dan doldurur) |
| 🟢 OK | aralik | h02-itransformer-ayr-ma25-etth1-336: ort 1.267 ∈ [1.21083, 1.2873] (H02 kartı: tavan >%5 iyileşme (literatur-cipa §6.8) · kill: hücre >%1 kötü · YER TUTUCU [0.3,3.0] (ETTh1 val ölçeği akıl sınırı) — scripts/beklenti_ebeveyn_doldur.py k3 ebeveyn ort.'dan doldurur) |
| 🟢 OK | aralik | h04-itransformer-revin-kapali-etth1-96: ort 0.7021 ∈ [0.67597, 1.68994] (H04 kartı: beklenen kötüleşme +%3…+15 (PatchTST T11, literatur-cipa §6.3); ebeveynden iyi → İNCELE; >2.5× → kararsızlık (+%81.5 × ~2) · YER TUTUCU [0.3,3.0] (ETTh1 val ölçeği akıl sınırı) — scripts/beklenti_ebeveyn_doldur.py k3 ebeveyn ort.'dan doldurur) |
| 🔴 İHLAL | aralik | h04-itransformer-revin-kapali-etth1-336: ort 1.145 ∉ [1.27456, 3.1864] (H04 kartı: beklenen kötüleşme +%3…+15 (PatchTST T11, literatur-cipa §6.3); ebeveynden iyi → İNCELE; >2.5× → kararsızlık (+%81.5 × ~2) · YER TUTUCU [0.3,3.0] (ETTh1 val ölçeği akıl sınırı) — scripts/beklenti_ebeveyn_doldur.py k3 ebeveyn ort.'dan doldurur) |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
