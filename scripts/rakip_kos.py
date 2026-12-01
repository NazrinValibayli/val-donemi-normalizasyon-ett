# -*- coding: utf-8 -*-
"""rakip_kos.py — TSLib (@4e938a1) modellerini resmî protokolle koşturan köprü.

Rakip koduna dokunmaz: TSLib'in run.py argüman varsayılanlarını, data_provider'ını ve
models/* sınıflarını İÇE AKTARIR; eğitim döngüsü exp_long_term_forecasting.train ile birebir
aynıdır (Adam, MSE, lradj type1, erken durdurma = val batch-ortalama kaybı, patience 3), iki farkla:
  1. Eğitim boyunca TEST kümesi hiç yüklenmez/değerlendirilmez (test kilidi, M4). TSLib her epokta
     test kaybını yazdırır; burada yazdırılmaz.
  2. Tohum gerçekten uygulanır (TSLib run.py fix_seed=2021'e sabitliyor, --seed yalnız augmentasyonda).
Hiperparametreler scripts/protokol.json'dan (resmî .sh betiklerinden çıkarılmış) gelir.

Kullanım:
  python rakip_kos.py --model PatchTST --veri ETTh1 --ufuk 96 --seed 2021 --out {RUN_DIR}/metrics.json
     [--set patch_len=24 --set stride=12 ...] [--model-modul varyantlar.x:Model] [--kayip mse|mae|huber]
     [--max-epoch N] [--max-batch N]  (yalnız duman testi)  [--test-kilidi-ac]  (yalnız K5)
"""
import argparse, importlib, json, os, random, re, sys, time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

WS = Path(__file__).resolve().parents[1]
TSLIB = WS / "rakip" / "TSLib"
sys.path.insert(0, str(TSLIB))
sys.path.insert(0, str(WS))
sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

VARYANT_ANAHTARLARI = {"ayristirma", "ayr_top_k", "omurga"}  # varyantlar/*.py configs anahtarları

VERI = {
    "ETTh1": ("ETTh1", "ETT-small", "ETTh1.csv", "h"),
    "ETTh2": ("ETTh2", "ETT-small", "ETTh2.csv", "h"),
    "ETTm1": ("ETTm1", "ETT-small", "ETTm1.csv", "t"),
    "ETTm2": ("ETTm2", "ETT-small", "ETTm2.csv", "t"),
    "weather": ("custom", "weather", "weather.csv", "t"),
}


def tslib_varsayilan():
    """TSLib run.py'deki argparse tanımlarını çalıştırıp varsayılanları alır (rakip dosyası değişmez)."""
    kaynak = (TSLIB / "run.py").read_text(encoding="utf-8")
    bas = kaynak.index("parser = argparse.ArgumentParser")
    son = kaynak.index("args = parser.parse_args()")
    govde = "\n".join(s[4:] if s.startswith("    ") else s for s in kaynak[bas:son].splitlines())
    ns = {"argparse": argparse}
    exec(govde, ns)
    return ns["parser"].parse_args(["--task_name", "long_term_forecast", "--is_training", "1",
                                    "--model_id", "x", "--model", "x", "--data", "x"])


def deger(v):
    if isinstance(v, bool):
        return v
    for f in (int, float):
        try:
            return f(v)
        except (TypeError, ValueError):
            pass
    return v


def tohum(s):
    random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def ileri(model, args, bx, by, bxm, bym, dev):
    bx, bxm, bym = bx.float().to(dev), bxm.float().to(dev), bym.float().to(dev)
    by = by.float()
    dec = torch.zeros_like(by[:, -args.pred_len:, :]).float()
    dec = torch.cat([by[:, :args.label_len, :], dec], dim=1).float().to(dev)
    out = model(bx, bxm, dec, bym)
    return out[:, -args.pred_len:, :], by[:, -args.pred_len:, :].to(dev)


def degerlendir(model, args, loader, dev, kriter, tahmin_tut=False):
    """Döner: (batch-ortalama kayıp [TSLib vali() ile aynı], tam MSE, tam MAE, adım/kanal hataları, tahminler)."""
    model.eval()
    kayiplar, se_adim, ae_adim, se_kanal, n = [], None, None, None, 0
    tah, ger = [], []
    with torch.no_grad():
        for bx, by, bxm, bym in loader:
            p, t = ileri(model, args, bx, by, bxm, bym, dev)
            kayiplar.append(kriter(p, t).item())
            e = (p - t)
            se = (e ** 2).double(); ae = e.abs().double()
            se_adim = se.sum((0, 2)) if se_adim is None else se_adim + se.sum((0, 2))
            ae_adim = ae.sum((0, 2)) if ae_adim is None else ae_adim + ae.sum((0, 2))
            se_kanal = se.sum((0, 1)) if se_kanal is None else se_kanal + se.sum((0, 1))
            n += p.shape[0]
            if tahmin_tut:
                tah.append(p.cpu().numpy().astype(np.float16)); ger.append(t.cpu().numpy().astype(np.float16))
    model.train()
    C = se_kanal.numel(); H = se_adim.numel()
    mse = (se_adim.sum() / (n * H * C)).item(); mae = (ae_adim.sum() / (n * H * C)).item()
    return (float(np.average(kayiplar)), mse, mae,
            (se_adim / (n * C)).cpu().numpy(), (se_kanal / (n * H)).cpu().numpy(),
            (np.concatenate(tah), np.concatenate(ger)) if tahmin_tut else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--veri", required=True, choices=list(VERI))
    ap.add_argument("--ufuk", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--set", action="append", default=[], help="anahtar=değer (varyant/override)")
    ap.add_argument("--protokol-anahtari", default=None, help="varsayılan: <model>|<veri>|<ufuk>")
    ap.add_argument("--model-modul", default=None, help="varyant sınıfı, örn. varyantlar.ayristirma:Model")
    ap.add_argument("--kayip", default="mse", choices=["mse", "mae", "huber"])
    ap.add_argument("--max-epoch", type=int, default=None)
    ap.add_argument("--max-batch", type=int, default=None)
    ap.add_argument("--test-kilidi-ac", action="store_true")
    a = ap.parse_args()

    out = Path(a.out); run_dir = out.parent; run_dir.mkdir(parents=True, exist_ok=True)
    prot = json.loads((WS / "scripts" / "protokol.json").read_text(encoding="utf-8"))
    anahtar = a.protokol_anahtari or f"{a.model}|{a.veri}|{a.ufuk}"
    if anahtar not in prot:
        sys.exit(f"protokol.json'da kayıt yok: {anahtar}")
    args = tslib_varsayilan()
    for k, v in prot[anahtar].items():
        if not k.startswith("_"):
            setattr(args, k, deger(v))
    data, klasor, dosya, freq = VERI[a.veri]
    args.data, args.root_path, args.data_path = data, str(WS / "data" / klasor) + os.sep, dosya
    args.freq = freq if "freq" not in prot[anahtar] else prot[anahtar]["freq"]
    args.pred_len = a.ufuk
    args.num_workers = 0
    args.seed = a.seed
    model_kw = {}
    for s in a.set:
        k, v = s.split("=", 1)
        if k in ("patch_len", "stride"):  # PatchTST kurucusunun anahtar argümanları
            if args.model != "PatchTST":
                sys.exit(f"--set {k} yalnız PatchTST için geçerli (model={args.model})")
            model_kw[k] = deger(v)
        elif not hasattr(args, k) and k not in VARYANT_ANAHTARLARI:
            sys.exit(f"--set {k}: TSLib argümanı değil — sessizce yok sayılmasın")
        setattr(args, k, deger(v))
    if a.max_epoch:
        args.train_epochs = min(args.train_epochs, a.max_epoch)

    if not torch.cuda.is_available():
        sys.exit("CUDA yok — sessiz CPU düşüşü yasak (hesaplama-hedefi.md §5)")
    dev = torch.device("cuda:0")
    tohum(a.seed)

    from data_provider.data_factory import data_provider
    tr_set, tr_ld = data_provider(args, "train")
    va_set, va_ld = data_provider(args, "val")

    if a.model_modul:
        mod, sinif = a.model_modul.split(":")
        Model = getattr(importlib.import_module(mod), sinif)
    else:
        Model = importlib.import_module(f"models.{args.model}").Model
    model = Model(args, **model_kw).float().to(dev)
    param = sum(p.numel() for p in model.parameters() if p.requires_grad)

    opt = torch.optim.Adam(model.parameters(), lr=args.learning_rate)
    egitim_kriter = {"mse": nn.MSELoss(), "mae": nn.L1Loss(), "huber": nn.HuberLoss(delta=1.0)}[a.kayip]
    val_kriter = nn.MSELoss()  # erken durdurma TSLib'deki gibi val MSE ile (kayıp değişse de)

    from utils.tools import adjust_learning_rate
    en_iyi, en_iyi_durum, sabir, en_iyi_epoch = np.inf, None, 0, 0
    t0 = time.time(); prog = run_dir / "progress.json"; gecmis = []
    torch.cuda.reset_peak_memory_stats()
    for ep in range(args.train_epochs):
        model.train(); kay = []; te = time.time()
        for i, (bx, by, bxm, bym) in enumerate(tr_ld):
            if a.max_batch and i >= a.max_batch:
                break
            opt.zero_grad()
            p, t = ileri(model, args, bx, by, bxm, bym, dev)
            loss = egitim_kriter(p, t)
            if not torch.isfinite(loss):
                sys.exit(f"NaN/inf kayıp (epoch {ep + 1}, batch {i})")
            loss.backward(); opt.step(); kay.append(loss.item())
        vl, vmse, vmae, *_ = degerlendir(model, args, va_ld, dev, val_kriter)
        gecmis.append({"epoch": ep + 1, "train": float(np.mean(kay)), "val_loss": vl, "val_mse": vmse,
                       "sure_sn": round(time.time() - te, 1)})
        print(f"Epoch {ep + 1} | train {np.mean(kay):.5f} | val_loss {vl:.5f} | val_mse {vmse:.5f} | {time.time() - te:.1f}s")
        prog.write_text(json.dumps({"adim": ep + 1, "loss": float(np.mean(kay)), "val_mse": vmse}), encoding="utf-8")
        if vl < en_iyi:  # utils.tools.EarlyStopping: val_loss + delta(0) iyileşmesi
            en_iyi, sabir, en_iyi_epoch = vl, 0, ep + 1
            en_iyi_durum = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            sabir += 1
            if sabir >= args.patience:
                print("Early stopping"); break
        adjust_learning_rate(opt, ep + 1, args)
    sure = time.time() - t0
    if en_iyi_durum is None:
        sys.exit("val kaybı hiç sonlu olmadı — en iyi ağırlık yok")
    model.load_state_dict(en_iyi_durum)

    vl, vmse, vmae, adim, kanal, tv = degerlendir(model, args, va_ld, dev, val_kriter, tahmin_tut=(a.ufuk == 96 or a.veri.startswith("ETTh")))
    H = len(adim); ceyrek = {f"val_mse_adim_q{j + 1}": float(adim[j * H // 4:(j + 1) * H // 4].mean()) for j in range(4)}
    m = {"val_mse": vmse, "val_mae": vmae, **ceyrek, "en_iyi_epoch": en_iyi_epoch,
         "egitim_sure_sn": round(sure, 1), "param_sayisi": param,
         "gpu_bellek_mb": round(torch.cuda.max_memory_allocated() / 2 ** 20, 1),
         "cihaz": f"cuda:0 / {torch.cuda.get_device_name(0)}",
         "alt_grup": {f"kanal_{c}": float(v) for c, v in enumerate(kanal)}}
    if tv is not None:
        np.savez_compressed(run_dir / "preds_val.npz", pred=tv[0], true=tv[1])
    if a.test_kilidi_ac:
        te_set, te_ld = data_provider(args, "test")
        _, tmse, tmae, tadim, tkanal, _ = degerlendir(model, args, te_ld, dev, val_kriter)
        m.update({"test_mse": tmse, "test_mae": tmae, "test_n": len(te_set)})
    (run_dir / "kosum_detay.json").write_text(json.dumps({"anahtar": anahtar, "cli": vars(a),
        "tslib_args": {k: (v if isinstance(v, (int, float, str, bool, type(None), list)) else str(v)) for k, v in vars(args).items()},
        "gecmis": gecmis}, indent=1, ensure_ascii=False), encoding="utf-8")
    out.write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in m.items() if k != "alt_grup"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
