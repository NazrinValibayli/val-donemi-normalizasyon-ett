# -*- coding: utf-8 -*-
"""k5_ozet.py — H04c/H04b K5 özeti: iTransformer ± normalizasyon, veri × ufuk, val ve test göreli Δ.

Kullanım (WS kökünden): python scripts/k5_ozet.py [--md sonuclar/k5-ozet.md]
Yalnız rc=0 ve metrics içeren koşumlar sayılır. ETTh1 ebeveyni k3 koşumlarıdır; varyant test değerleri
`h04-...-etth1-<H>-test` (K5 yeniden koşumu) satırlarından gelir.
"""
import argparse, json, sys
from pathlib import Path
from statistics import mean, stdev

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
VERI = ["etth1", "etth2", "ettm1", "ettm2", "weather"]
# iTransformer makalesi Tablo 10 (test MSE) — replikasyon kontrolü (H04c kartı)
CIPA = {("etth2", 96): 0.297, ("etth2", 720): 0.427, ("ettm1", 96): 0.334, ("ettm1", 720): 0.491,
        ("ettm2", 96): 0.180, ("ettm2", 720): 0.412, ("weather", 96): 0.174, ("weather", 720): 0.358,
        ("etth1", 96): 0.386, ("etth1", 720): 0.503}


def topla(kok):
    d = {}
    for c in (kok / "runs").glob("*/config.json"):
        cfg = json.loads(c.read_text(encoding="utf-8"))
        dn = c.parent / ".done"
        if not dn.exists():
            continue
        j = json.loads(dn.read_text(encoding="utf-8"))
        if j.get("rc") != 0 or not j.get("metrics"):
            continue
        d.setdefault(cfg["varyant"], {})[str(cfg["seed"])] = j["metrics"]
    return d


def ort(ss, k):
    v = [m[k] for m in ss.values() if k in m]
    return (mean(v), stdev(v) if len(v) > 1 else 0.0, len(v)) if v else (None, None, 0)


def main():
    p = argparse.ArgumentParser(); p.add_argument("--kok", default="."); p.add_argument("--md", default="sonuclar/k5-ozet.md")
    a = p.parse_args(); kok = Path(a.kok).resolve(); D = topla(kok)
    sat = ["| Veri | H | Ebeveyn val | Normsuz val | Δ val | Ebeveyn test | Normsuz test | Δ test | n (eb/var) | Çıpa test (±%10) |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    ozet = {}
    for v in VERI:
        for H in (96, 720):
            eb = D.get(f"itransformer-{v}-{H}-rakip-test", {})
            var = D.get(f"h04-itransformer-revin-kapali-{v}-{H}" + ("-test" if v == "etth1" else ""), {})
            ev, _, ne = ort(eb, "val_mse"); vv, _, nv = ort(var, "val_mse")
            et, ets, _ = ort(eb, "test_mse"); vt, vts, _ = ort(var, "test_mse")
            dv = (vv / ev - 1) if ev and vv else None; dt = (vt / et - 1) if et and vt else None
            c = CIPA.get((v, H)); cip = "—" if not (c and et) else f"{c} {'✔' if abs(et / c - 1) <= 0.10 else '✖'} ({et / c - 1:+.1%})"
            f = lambda x, s=None: "—" if x is None else (f"{x:.4f}" + (f" ± {s:.4f}" if s else ""))
            g = lambda x: "—" if x is None else f"**{x:+.1%}**"
            sat.append(f"| {v} | {H} | {f(ev)} | {f(vv)} | {g(dv)} | {f(et, ets)} | {f(vt, vts)} | {g(dt)} | {ne}/{nv} | {cip} |")
            ozet[(v, H)] = (dv, dt, ne, nv)
    yeni = [v for v in VERI if v != "etth1"]
    tam = [v for v in yeni if all(ozet[(v, H)][2] >= 3 and ozet[(v, H)][3] >= 3 for H in (96, 720))]
    k720 = [v for v in tam if (ozet[(v, 720)][0] or 0) < 0 and (ozet[(v, 720)][1] or 0) < 0]
    azal = [v for v in tam if ozet[(v, 720)][0] is not None and ozet[(v, 96)][0] is not None and ozet[(v, 720)][0] < ozet[(v, 96)][0]]
    if len(tam) < 4:
        karar = f"EKSİK — 3/3 tohumu tamam veri seti {len(tam)}/4"
    elif len(k720) >= 3:
        karar = f"DOĞRULANDI (genel): Δ_val(720)<0 ve Δ_test(720)<0 → {len(k720)}/4 ({', '.join(k720)})"
    elif len(azal) >= 3:
        karar = f"KISMİ: Δ(720)<Δ(96) {len(azal)}/4; Δ(720)<0 yalnız {len(k720)}/4 → 'yarar ufukla azalır'"
    else:
        karar = f"RED: Δ(720)<Δ(96) yalnız {len(azal)}/4 → H04b ETTh1'e özgü"
    md = ["# K5 özeti — iTransformer ± örnek-içi normalizasyon (H04b/H04c)", "",
          "Δ = normsuz / ebeveyn − 1 (3-tohum ort.; negatif = normalizasyonu kapatmak iyi).", ""] + sat + \
         ["", f"**H04c kararı (ön-kayıtlı ölçüt):** {karar}", ""]
    out = kok / a.md; out.write_text("\n".join(md), encoding="utf-8"); print("\n".join(md)); print("yazıldı:", out)


if __name__ == "__main__":
    main()
