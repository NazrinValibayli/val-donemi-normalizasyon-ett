"""B2 — doğrulama ve test dönemlerinin seviye kayması istatistiği (yalnız ham CSV, CPU).

Bölmeler ve ölçekleme TSLib @4e938a1 data_loader.py ile birebir (L=96, StandardScaler yalnız train).
Her veri × bölüm × ufuk için, ölçeklenmiş uzayda (train-std birimi):
  mutlak_seviye   = E_pencere[ mean_kanal( mean(y)^2 ) ]           hedefin train ortalamasından uzaklığı
  pencere_kayma   = E_pencere[ mean_kanal( (mean(y)-mean(x))^2 ) ] örnek-içi normalizasyonun kaldıramadığı kayma
  bolum_ofset     = mean_kanal( |mean(bölüm)| )                      bölümün train'e göre ortalama ofseti
  bolum_std_oran  = mean_kanal( std(bölüm) )                         train std = 1
Çıktı: sonuclar/kayma-val-test.csv
Kullanım: python -I scripts/kayma_istatistik.py <deney_ws_kökü>
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

L = 96
UFUKLAR = (96, 192, 336, 720)
VERI = {
    "ETTh1": ("ETT-small/ETTh1.csv", "etth"),
    "ETTh2": ("ETT-small/ETTh2.csv", "etth"),
    "ETTm1": ("ETT-small/ETTm1.csv", "ettm"),
    "ETTm2": ("ETT-small/ETTm2.csv", "ettm"),
    "Weather": ("weather/weather.csv", "custom"),
}


def sinirlar(n, tur):
    if tur == "etth":
        b1 = [0, 12 * 30 * 24 - L, 12 * 30 * 24 + 4 * 30 * 24 - L]
        b2 = [12 * 30 * 24, 12 * 30 * 24 + 4 * 30 * 24, 12 * 30 * 24 + 8 * 30 * 24]
    elif tur == "ettm":
        b1 = [0, 12 * 30 * 24 * 4 - L, 12 * 30 * 24 * 4 + 4 * 30 * 24 * 4 - L]
        b2 = [12 * 30 * 24 * 4, 12 * 30 * 24 * 4 + 4 * 30 * 24 * 4, 12 * 30 * 24 * 4 + 8 * 30 * 24 * 4]
    else:
        n_train, n_test = int(n * 0.7), int(n * 0.2)
        n_val = n - n_train - n_test
        b1 = [0, n_train - L, n - n_test - L]
        b2 = [n_train, n_train + n_val, n]
    return b1, b2


def main(kok):
    kok = Path(kok)
    satirlar = []
    for ad, (yol, tur) in VERI.items():
        df = pd.read_csv(kok / "data" / yol)
        x = df.iloc[:, 1:].to_numpy(dtype=np.float64)
        b1, b2 = sinirlar(len(x), tur)
        tr = x[b1[0]:b2[0]]
        mu, sd = tr.mean(0), tr.std(0)
        z = (x - mu) / sd
        for bi, bolum in ((1, "val"), (2, "test")):
            seg = z[b1[bi]:b2[bi]]
            hedef = seg[L:]  # hedef aralığı (girdi geçmişi önceki bölümden)
            ofset = float(np.mean(np.abs(hedef.mean(0))))
            std_oran = float(np.mean(hedef.std(0)))
            for h in UFUKLAR:
                p = len(seg) - L - h + 1
                if p <= 0:
                    continue
                cs = np.vstack([np.zeros((1, seg.shape[1])), np.cumsum(seg, axis=0)])
                i = np.arange(p)
                mx = (cs[i + L] - cs[i]) / L
                my = (cs[i + L + h] - cs[i + L]) / h
                satirlar.append({
                    "veri": ad, "bolum": bolum, "ufuk": h, "pencere": p,
                    "mutlak_seviye": round(float(np.mean(my ** 2)), 4),
                    "pencere_kayma": round(float(np.mean((my - mx) ** 2)), 4),
                    # >1: hedef seviyesi son girdi seviyesinden çok train ortalamasına yakın
                    # (örnek-içi normalizasyonun dayanağı zayıf, küresel seviye dayanağı güçlü)
                    "kayma_orani": round(float(np.mean((my - mx) ** 2) / np.mean(my ** 2)), 4),
                    "bolum_ofset": round(ofset, 4),
                    "bolum_std_oran": round(std_oran, 4),
                })
    cikti = kok / "sonuclar" / "kayma-val-test.csv"
    with open(cikti, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)
    print(pd.DataFrame(satirlar).to_string(index=False))
    print(f"\n-> {cikti}")


if __name__ == "__main__":
    main(sys.argv[1])
