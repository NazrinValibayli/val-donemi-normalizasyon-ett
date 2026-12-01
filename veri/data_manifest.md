# Veri Manifestosu — 5.4

*Oluşturma: 2026-10-25 · şef (K2) · kaynak: thuml/Time-Series-Library Hugging Face aynası (`huggingface.co/datasets/thuml/Time-Series-Library`), ETT ayrıca `github.com/zhouhaoyi/ETDataset` (bit-bit aynı, `cmp` ile doğrulandı)*

| Dosya | Satır | Kanal | Başlangıç | Bitiş | Sıralı | Yinelenen zaman | NaN | train / val / test | SHA-256 (ilk 16) | Kapsam |
|---|---|---|---|---|---|---|---|---|---|---|
| ETT-small/ETTh1.csv | 17 420 | 7 | 2016-07-01 00:00 | 2018-06-26 19:00 | ✔ | 0 | 0 | 8 640 / 2 880 / 2 880 | f18de3ad269cef59 | ana |
| ETT-small/ETTh2.csv | 17 420 | 7 | 2016-07-01 00:00 | 2018-06-26 19:00 | ✔ | 0 | 0 | 8 640 / 2 880 / 2 880 | a3dc2c597b9218c7 | ana |
| ETT-small/ETTm1.csv | 69 680 | 7 | 2016-07-01 00:00 | 2018-06-26 19:45 | ✔ | 0 | 0 | 34 560 / 11 520 / 11 520 | 6ce1759b1a18e332 | ana |
| ETT-small/ETTm2.csv | 69 680 | 7 | 2016-07-01 00:00 | 2018-06-26 19:45 | ✔ | 0 | 0 | 34 560 / 11 520 / 11 520 | db973ca252c6410a | ana |
| weather/weather.csv | 52 696 | 21 | 2020-01-01 00:10 | 2021-01-01 00:00 | ✔ | 1 | 0 | 36 887 / 5 270 / 10 539 | 34ee981d07313e51 | ana |
| electricity/electricity.csv | 26 304 | 321 | 2016-07-01 02:00 | 2019-07-02 01:00 | ✔ | 0 | 0 | 18 412 / 2 632 / 5 260 | 7e45845d54c5219b | kapsam dışı (2 GB GPU) |
| traffic/traffic.csv | 17 544 | 862 | 2016-07-01 02:00 | 2018-07-02 01:00 | ✔ | 0 | 0 | 12 280 / 1 756 / 3 508 | cb06463d56fa17d8 | kapsam dışı (2 GB GPU) |

Satır/kanal sayıları literatürle (Informer, Autoformer, iTransformer veri tabloları) birebir uyumlu.

## Bölme ve normalizasyon (TSLib @4e938a1, `data_provider/data_loader.py`)
- ETTh: 12/4/4 ay (satır 63–64); ETTm: aynı, ×4 (satır 163–164); Weather/Electricity/Traffic: 7:1:2 kronolojik (satır 275–276).
- Val/test pencereleri `seq_len` kadar geriden başlar (girdi geçmişi önceki bölümden okunur; hedef aralıklar çakışmaz) — literatür standardı.
- StandardScaler yalnız train bölümüne fit edilir (satır 75–76, 175–176) → normalizasyon sızıntısı yok.
- Metrikler normalize ölçekte (`--inverse` kapalı) — literatür tabloları bu ölçekte.
- Test loader `drop_last=False` (`data_provider/data_factory.py:27`) — eski sürümlerdeki iyimser hata bu commit'te yok.

## Sızıntı denetimi
- Bölmeler kronolojik ve ayrık hedef aralıklı; scaler yalnız train → sızıntı yok.
- Weather'da 1 yinelenen zaman damgası (bilinen veri özelliği; TSLib olduğu gibi kullanır, biz de dokunmuyoruz — beyan edilir).

## Lisans
- ETT: CC BY-ND 4.0 (zhouhaoyi/ETDataset). Weather (Max-Planck BGC), Electricity (UCI ElectricityLoadDiagrams), Traffic (Caltrans PeMS): TSLib ön-işlemli sürümleri, akademik kullanım. Klinik/kişisel veri yok.
