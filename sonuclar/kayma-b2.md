# B2 — Val ve test dönemlerinde seviye kayması (2026-10-29, şef)

**Durum: SONRADAN (post-hoc) KEŞİFSEL tanı — ön-kayıtlı değildir.** Makalede böyle beyan edilir.
Betik: `scripts/kayma_istatistik.py` (yalnız ham CSV, TSLib bölme/ölçekleme birebir, L=96). Veri: `sonuclar/kayma-val-test.csv`.

## Tanım
Ölçeklenmiş uzayda (train ortalaması 0, std 1), her pencere için girdi ortalaması m_x (96 adım) ve hedef ortalaması m_y (H adım):
- `pencere_kayma` = E[(m_y − m_x)²]: örnek-içi normalizasyonun (son girdi seviyesine çapalama) kaldıramadığı seviye hatası.
- `mutlak_seviye` = E[m_y²]: hedefin train ortalamasından (küresel çapa) uzaklığı.
- `kayma_orani` = pencere_kayma / mutlak_seviye. >1 ise hedef seviyesi son girdi seviyesine değil train ortalamasına daha yakındır → küresel seviyeye dayanan normalizasyonsuz model avantajlı görünür.

## H=720 bulgusu
| Veri | val oranı | test oranı | normsuz iTransformer Δval(720) |
|---|---|---|---|
| ETTh1 | **1.87** | 0.14 | −%16.3 (3 tohum) |
| Weather | **1.36** | 0.41 | −%8.1 (s2021; ⏳ 3 tohum) |
| ETTm1 | 0.72 | 0.22 | −%8.5 (⏳) |
| ETTh2 | 0.36 | 0.05 | kötü (⏳) |
| ETTm2 | 0.11 | 0.07 | kötü (⏳) |

- Val oranı tüm veri setlerinde test oranından 1.5–12.9× büyük (H=720; ETTm2 en küçük, 1.52×; ilk taslaktaki "2.6–13×" hesap hatasıydı, Faz 2'de düzeltildi): val dönemi, test dönemine göre girdi→hedef seviye kaymasının çok daha güçlü olduğu bir dönem.
- ETTh1/ETTm1 val'de `pencere_kayma` ufukla artar (ETTh1 0.43→0.73), test'te sabit ~0.07 → val kazancının yalnız uzun ufukta görülmesiyle uyumlu (H04b: 96'da +%3.9, 720'de −%16.3).
- Val oranı sıralaması, normsuz modelin val kazancı sıralamasıyla (ETTh1 > Weather ≈ ETTm1 > ETTh2/ETTm2) uyumlu. Model eğitmeden, yalnız veriden hesaplanan bir tanı.

## Ara güncelleme (2026-10-29 13:4x, sonuclar/k5-ozet-ara2.md; ETT 3 tohum, Weather 2 tohum)
| Veri | val oranı | Δval(720) | test oranı | Δtest(720) |
|---|---|---|---|---|
| ETTh1 | 1.87 | −16.3% | 0.14 | +12.1% |
| Weather | 1.36 | −9.0% | **0.41** | +0.1% |
| ETTm1 | 0.72 | −8.2% | 0.22 | +11.0% |
| ETTh2 | 0.36 | +19.5% | 0.05 | +169.4% |
| ETTm2 | 0.11 | +65.1% | 0.07 | +186.6% |
- Val oranı sıralaması Δval(720) sıralamasıyla birebir aynı (5/5 sıra).
- Test oranı sıralaması Δtest(720) sıralamasıyla tek komşu yer değişimi dışında aynı (ETTh2/ETTm2). Weather (test oranı en yüksek) test'te normsuz zarar görmeyen tek veri; 96'da test'te de −3.9%.
- Yorum: oran yüksekse küresel seviye çapası işe yarar; val dönemi bu oranı test'e göre sistematik büyük gösterdiği için val seçimi normalizasyonu kaldırmayı ödüllendirir.

## Sınırlar
5 veri noktası (veri seti) — korelasyon iddiası yalnız betimsel; Spearman/anlamlılık iddiası kurulmaz. Δval sütunu K5 kuyruğu bitince evidence.json'dan güncellenir.
