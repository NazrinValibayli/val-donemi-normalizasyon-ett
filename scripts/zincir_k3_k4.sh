#!/usr/bin/env bash
# K3 devam2 kuyruğu TAM başarıyla biterse: k4-tur1 ebeveyn sınırlarını doldur ve k4-tur1'i kademeli başlat.
# Başarısız/durdurulmuşsa hiçbir şey başlatmaz (şef karar verir).
set -u
cd "$(dirname "$0")/.."
PY=D:/yzml/envs/ts1/Scripts/python.exe
SK=../../.claude/skills/konudan-makale/scripts
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
until grep -qE "KUYRUK-(BİTTİ|DURDU) k3-etth1-devam4 " runs/BILDIRIM.log; do sleep 60; done
satir=$(grep -E "KUYRUK-(BİTTİ|DURDU) k3-etth1-devam4 " runs/BILDIRIM.log | tail -1)
echo "ZINCIR k3 sonu: $satir"
if ! echo "$satir" | grep -qE "basarili=1/1" || echo "$satir" | grep -q DURDURULDU; then
  echo "ZINCIR-DUR k3-etth1-devam4 tam başarılı değil — k4-tur1 BAŞLATILMADI"; exit 2
fi
$PY scripts/beklenti_ebeveyn_doldur.py --kok . --kuyruk k4-tur1 | tee runs/zincir_doldur.log
if grep -q "EKSİK" runs/zincir_doldur.log; then echo "ZINCIR-DUR ebeveyn eksik — k4-tur1 BAŞLATILMADI"; exit 3; fi
echo "ZINCIR k4-tur1 başlıyor"
exec $PY $SK/kuyruk.py --kok . kos k4-tur1 --kademeli --paralel 1
