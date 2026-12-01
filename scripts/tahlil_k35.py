"""K3.5 ÖN hata analizi — ETTh1, H=96, biten rakip koşumları (yalnız VAL).

Hafif: numpy/pandas, CPU; torch import edilmez. Girdi: runs/*-etth1-96-rakip-test_s*/ (metrics.json olanlar),
data/ETT-small/ETTh1.csv (salt-okunur; girdi pencerelerini yeniden kurmak için). Çıktı: stdout +
sonuclar/tahlil-k35-on-kirilim.csv.

Kullanım: python scripts/tahlil_k35.py [--ufuk 96] [--veri etth1]
"""
import argparse
import glob
import json
import os
import re

import numpy as np
import pandas as pd

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KANAL = ["HUFL", "HULL", "MUFL", "MULL", "LUFL", "LULL", "OT"]
L = 96


def kosumlari_bul(veri, ufuk):
    out = []
    for d in sorted(glob.glob(os.path.join(WS, "runs", f"*-{veri}-{ufuk}-rakip-test_s*"))):
        if not (os.path.exists(os.path.join(d, "metrics.json")) and os.path.exists(os.path.join(d, "preds_val.npz"))):
            continue  # bitmemiş koşum: dokunma
        ad = os.path.basename(d)
        m = re.match(r".*_([a-z]+)-" + veri + r"-\d+-rakip-test_s(\d+)$", ad)
        out.append((m.group(1), int(m.group(2)), d))
    return out


def ma(x, k=25):
    """TSLib series_decomp: kenarları tekrar ederek dolgu + AvgPool(k, stride 1) — eksen 1 (ufuk)."""
    p = (k - 1) // 2
    xp = np.concatenate([np.repeat(x[:, :1], p, 1), x, np.repeat(x[:, -1:], p, 1)], 1)
    c = np.cumsum(xp, 1, dtype=np.float64)
    c = np.concatenate([np.zeros_like(c[:, :1]), c], 1)
    return ((c[:, k:] - c[:, :-k]) / k).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--veri", default="etth1")
    ap.add_argument("--ufuk", type=int, default=96)
    a = ap.parse_args()
    H = a.ufuk
    kos = kosumlari_bul(a.veri, H)
    print("KOŞUMLAR:", [(m, s) for m, s, _ in kos])

    # --- ham veri: train-ölçekleyici, val pencereleri (TSLib Dataset_ETT_hour sınırları)
    df = pd.read_csv(os.path.join(WS, "data", "ETT-small", "ETTh1.csv"))
    raw = df[KANAL].values.astype(np.float64)
    tr = raw[: 12 * 30 * 24]
    mu, sd = tr.mean(0), tr.std(0)
    z = ((raw - mu) / sd).astype(np.float32)
    b1, b2 = 12 * 30 * 24 - L, 16 * 30 * 24
    val = z[b1:b2]
    N = len(val) - L - H + 1
    idx = np.arange(N)[:, None]
    X = val[idx + np.arange(L)[None]]            # (N, L, C)
    Y = val[idx + L + np.arange(H)[None]]        # (N, H, C)
    tarih = pd.to_datetime(df["date"].values[b1 + L: b1 + L + N])
    te = z[16 * 30 * 24 - L: 20 * 30 * 24]

    print("\n## Dağılım (train-ölçekli z; train ort=0, std=1)")
    print(pd.DataFrame({"val_ort": val[L:].mean(0), "val_std": val[L:].std(0),
                        "test_ort": te[L:].mean(0), "test_std": te[L:].std(0)}, index=KANAL).round(3).to_string())

    # TSLib data_factory.py: val yükleyicisi shuffle=True -> preds_val.npz pencere sırası koşuma özgü rastgele.
    # Her koşumu kanonik (zaman) sırasına, 'true' pencerelerini ham-yeniden-kurulum Y ile eşleyerek hizala.
    imza_Y = Y.reshape(N, -1).astype(np.float64)
    nY = (imza_Y ** 2).sum(1)
    P = {}
    satirlar = []
    print("\nSAĞLAMA (val shuffle=True -> pencere hizalama):")
    for mdl, s, d in kos:
        zf = np.load(os.path.join(d, "preds_val.npz"))
        p, t = zf["pred"].astype(np.float32), zf["true"].astype(np.float32)
        m = json.load(open(os.path.join(d, "metrics.json"), encoding="utf-8"))
        npz_mse = float(((p - t) ** 2).mean())
        imza_t = t.reshape(len(t), -1).astype(np.float64)
        uz = (imza_t ** 2).sum(1)[:, None] + nY[None] - 2 * imza_t @ imza_Y.T  # (N, N) ~ 62 MB
        j = uz.argmin(1)
        del uz
        perm_ok = len(np.unique(j)) == N
        q = np.empty_like(p); q[j] = p
        tt = np.empty_like(t); tt[j] = t
        fark = float(np.abs(tt - Y).max())
        print(f"  {mdl} s{s}: npz-MSE={npz_mse:.4f} metrics val_mse={m['val_mse']:.4f} | eşleme birebir={perm_ok} "
              f"hizalı true max|fark|={fark:.4f} | ilk 5 indeks={j[:5].tolist()}")
        assert perm_ok and fark < 0.02, "hizalama başarısız"
        P.setdefault(mdl, {})[s] = q

    # --- naif kıyas
    print("\n## Naif kıyaslar (val MSE)")
    naif = {"son_deger": np.repeat(X[:, -1:], H, 1), "girdi_ort": np.repeat(X.mean(1, keepdims=True), H, 1),
            "mevsimsel_24": np.tile(X[:, -24:], (1, H // 24, 1)), "sifir(train-ort)": np.zeros_like(Y)}
    for k, v in naif.items():
        print(f"  {k:18s} MSE={((v - Y) ** 2).mean():.4f}  q4={((v - Y)[:, 3 * H // 4:] ** 2).mean():.4f}")

    # --- model başına (tohum ort.) temel kırılım
    E = {m: {s: P[m][s] - Y for s in P[m]} for m in P}
    print("\n## Tohum varyansı (val_mse)")
    for m in P:
        v = [float((E[m][s] ** 2).mean()) for s in sorted(E[m])]
        ens = np.mean([P[m][s] for s in P[m]], 0)
        print(f"  {m:13s} n={len(v)} ort={np.mean(v):.4f} std={np.std(v, ddof=1) if len(v) > 1 else float('nan'):.4f} "
              f"min-max={min(v):.4f}-{max(v):.4f} | tohum-ensemble MSE={((ens - Y) ** 2).mean():.4f}")
        if len(v) > 1:
            ss = sorted(E[m])
            pw = [(E[m][x] ** 2).mean((1, 2)) for x in ss]
            print(f"    pencere-MSE tohumlar arası korelasyon={np.corrcoef(pw[0], pw[1])[0, 1]:.3f}; "
                  f"tahmin farkı RMS (s{ss[0]} vs s{ss[1]})={np.sqrt(((P[m][ss[0]] - P[m][ss[1]]) ** 2).mean()):.4f}")

    def ort(f):
        return {m: np.mean([f(E[m][s], P[m][s]) for s in E[m]], 0) for m in E}

    print("\n## Ufuk adımı bazında MSE (tohum ort.)")
    adim = ort(lambda e, p: (e ** 2).mean((0, 2)))
    sec = [0, 5, 11, 23, 35, 47, 59, 71, 83, 95]
    print(pd.DataFrame({m: adim[m][sec] for m in adim}, index=[i + 1 for i in sec]).round(4).to_string())
    for m in adim:
        q = [adim[m][j * H // 4:(j + 1) * H // 4].mean() for j in range(4)]
        print(f"  {m:13s} q1..q4={np.round(q, 4)} q4/q1={q[3] / q[0]:.2f}  adım1={adim[m][0]:.4f} adım96={adim[m][-1]:.4f}")
        for j in range(4):
            satirlar.append(dict(kirilim="ufuk_ceyrek", grup=f"q{j + 1}", model=m, val_mse=q[j]))
    print("  naif son_deger adım1/48/96:", np.round(((naif['son_deger'] - Y) ** 2).mean((0, 2))[[0, 47, 95]], 4))

    print("\n## Kanal bazında MSE (tohum ort.) + kanalın toplam hatadaki payı")
    kan = ort(lambda e, p: (e ** 2).mean((0, 1)))
    dfk = pd.DataFrame(kan, index=KANAL)
    dfk["son_deger"] = ((naif["son_deger"] - Y) ** 2).mean((0, 1))
    for m in kan:
        dfk[f"pay_{m}"] = kan[m] / kan[m].sum()
    print(dfk.round(4).to_string())
    for m in kan:
        for c, v in zip(KANAL, kan[m]):
            satirlar.append(dict(kirilim="kanal", grup=c, model=m, val_mse=float(v)))

    print("\n## Hata ayrıştırması (tohum ort.) — MSE = seviye(bias^2) + şekil(kalan)")
    print("   ve MA25 ile: e_trend = MA(pred)-MA(true), e_mev = e - e_trend ; MSE = trend + mev + 2*çapraz")
    rows = {}
    for m in E:
        acc = []
        for s in E[m]:
            e = E[m][s]
            b = e.mean(1, keepdims=True)
            et = ma(e)  # MA doğrusal: MA(p)-MA(t) = MA(e)
            em = e - et
            F = np.abs(np.fft.rfft(e, axis=1)) ** 2
            F[:, 1:-1] *= 2  # tek-yanlı enerji
            Ft = F.sum(1, keepdims=True)
            bant = lambda lo, hi: float((F[:, lo:hi].sum(1) / Ft[:, 0]).mean()) if True else 0
            Fs = F.sum((0, 2))
            Fs = Fs / Fs.sum()
            acc.append([(e ** 2).mean(), (b ** 2).mean(), ((e - b) ** 2).mean(), (et ** 2).mean(), (em ** 2).mean(),
                        2 * (et * em).mean(), Fs[0], Fs[1:4].sum(), Fs[4], Fs[5:8].sum(), Fs[8:].sum()])
        rows[m] = np.mean(acc, 0)
    for k, v in naif.items():
        if k in ("son_deger", "mevsimsel_24"):
            e = v - Y
            b = e.mean(1, keepdims=True)
            et = ma(e)
            em = e - et
            F = np.abs(np.fft.rfft(e, axis=1)) ** 2
            F[:, 1:-1] *= 2
            Fs = F.sum((0, 2)); Fs = Fs / Fs.sum()
            rows["naif_" + k] = [(e ** 2).mean(), (b ** 2).mean(), ((e - b) ** 2).mean(), (et ** 2).mean(),
                                 (em ** 2).mean(), 2 * (et * em).mean(), Fs[0], Fs[1:4].sum(), Fs[4], Fs[5:8].sum(), Fs[8:].sum()]
    dfd = pd.DataFrame(rows, index=["MSE", "seviye(bias²)", "şekil", "MA25-trend", "MA25-mevsimsel", "2*çapraz",
                                    "FFT k=0(DC)", "k1-3(≥32sa)", "k4(24sa)", "k5-7(19-14sa)", "k≥8(≤12sa)"]).T
    dfd["seviye_payı"] = dfd["seviye(bias²)"] / dfd["MSE"]
    dfd["trend_payı"] = dfd["MA25-trend"] / dfd["MSE"]
    print(dfd.round(4).to_string())
    for m in rows:
        satirlar += [dict(kirilim="bilesen", grup=g, model=m, val_mse=float(dfd.loc[m, g]))
                     for g in ["seviye(bias²)", "şekil", "MA25-trend", "MA25-mevsimsel"]]

    print("\n## Seviye kayması: s = ort(Y) - ort(X) (pencere×kanal). |s| beşte-birlik dilimlerinde MSE")
    sft = (Y.mean(1) - X.mean(1))  # (N, C)
    qs = np.quantile(np.abs(sft), [0, .2, .4, .6, .8, 1])
    dil = np.clip(np.searchsorted(qs, np.abs(sft), side="right") - 1, 0, 4)
    tab = {}
    for m in E:
        mse_wc = np.mean([(E[m][s] ** 2).mean(1) for s in E[m]], 0)
        bias_wc = np.mean([E[m][s].mean(1) for s in E[m]], 0)
        tab[m] = [mse_wc[dil == j].mean() for j in range(5)]
        r = np.corrcoef(bias_wc.ravel(), -sft.ravel())[0, 1]
        beta = np.polyfit(sft.ravel(), bias_wc.ravel(), 1)[0]
        print(f"  {m:13s} corr(bias, -s)={r:.3f}  eğim bias~s={beta:.3f} (−1 = kaymayı hiç izlemiyor, 0 = mükemmel)"
              f"  en üst |s| diliminin MSE payı={(mse_wc[dil == 4].sum() / mse_wc.sum()):.3f}")
        for j in range(5):
            satirlar.append(dict(kirilim="seviye_kayma_dilim", grup=f"D{j + 1}", model=m, val_mse=float(tab[m][j])))
    tab["|s| sınırı"] = [f"{qs[j]:.2f}-{qs[j + 1]:.2f}" for j in range(5)]
    print(pd.DataFrame(tab, index=[f"D{j + 1}" for j in range(5)]).to_string(
        float_format=lambda x: f"{x:.4f}"))

    print("\n## Zaman boyunca (val penceresi başlangıç zamanı) — ay bazında MSE (tohum ort.)")
    ay = tarih.to_period("M").astype(str)
    zt = {}
    for m in E:
        mse_w = np.mean([(E[m][s] ** 2).mean((1, 2)) for s in E[m]], 0)
        zt[m] = pd.Series(mse_w).groupby(ay).mean()
        for g, v in zt[m].items():
            satirlar.append(dict(kirilim="ay", grup=g, model=m, val_mse=float(v)))
        srt = np.sort(mse_w)[::-1]
        print(f"  {m:13s} pencere-MSE medyan={np.median(mse_w):.4f} p90={np.quantile(mse_w, .9):.4f} "
              f"max={mse_w.max():.3f} | en kötü %10 pencerenin toplam MSE payı={srt[:N // 10].sum() / srt.sum():.3f}")
    zt["n"] = pd.Series(1, index=range(N)).groupby(ay).sum()
    zt["OT_ort(z)"] = pd.Series(Y[:, 0, 6]).groupby(ay).mean()
    zt["tüm_kanal_ort(z)"] = pd.Series(Y[:, 0].mean(1)).groupby(ay).mean()
    print(pd.DataFrame(zt).round(4).to_string())
    mse_w = np.mean([(E["patchtst"][s] ** 2).mean((1, 2)) for s in E["patchtst"]], 0) if "patchtst" in E else None
    if mse_w is not None:
        kotu = np.argsort(mse_w)[::-1][:5]
        print("  PatchTST en kötü 5 pencere:", [(str(tarih[i]), round(float(mse_w[i]), 3)) for i in kotu])

    print("\n## Model farkları (tohum-ortalama tahminler üzerinden)")
    Pm = {m: np.mean([P[m][s] for s in P[m]], 0) for m in P}
    ms = list(Pm)
    wm = {m: ((Pm[m] - Y) ** 2).mean((1, 2)) for m in ms}
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            a_, b_ = ms[i], ms[j]
            ea, eb = Pm[a_] - Y, Pm[b_] - Y
            print(f"  {a_} vs {b_}: hata korelasyonu={np.corrcoef(ea.ravel(), eb.ravel())[0, 1]:.3f}; "
                  f"pencere-MSE {a_}<{b_} oranı={(wm[a_] < wm[b_]).mean():.3f}")
    best = np.argmin(np.stack([wm[m] for m in ms]), 0)
    print("  pencere bazında en iyi model payı:", {m: round(float((best == k).mean()), 3) for k, m in enumerate(ms)})
    ens = np.mean([Pm[m] for m in ms], 0)
    print(f"  3-model eşit ağırlık ensemble val MSE={((ens - Y) ** 2).mean():.4f}; "
          f"pencere-oracle MSE={np.min(np.stack([wm[m] for m in ms]), 0).mean():.4f}")
    # adım bazında kesişme
    ad = {m: ((Pm[m] - Y) ** 2).mean((0, 2)) for m in ms}
    if "dlinear" in ad:
        for m in ms:
            if m != "dlinear":
                d = ad["dlinear"] - ad[m]
                kes = np.where(d < 0)[0]
                print(f"  DLinear, {m}'den ilk hangi adımda iyi: {kes[0] + 1 if len(kes) else '-'}; "
                      f"DLinear iyi olan adım sayısı={len(kes)}/{H}")
    # tahmin düzgünlüğü: tahminin yüksek-frekans enerjisi gerçeğe göre
    print("\n## Tahmin spektrumu: k≥8 (≤12 sa) bant enerjisi / gerçeğin aynı bandı (detrend edilmiş)")
    def hf(x):
        x = x - x.mean(1, keepdims=True)
        F = np.abs(np.fft.rfft(x, axis=1)) ** 2
        return F[:, 8:].sum(), F[:, 4].sum(), F[:, 1:4].sum()
    hy = hf(Y)
    for m in ms:
        hp = hf(Pm[m])
        print(f"  {m:13s} k≥8 oranı={hp[0] / hy[0]:.3f}  k=4(24sa) oranı={hp[1] / hy[1]:.3f}  k1-3 oranı={hp[2] / hy[2]:.3f}")

    # --- H01/H02 vekili: çıktı-uzayında bileşen takası (eğitim YOK; yalnız val tahminleri birleştirilir)
    print("\n## Bileşen takası vekili: MA25-trend(DLinear) + MA25-mevsimsel(omurga)  [tavan/yön göstergesi, kart değil]")
    rng = np.random.default_rng(0)
    B = 96  # blok uzunluğu (pencere örtüşmesi ~ ufuk); blok-bootstrap
    nb = N // B

    def bboot(dw, R=2000):
        bl = dw[: nb * B].reshape(nb, B).mean(1)
        ix = rng.integers(0, nb, (R, nb))
        bs = bl[ix].mean(1)
        return float(dw.mean()), float(np.quantile(bs, .025)), float(np.quantile(bs, .975))

    if "dlinear" in Pm:
        trD = ma(Pm["dlinear"])
        for m in ("patchtst", "itransformer"):
            if m in Pm:
                hib = trD + (Pm[m] - ma(Pm[m]))
                mh = ((hib - Y) ** 2).mean()
                mb = ((Pm[m] - Y) ** 2).mean()
                dw = ((hib - Y) ** 2).mean((1, 2)) - wm[m]
                o, lo, hi = bboot(dw)
                print(f"  {m:13s} kendi(tohum-ort)={mb:.4f} hibrit={mh:.4f} göreli Δ={100 * (mh / mb - 1):+.2f}% "
                      f"| pencere-Δ blok-bootstrap %95 CI=[{lo:+.4f},{hi:+.4f}] | q4: {((Pm[m] - Y)[:, 72:] ** 2).mean():.4f}"
                      f"->{((hib - Y)[:, 72:] ** 2).mean():.4f}")
                satirlar.append(dict(kirilim="bilesen_takasi", grup="hibrit_dlinear_trend", model=m, val_mse=float(mh)))
    for a_, b_ in (("patchtst", "itransformer"), ("patchtst", "dlinear"), ("itransformer", "dlinear")):
        if a_ in wm and b_ in wm:
            o, lo, hi = bboot(wm[a_] - wm[b_])
            print(f"  fark {a_}-{b_} pencere-MSE ort={o:+.4f} blok-bootstrap %95 CI=[{lo:+.4f},{hi:+.4f}]")

    # --- donmuş (ardışık özdeş) satır segmenti
    dz = np.abs(np.diff(raw[b1:b2], axis=0)).sum(1) == 0
    if dz.any():
        don = np.zeros(b2 - b1, bool)  # val-dilimi içinde donmuş satır maskesi (dizinin ilk satırı dahil)
        don[1:] |= dz; don[:-1] |= dz
        c = np.concatenate([[0], np.cumsum(don)])
        # pencere i: GİRDİ [i, i+L) veya HEDEF [i+L, i+L+H) donmuş satıra değiyor mu (val-dilimi indeksleri)
        hedef_dg = (c[np.arange(N) + L + H] - c[np.arange(N) + L]) > 0
        girdi_dg = (c[np.arange(N) + L] - c[np.arange(N)]) > 0
        print(f"\n## Donmuş (31. gün, 24 sa özdeş satır) dizileri: val'de {don.sum()} satır; "
              f"hedefi değen pencere={hedef_dg.sum()}, yalnız girdisi değen={(girdi_dg & ~hedef_dg).sum()}")
        for m in wm:
            for ad_, mk in (("hedef-değen", hedef_dg), ("yalnız-girdi-değen", girdi_dg & ~hedef_dg)):
                print(f"  {m:13s} {ad_:18s} MSE={wm[m][mk].mean():.4f}  temiz={wm[m][~(hedef_dg | girdi_dg)].mean():.4f}  "
                      f"toplam MSE payı={wm[m][mk].sum() / wm[m].sum():.3f}")
        temiz = ~(hedef_dg | girdi_dg)
        print(f"  -- TEMİZ pencerelerde (n={temiz.sum()}) sağlamlık kontrolü:")
        st = sft[temiz]
        for m in Pm:
            e = (Pm[m] - Y)[temiz]
            b = e.mean(1)
            et = ma(e)
            q = [(e[:, j * H // 4:(j + 1) * H // 4] ** 2).mean() for j in range(4)]
            print(f"  {m:13s} MSE={(e ** 2).mean():.4f} seviye payı={(b ** 2).mean() / (e ** 2).mean():.3f} "
                  f"MA25-trend payı={(et ** 2).mean() / (e ** 2).mean():.3f} eğim bias~s={np.polyfit(st.ravel(), b.ravel(), 1)[0]:.3f} "
                  f"q1..q4={np.round(q, 4)}")
            satirlar.append(dict(kirilim="temiz_pencere", grup="tum", model=m, val_mse=float((e ** 2).mean())))
        if "dlinear" in Pm:
            for m in ("patchtst", "itransformer"):
                hib = (ma(Pm["dlinear"]) + Pm[m] - ma(Pm[m]))[temiz]
                print(f"  bileşen takası (temiz) {m}: {((Pm[m][temiz] - Y[temiz]) ** 2).mean():.4f} -> "
                      f"{((hib - Y[temiz]) ** 2).mean():.4f}")
        for m in []:
            print(f"  {m:13s} değen pencerelerde MSE={wm[m][dokunan].mean():.4f}  diğerleri={wm[m][~dokunan].mean():.4f}  "
                  f"toplam MSE payı={wm[m][dokunan].sum() / wm[m].sum():.3f}")

    pd.DataFrame(satirlar).to_csv(os.path.join(WS, "sonuclar", "tahlil-k35-on-kirilim.csv"), index=False, encoding="utf-8")
    print("\nCSV yazıldı: sonuclar/tahlil-k35-on-kirilim.csv")


if __name__ == "__main__":
    main()
