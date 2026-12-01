# varyantlar/ — K4 hipotez varyantları

`rakip/` koduna dokunulmaz. Her varyant `scripts/rakip_kos.py` köprüsüyle koşar (aynı veri, tohum, eğitim döngüsü,
erken durdurma; test kilitli). Köprü `sys.path`'e WS ve `rakip/TSLib` ekler → `varyantlar.<modül>:Model` ve
TSLib `models.*`, `layers.*` içe aktarılabilir. Çağrı: `Model(args, **model_kw)`; `forward(x_enc, x_mark_enc, x_dec, x_mark_dec)`.

| Kart | Varyant adı (kuyruk) | Ebeveyn | Ebeveynden tek fark | Nasıl koşulur (WS kökünden) |
|---|---|---|---|---|
| H01 | `h01-patchtst-ayr-ma25-etth1-<H>` | `patchtst-etth1-<H>-rakip-test` | Ebeveynle aynı örnek-içi normalizasyondan sonra MA(k=25) ayrıştırma; mevsimsel → değişmemiş PatchTST, trend → `Linear(96→H)` (1/L başlatma), topla, geri-normalize | `python scripts/rakip_kos.py --model PatchTST --veri ETTh1 --ufuk H --seed s --model-modul varyantlar.ayristirma:Model --out …` |
| H02 | `h02-itransformer-ayr-ma25-etth1-<H>` | `itransformer-etth1-<H>-rakip-test` | H01 ile aynı sarmalayıcı, omurga iTransformer | `… --model iTransformer … --model-modul varyantlar.ayristirma:Model` |
| H04 | `h04-itransformer-revin-kapali-etth1-<H>` | `itransformer-etth1-<H>-rakip-test` | `forecast()` içindeki örnek-içi ortalama/std normalizasyonu ve geri-normalizasyon kaldırıldı (alt sınıf; ağırlık ilklendirmesi bit-bit aynı) | `… --model iTransformer … --model-modul varyantlar.revin_kapali:Model` |
| H03 | `h03-patchtst-p{P}s{S}-etth1-<H>` | `patchtst-etth1-<H>-rakip-test` | Patch uzunluğu/adımı (8/4, 24/12, 32/16; ebeveyn 16/8) | `… --model PatchTST … --set patch_len=P --set stride=S` (kod yok; köprü model_kw) |
| H05 | `h05-itransformer-kayip-mae-etth1-<H>` | `itransformer-etth1-<H>-rakip-test` | Eğitim kaybı MSE → L1 (erken durdurma yine val MSE) | `… --model iTransformer … --kayip mae` (kod yok) |
| H06 | `h06-<omurga>-ayr-dft5-etth1-<H>` | H01/H02 kararına göre (kart) | H01/H02 sarmalayıcısı, ayrıştırma operatörü DFT top-5 (DC hariç, örnek×kanal başına) | `… --model-modul varyantlar.ayristirma:Model --set ayristirma=dft --set ayr_top_k=5` |

## Dosyalar
- `ayristirma.py` — `Model` (H01/H02/H06) + `DFTAyristirma`. Ayarlar `--set` ile: `ayristirma=ma|dft`, `moving_avg` (TSLib vars. 25), `ayr_top_k` (vars. 5); `patch_len/stride` omurgaya aynen geçer.
  TSLib `TimeMixer.DFT_series_decomp` bilerek kullanılmadı: `freq[0]=0` DC yerine batch'in ilk örneğini sıfırlıyor ve `topk` kanal ekseninde alınıyor.
- `revin_kapali.py` — `Model` (H04). TSLib `run.py`'deki `--use_norm` pinli `models/iTransformer.py` tarafından OKUNMAZ → `--set use_norm=0` sessiz plasebo olurdu; bu yüzden alt sınıf.
- `_kontrol/sekil_kontrol.py` — CPU-yalnız şekil/plasebo/gradyan kontrolü (4 ufuk × tüm varyantlar, H04 ilklendirme eşitliği, DFT mevsim+kalan=girdi). Son çıktı `_kontrol/sekil_kontrol.log`: **34/34 GEÇTİ** (2026-10-25).

## Parametre farkları (CPU kontrolünden, ETTh1)
- H01/H02/H06: + (96·H + H) trend başı → H96 +9 312, H192 +18 624, H336 +32 592, H720 +69 840.
- H04: ±0. H03: P8/S4 baş büyür (H720'de +4.4 M), P24/P32 küçülür.
