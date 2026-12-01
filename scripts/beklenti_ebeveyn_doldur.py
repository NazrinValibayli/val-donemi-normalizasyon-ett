# -*- coding: utf-8 -*-
"""beklenti_ebeveyn_doldur.py — ön-kayıtlı GÖRELİ aralık kurallarını (kural["_goreli"]) ebeveyn koşumlarının
ölçülmüş val_mse ortalamasıyla sayısallaştırır. Yalnız EBEVEYN değerlerine bakar; varyant sonucu görmez.

Neden: beklenti_kontrol.py yalnız aynı kuyruktaki koşumları gruplar; ebeveynler başka kuyrukta (k3-etth1)
olduğundan yon_vs/tavan(referans) kuralları çalışmaz. Çarpanlar kartlarda ön-kayıtlıdır; bu betik onları değiştirmez.

Kullanım (WS kökünden, k3 bittikten SONRA, varyant kuyruğu BAŞLAMADAN ÖNCE):
  python scripts/beklenti_ebeveyn_doldur.py --kok . --kuyruk k4-tur1 [--kuru]
Güvenlik: hedef kuyruğa ait damgalı/başlamış koşum varsa reddeder (M1: koşum sonrası beklenti yazılmaz).
Eksik ebeveyn (tohum eksik / rc≠0) → o kural yer tutucuda kalır ve rapor edilir; çıkış kodu 1.
"""
import argparse, json, sys
from datetime import datetime
from pathlib import Path
from statistics import mean

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def kosumlar(kok):
    for d in (kok / "runs").glob("*/"):
        c = d / "config.json"
        if c.exists():
            yield d, json.loads(c.read_text(encoding="utf-8"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kok", required=True); p.add_argument("--kuyruk", required=True)
    p.add_argument("--kuru", action="store_true", help="dosyaya yazma, yalnız göster")
    a = p.parse_args()
    kok = Path(a.kok).resolve()
    bp = kok / "kuyruk" / f"{a.kuyruk}.beklenti.json"
    B = json.loads(bp.read_text(encoding="utf-8"))
    metrik = B["metrik"]

    basladi = [d.name for d, c in kosumlar(kok) if c.get("kuyruk") == a.kuyruk]
    if basladi:
        sys.exit(f"RED: '{a.kuyruk}' kuyruğunun koşumları zaten var ({len(basladi)}) — beklenti artık değiştirilemez (M1)")

    ebv = {}  # (kuyruk, varyant) -> {seed: değer}
    for d, c in kosumlar(kok):
        dn = d / ".done"
        if not dn.exists():
            continue
        j = json.loads(dn.read_text(encoding="utf-8"))
        if j.get("rc") == 0 and j.get("metrics") and metrik in j["metrics"]:
            ebv.setdefault((c.get("kuyruk"), c["varyant"]), {})[str(c["seed"])] = float(j["metrics"][metrik])

    eksik, dolu = [], []
    for asama, blok in B["asama"].items():
        for r in blok.get("kurallar", []):
            g = r.get("_goreli")
            if not g:
                continue
            # k3-etth1 bellek baskısıyla iki kez bölündü → devam kuyrukları (k3-etth1-devam, -devam2) aynı ebeveyn ailesidir
            vals = {}
            for (kq, v), sv in ebv.items():
                if v == g["ebeveyn"] and kq and (kq == g["ebeveyn_kuyruk"] or kq.startswith(g["ebeveyn_kuyruk"] + "-devam")):
                    vals.update(sv)
            ss = [vals[s] for s in g["tohumlar"] if s in vals]
            if len(ss) != len(g["tohumlar"]):
                eksik.append(f"aşama {asama} {r['varyant']}: ebeveyn {g['ebeveyn']} tohumlar {g['tohumlar']} → bulunan {sorted(vals)}")
                continue
            m = mean(ss)
            r["alt"], r["ust"] = round(g["alt_carpan"] * m, 5), round(g["ust_carpan"] * m, 5)
            g["ebeveyn_ort"], g["ebeveyn_degerler"] = round(m, 6), {s: round(vals[s], 6) for s in g["tohumlar"]}
            g["dolduruldu"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            dolu.append(f"aşama {asama} {r['varyant']:45s} ebeveyn ort {m:.5f} → [{r['alt']}, {r['ust']}]")
    print("\n".join(dolu) or "doldurulan kural yok")
    if eksik:
        print("EKSİK (yer tutucuda kaldı):\n  " + "\n  ".join(eksik))
    if not a.kuru:
        bp.write_text(json.dumps(B, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"yazıldı: {bp}")
    return 1 if eksik else 0


if __name__ == "__main__":
    sys.exit(main())
