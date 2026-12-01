# -*- coding: utf-8 -*-
"""Resmî .sh betiklerinden (model, veri, ufuk) -> argüman sözlüğü çıkarır -> scripts/protokol.json.
Rakip koduna dokunmaz; yalnız okur. Kaynak dosya ve satır her kayda yazılır."""
import json, re, shlex, sys
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
KAYNAKLAR = [
    ("rakip/TSLib/scripts/long_term_forecast/ETT_script/PatchTST_ETTh1.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/ETT_script/PatchTST_ETTh2.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/ETT_script/PatchTST_ETTm1.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/ETT_script/PatchTST_ETTm2.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/Weather_script/PatchTST.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/ETT_script/DLinear_ETTh1.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/ETT_script/TimesNet_ETTh1.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/ETT_script/TimesNet_ETTh2.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/ETT_script/TimesNet_ETTm1.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/ETT_script/TimesNet_ETTm2.sh", None),
    ("rakip/TSLib/scripts/long_term_forecast/Weather_script/TimesNet.sh", None),
    ("rakip/iTransformer-resmi/scripts/multivariate_forecasting/ETT/iTransformer_ETTh1.sh", None),
    ("rakip/iTransformer-resmi/scripts/multivariate_forecasting/ETT/iTransformer_ETTh2.sh", None),
    ("rakip/iTransformer-resmi/scripts/multivariate_forecasting/ETT/iTransformer_ETTm1.sh", None),
    ("rakip/iTransformer-resmi/scripts/multivariate_forecasting/ETT/iTransformer_ETTm2.sh", None),
    ("rakip/iTransformer-resmi/scripts/multivariate_forecasting/Weather/iTransformer.sh", None),
]
ATLA = {"is_training", "root_path", "model_id", "des", "itr", "task_name", "data_path"}
out = {}
for rel, _ in KAYNAKLAR:
    metin = (WS / rel).read_text(encoding="utf-8")
    degisken = dict(re.findall(r"^(\w+)=(\S+)$", metin, re.M))
    for blok in re.findall(r"python -u run\.py(.*?)(?=\n\s*\n|\Z)", metin, re.S):
        blok = blok.replace("\\n", " ")
        for k, v in degisken.items():
            blok = blok.replace("$" + k, v).replace("${" + k + "}", v)
        tok = shlex.split(blok)
        a, i = {}, 0
        while i < len(tok):
            t = tok[i]
            if t.startswith("--"):
                if i + 1 < len(tok) and not tok[i + 1].startswith("--"):
                    a[t[2:]] = tok[i + 1]; i += 2
                else:
                    a[t[2:]] = True; i += 1
            else:
                i += 1
        veri = Path(a["data_path"]).stem if a.get("data") == "custom" else a["data"]
        anahtar = f'{a["model"]}|{veri}|{a["pred_len"]}'
        kayit = {k: v for k, v in a.items() if k not in ATLA}
        kayit["_kaynak"] = rel
        kayit["_data_path"] = a["data_path"]
        out[anahtar] = kayit
(WS / "scripts/protokol.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(out), "kayıt"); [print(k) for k in sorted(out)]
