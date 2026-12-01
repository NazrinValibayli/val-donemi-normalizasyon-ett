# -*- coding: utf-8 -*-
"""revin_kapali.py — H04: TSLib iTransformer, örnek-içi ortalama/std normalizasyonu KALDIRILMIŞ.

Ebeveynden tek fark: models/iTransformer.py forecast() satır 52–55 (normalize) ve 65–66 (geri-normalize) yok.
Mimari, parametreler, ilklendirme sırası ebeveynle aynı (alt sınıf; __init__ değişmez → aynı tohumda aynı ağırlıklar).
Neden alt sınıf: pinli TSLib run.py'de --use_norm var ama iTransformer.py onu okumaz → `--set use_norm=0` sessiz plasebo olur.
"""
from models.iTransformer import Model as _iTransformer


class Model(_iTransformer):
    def forecast(self, x_enc, x_mark_enc, x_dec, x_mark_dec):
        _, _, N = x_enc.shape
        enc_out = self.enc_embedding(x_enc, x_mark_enc)
        enc_out, attns = self.encoder(enc_out, attn_mask=None)
        return self.projection(enc_out).permute(0, 2, 1)[:, :, :N]
