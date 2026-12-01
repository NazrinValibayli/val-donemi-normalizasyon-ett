# -*- coding: utf-8 -*-
"""CPU-yalnız şekil/plasebo kontrolü (GPU eğitim YOK). K4 varyantları için:
  - çıktı şekli [B, H, C], sonlu, geri yayılım çalışıyor
  - varyant ebeveynden gerçekten farklı çıktı veriyor (plasebo değil)
  - param sayıları
  - DFT ayrıştırma: mevsim + kalan = girdi
Argümanlar rakip_kos.py ile AYNI yoldan kurulur (tslib_varsayilan + protokol.json + VERI).
Kullanım (WS kökünden):  PYTHONUTF8=1 python varyantlar/_kontrol/sekil_kontrol.py
"""
import importlib.util, json, os, sys
from pathlib import Path

import torch

WS = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("rakip_kos", WS / "scripts" / "rakip_kos.py")
rk = importlib.util.module_from_spec(spec); spec.loader.exec_module(rk)   # sys.path'e TSLib + WS ekler
torch.set_num_threads(2)
PROT = json.loads((WS / "scripts" / "protokol.json").read_text(encoding="utf-8"))


def args_kur(model, H, setler=()):
    a = rk.tslib_varsayilan()
    for k, v in PROT[f"{model}|ETTh1|{H}"].items():
        if not k.startswith("_"):
            setattr(a, k, rk.deger(v))
    a.data, a.freq, a.pred_len, a.num_workers = "ETTh1", "h", H, 0
    kw = {}
    for s in setler:
        k, v = s.split("=", 1)
        if k in ("patch_len", "stride"):
            kw[k] = rk.deger(v)
        setattr(a, k, rk.deger(v))
    return a, kw


def kur(sinif_yolu, model, H, setler=(), tohum=0):
    a, kw = args_kur(model, H, setler)
    torch.manual_seed(tohum)
    if sinif_yolu:
        mod, s = sinif_yolu.split(":"); M = getattr(importlib.import_module(mod), s)
    else:
        M = importlib.import_module(f"models.{model}").Model
    return M(a, **kw).float(), a


def girdi(a, B=2, tohum=1):
    g = torch.Generator().manual_seed(tohum)
    x = torch.randn(B, a.seq_len, a.enc_in, generator=g).cumsum(1) * 0.1 + 0.5   # kaymalı, trendli
    xm = torch.randn(B, a.seq_len, 4, generator=g)                                 # timeF, freq h → 4 öznitelik
    dec = torch.zeros(B, a.label_len + a.pred_len, a.enc_in)
    dm = torch.randn(B, a.label_len + a.pred_len, 4, generator=g)
    return x, xm, dec, dm


def say(m):
    return sum(p.numel() for p in m.parameters() if p.requires_grad)


SONUC, HATA = [], []


def kontrol(ad, sinif, model, H, setler=(), ebeveyn_sinif=None, ebeveyn_setler=(), ayni_param=False):
    try:
        v, a = kur(sinif, model, H, setler)
        e, _ = kur(ebeveyn_sinif, model, H, ebeveyn_setler)
        v.eval(); e.eval()
        x, xm, dec, dm = girdi(a)
        with torch.no_grad():
            yv = v(x.clone(), xm, dec, dm)[:, -H:, :]; ye = e(x.clone(), xm, dec, dm)[:, -H:, :]
        assert tuple(yv.shape) == (2, H, a.enc_in), f"şekil {tuple(yv.shape)}"
        assert torch.isfinite(yv).all(), "sonlu değil"
        fark = (yv - ye).abs().max().item()
        assert fark > 1e-6, f"PLASEBO: ebeveynle aynı çıktı (max|Δ|={fark})"
        v.train(); out = v(x.clone(), xm, dec, dm)[:, -H:, :]; out.pow(2).mean().backward()
        gr = sum(p.grad.abs().sum().item() for p in v.parameters() if p.grad is not None)
        assert gr > 0, "gradyan yok"
        pv, pe = say(v), say(e)
        if ayni_param:
            assert pv == pe, f"param farklı {pv} vs {pe}"
        SONUC.append(f"OK  {ad:42s} H={H:<4d} çıktı {tuple(yv.shape)}  param {pv:>9,d} (ebeveyn {pe:,d}, Δ {pv - pe:+,d})  max|Δçıktı| {fark:.3g}")
    except Exception as ex:
        HATA.append(f"HATA {ad} H={H}: {type(ex).__name__}: {ex}")


for H in (96, 192, 336, 720):
    kontrol("H01 PatchTST+MA25", "varyantlar.ayristirma:Model", "PatchTST", H)
    kontrol("H02 iTransformer+MA25", "varyantlar.ayristirma:Model", "iTransformer", H)
    kontrol("H04 iTransformer norm kapalı", "varyantlar.revin_kapali:Model", "iTransformer", H, ayni_param=True)
    kontrol("H06 PatchTST+DFT5", "varyantlar.ayristirma:Model", "PatchTST", H, ("ayristirma=dft", "ayr_top_k=5"))
    kontrol("H06 iTransformer+DFT5", "varyantlar.ayristirma:Model", "iTransformer", H, ("ayristirma=dft", "ayr_top_k=5"))
    for P, S in ((8, 4), (24, 12), (32, 16)):
        kontrol(f"H03 PatchTST P{P}/S{S}", None, "PatchTST", H, (f"patch_len={P}", f"stride={S}"))

# H04 ilklendirme eşitliği (alt sınıf → aynı tohumda aynı ağırlıklar)
v, _ = kur("varyantlar.revin_kapali:Model", "iTransformer", 96); e, _ = kur(None, "iTransformer", 96)
esit = all(torch.equal(p, q) for p, q in zip(v.state_dict().values(), e.state_dict().values()))
(SONUC if esit else HATA).append(f"{'OK ' if esit else 'HATA'} H04 ilk ağırlıklar ebeveynle bit-bit aynı: {esit}")

# DFT ayrıştırma tutarlılığı
from varyantlar.ayristirma import DFTAyristirma
x = torch.randn(3, 96, 7).cumsum(1)
m, t = DFTAyristirma(5)(x)
hata = (m + t - x).abs().max().item(); ort_m = m.mean(1).abs().max().item()
ok = hata < 1e-4 and ort_m < 1e-4
(SONUC if ok else HATA).append(f"{'OK ' if ok else 'HATA'} DFT: mevsim+kalan=girdi (max hata {hata:.2e}); mevsim ortalaması≈0 ({ort_m:.2e})")

print(f"torch {torch.__version__} · cihaz CPU (GPU kullanılmadı)")
print("\n".join(SONUC))
if HATA:
    print("\n".join(HATA)); sys.exit(1)
print(f"\nTÜMÜ GEÇTİ ({len(SONUC)} kontrol)")
