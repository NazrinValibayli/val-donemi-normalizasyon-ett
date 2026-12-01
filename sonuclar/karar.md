# K5 Başarım Kararı — KESİN (2026-11-04, şef; 2026-11-07 final evidence ile güncellendi)

> Önceki taslak (2026-10-27 22:45) ara kanıtla yazılmıştı; tez ve sayıları aşağıdakiyle DEĞİŞTİRİLDİ.
> Tek sayı kaynağı: `makale_workspace/val-donemi-normalizasyon-ett/evidence/evidence.json` (`evidence_uret.py`, 863 kayıt).
> Seçim kullanıcı yetkisiyle şef tarafından yapıldı ("bensiz devam et"); kullanıcı 2026-10-28'de "dürüst-olumlu çerçeve"yi seçti.

## Seçilen çıkış: **B — GEÇEMEDİ, ANLAŞILDI** (analiz makalesi)
Hiçbir manipülasyon ebeveyni test'te tutarlı biçimde geçmedi; başarısızlığın mekanizması belgelendi.

**Makale başlığı (kullanıcı, 2026-11-07):** "Ayrıştırma ve Normalizasyon Uzun-Ufuk Tahminini Ne Zaman Güçlendirir? PatchTST/iTransformer Üzerine Bir İnceleme" — koşullu olumlu cevap: normalizasyon 5 veri setinin 4'ünde test MSE'yi düşürür (kaldırınca +%4.2…+%186.6); gerekmediği tek veri Weather (normsuz test H=96 −%4.1, 3/3, p=0.029; H=720 −%1.6, 2/3, p=0.488 anlamlı değil), test kayma oranı sırası normsuz Δtest ile H=720'de 9/10 çift uyumlu; MA ayrıştırma bu kurulumda güçlendirmez.

**Tez:** ETT/Weather uzun-ufuk kıyaslarında standart doğrulama dilimi bileşen değerini iki yoldan yanıltabilir:
(1) **Seviye kayması** — iTransformer'da örnek-içi normalizasyonu kaldırmak ETTh1-720 val'de −%16.3 (3/3, p=0.002) iyi, test'te +%12.1 (0/3, p=0.044) kötü; ETTm1-720 val −%8.2 / test +%11.0. Veriden hesaplanan kayma oranı ρ (post-hoc) normsuz Δ sırasıyla H=720'de 10/10 (val) ve 9/10 (test) çift uyumlu; H=96'da 8/10 ve 7/10; ETTh1 hariç alt kümede 6/6 ve 5/6.
(2) **Veri artefaktı** — PatchTST'ye MA(25) ayrıştırma ETTh1-720 val'de −%1.80 (3/3, p=0.022); ETTh1 val'deki donmuş-veri pencereleri dışlanınca −%0.05 (1/3, p=0.87); test'te +%1.02 (1/3, p=0.48). Normsuz bulgu temiz pencerelerde sürer (−%10.2, 3/3, p=0.006).

## Ön-kayıtlı kartların sonucu
| Kart | Sonuç |
|---|---|
| H01 (PatchTST + MA25) | val TUT (zayıf, ufuk-ort. −%0.64); test'te doğrulanamadı; temiz pencerede kazanç yok |
| H02 (iTransformer + MA25) | ÖLDÜR (96'da +%2.1, ön-uçuş n=2) |
| H04 (normalizasyon kapalı; kötüleşme beklendi) | REDDEDİLDİ (ETTh1-336 val −%10.2 — beklenti ihlali) |
| H04b (ufka bağlı etki) | ETTh1 val'de DOĞRULANDI |
| H04c (genelleme: Δval(720)<0 ∧ Δtest(720)<0 ≥3/4) | **KISMİ** — val koşulu 3/4, birlikte negatif 1/4 (yalnız Weather; final n=3) → genelleme reddedildi; val→test zıtlığı genelleşti |
| H03, H05–H07 | koşulmadı (bütçe) |

## Replikasyon
ETTh1 H96 kapıları YEŞİL (PatchTST 0.3845±0.0058, iTransformer 0.3864±0.0008, DLinear 0.3972±0.0026). iTransformer Tablo 10 çıpasının 12/12 hücrede ±%2.4 içinde; PatchTST H=96–336'da çıpadan %6.1–7.1 DÜŞÜK, 720'de %3.9 yüksek MSE.

## Test kilidi beyanı (düzeltilmiş)
1. ETTh1 ebeveyn testleri replikasyon kapısında (2026-10-25/26) açıldı.
2. H04b/H04c varyantları ve 4 yeni veri setinin ebeveynleri varyant değerlendirme aşamasında (2026-10-27 → 10-29) seçim yapılmadan açıldı.
3. H01-720 testi başta "açılmayacak" (Δ≈0) kararına rağmen, H04c test sonuçları görüldükten SONRA ayrı oturumlarda (2026-10-30 s2021; 2026-11-04 s2022/s2023) açıldı. Bu açılıştan sonra hiçbir seçim/arama yapılmadı. Makalede beyan edilir.
Varyant testleri aynı tohumla yeniden koşum; val_mse bit-bit eşleşmesi 9/9.

## Sınırlılıklar
L=96 sabit; 3 tohum; tek dizüstü GPU (MX330); Electricity/Traffic yok; DLinear yalnız ETTh1 ve normalizasyon ablasyonu değil; PatchTST normsuz ablasyonu yok; kayma tanısı post-hoc, n=5 (≈3 bağımsız dönem); temiz pencere analizinde artefakt ile alt-dönem etkisi ayrılamaz; Weather-720 n=3 tamamlandı (2026-11-04 21:54).
Bütçe: hata kodsuz 129 koşum 28.8 duvar-saati; tüm damgalı koşumlar 29.9 saat; 20 kesik koşum (evidence BUTCE-duvar-saati; 20 GPU-sa planı aşıldı).

## Seçim
Çıkış B → K6 devri yapıldı (makale WS'inde Faz 2–5 tamamlandı/sürüyor).
