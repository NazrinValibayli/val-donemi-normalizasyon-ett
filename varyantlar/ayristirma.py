# -*- coding: utf-8 -*-
"""ayristirma.py — H01/H02/H06: TSLib omurgası (PatchTST / iTransformer) etrafında seri ayrıştırma sarmalayıcısı.

Ebeveynden tek fark: girdi, ebeveynle AYNI örnek-içi ortalama/std normalizasyonundan sonra
  trend + mevsimsel olarak ayrılır;
    mevsimsel  -> DEĞİŞMEMİŞ TSLib omurgası (configs.model; kendi iç normalizasyonu da aynen çalışır)
    trend      -> kanal-paylaşımlı nn.Linear(seq_len -> pred_len), DLinear başlatması (ağırlık 1/L)
  çıktılar toplanır ve geri-normalize edilir.

Ayrıştırma operatörü (configs üzerinden, `rakip_kos.py --set` ile):
  ayristirma = "ma"  (varsayılan) : TSLib layers.Autoformer_EncDec.series_decomp(moving_avg), k = configs.moving_avg (TSLib vars. 25)
  ayristirma = "dft"              : rFFT'de DC hariç genliği en büyük ayr_top_k (vars. 5) frekans = mevsimsel,
                                    kalan (DC + diğerleri) = trend/kalan. Her örnek × kanal için ayrı seçim.
                                    (TSLib TimeMixer.DFT_series_decomp KULLANILMAZ: freq[0]=0 batch'i sıfırlar, topk kanal ekseninde.)

rakip_kos.py çağrısı: Model(args, **model_kw)   (model_kw: patch_len/stride -> omurgaya aynen geçer)
forward(x_enc, x_mark_enc, x_dec, x_mark_dec) -> [B, pred_len, C]
"""
import importlib

import torch
import torch.nn as nn

from layers.Autoformer_EncDec import series_decomp


class DFTAyristirma(nn.Module):
    def __init__(self, top_k=5):
        super().__init__()
        self.top_k = int(top_k)

    def forward(self, x):  # x: [B, L, C]
        L = x.shape[1]
        xf = torch.fft.rfft(x, dim=1)                      # [B, F, C]
        genlik = xf.abs()
        genlik[:, 0, :] = 0                                # DC bileşeni mevsimsele girmez
        k = min(self.top_k, genlik.shape[1] - 1)
        idx = torch.topk(genlik, k=k, dim=1).indices       # frekans ekseninde, örnek×kanal başına
        maske = torch.zeros_like(genlik, dtype=torch.bool).scatter_(1, idx, True)
        mevsim = torch.fft.irfft(xf * maske, n=L, dim=1)
        return mevsim, x - mevsim                          # (mevsimsel, trend/kalan) — series_decomp ile aynı sıra


class Model(nn.Module):
    def __init__(self, configs, **kw):
        super().__init__()
        self.seq_len, self.pred_len = configs.seq_len, configs.pred_len
        self.omurga_adi = getattr(configs, "omurga", None) or configs.model
        yontem = str(getattr(configs, "ayristirma", "ma")).lower()
        if yontem == "ma":
            self.ayir = series_decomp(int(getattr(configs, "moving_avg", 25)))
        elif yontem == "dft":
            self.ayir = DFTAyristirma(getattr(configs, "ayr_top_k", 5))
        else:
            raise ValueError(f"bilinmeyen ayristirma: {yontem}")
        self.yontem = yontem
        self.omurga = importlib.import_module(f"models.{self.omurga_adi}").Model(configs, **kw)
        self.trend_bas = nn.Linear(self.seq_len, self.pred_len)
        self.trend_bas.weight = nn.Parameter((1 / self.seq_len) * torch.ones([self.pred_len, self.seq_len]))

    def forward(self, x_enc, x_mark_enc, x_dec, x_mark_dec, mask=None):
        # ebeveynle aynı örnek-içi normalizasyon (Non-stationary Transformer / TSLib PatchTST, iTransformer)
        ort = x_enc.mean(1, keepdim=True).detach()
        x = x_enc - ort
        std = torch.sqrt(torch.var(x, dim=1, keepdim=True, unbiased=False) + 1e-5)
        x = x / std
        mevsim, trend = self.ayir(x)
        y_m = self.omurga(mevsim, x_mark_enc, x_dec, x_mark_dec)[:, -self.pred_len:, :]
        y_t = self.trend_bas(trend.permute(0, 2, 1)).permute(0, 2, 1)
        y = y_m + y_t
        return y * std + ort
