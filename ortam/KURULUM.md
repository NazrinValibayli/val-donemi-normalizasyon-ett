# Ortam Kurulumu — 5.4 (hedef A: bu makine, GPU)

Ölçüm: `env/ortam-yerel.md` (rc=0). Makine: Intel i5-1035G1 · 7.8 GB RAM · NVIDIA GeForce MX330 2 GB (Pascal, sm_61) · sürücü 516.40 · Windows 10.

## Neden torch 2.0.1+cu117?
Sürücü 516.40 en fazla CUDA 11.7 çalışma zamanını destekler; cu118/cu121 tekerlekleri ≥520/≥530 sürücü ister.
torch 2.0.1, cu117 tekerleği olan ve Python 3.11'i destekleyen son sürümdür; sm_61 (MX330) derlemede vardır.
Sürücü güncellenirse daha yeni torch kullanılabilir — ama baseline ve varyantlar aynı ortamda koşulmalıdır (hedef değişirse baseline yeniden koşulur).

## Komutlar (kopyala-çalıştır, Git Bash)
```bash
# C: diski dar (~5.8 GB) → ortam ve önbellek D:'de
export UV_CACHE_DIR='D:\yzml\uv-cache' UV_PYTHON_INSTALL_DIR='D:\yzml\uv-python'
cd /d/yzml/envs && ~/.local/bin/uv.exe venv ts1 -p 3.11
PY=D:/yzml/envs/ts1/Scripts/python.exe
~/.local/bin/uv.exe pip install --python $PY "numpy<2" "pandas<2.3" scipy scikit-learn matplotlib einops tqdm sympy PyWavelets pymupdf patool reformer-pytorch==1.4.4 local-attention
# reformer-pytorch PyPI'dan CPU torch çeker → CUDA torch'u ÜSTÜNE kur (sıra önemli)
~/.local/bin/uv.exe pip install --python $PY "torch==2.0.1" --index-url https://download.pytorch.org/whl/cu117 --reinstall-package torch --link-mode copy
$PY -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
$PY -m pip freeze > env/requirements.lock   # (uv pip freeze --python $PY)
```

## Doğrulama çıktısı
(torch kurulumu bitince buraya yapıştırılır)
```
2.0.1+cu117 True NVIDIA GeForce MX330 (6, 1)
```
Ek pinler (numpy<2 zorunlu — torch 2.0.1 numpy 1 ABI): `huggingface_hub<1 sktime "datasets<3" "pyarrow<19" "fsspec<2024.7"` (TSLib data_loader içe aktarımları için).
Not: "Microsoft Visual C++ Redistributable is not installed" uyarısı torch içe aktarımında görünür; CUDA çalışıyor, etkisiz.
