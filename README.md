# CLASSIC-CGAN-MNIST

Classic Conditional GAN berbasis MLP untuk generasi digit MNIST berdasarkan label kelas, menggunakan Python dan PyTorch.

## Environment aktif

Pengembangan dan eksekusi lokal melalui **VS Code**, dibantu **Zoo Code**, pada **Windows 11**, menggunakan virtual environment khusus proyek **`.venv`**.

**VS Code → Local `.venv` → MNIST Dataset → cGAN Model → Training → Evaluation → Local Outputs.**

Strategi Google Colab dibatalkan; Google Drive bukan dependency. Tidak ada workflow cloud atau path `/content/` yang diperlukan. `notebooks/colab_training.ipynb` merupakan artefak strategi lama, bukan entry point aktif; file tersebut tidak diubah pada Phase A dan akan direview terpisah.

**Status aktual:** Data pipeline, model MLP, training loop, checkpoint/resume, dan evaluasi telah diimplementasikan. Environment `.venv` diperbaiki dan PyTorch `2.14.1+cu132` berhasil menjalankan operasi tensor pada RTX 3050. Smoke training satu epoch dan baseline 20 epoch telah dijalankan pada GPU.

Penyempurnaan lanjutan:

- Resume GPU-ke-CPU didukung dengan validasi konfigurasi model dan hyperparameter inti.
- Artifact metrics fresh run tidak menumpuk rerun lama.
- Checkpoint save/load dan mismatch konfigurasi memiliki pengujian otomatis.
- Plot loss dapat dibuat ulang dari metrics tanpa bergantung pada objek history lama.
- Lanjutan terkontrol 30 epoch tersimpan terpisah pada `outputs/runs/optimized-30/`.

## Model dan baseline

- MNIST: digit 0–9, grayscale 1 channel, 28 × 28, normalisasi `[-1, 1]`.
- Generator: noise 100 + one-hot label 10 → 110 → Linear 256 → BatchNorm → ReLU → Linear 512 → BatchNorm → ReLU → Linear 784 → Tanh → `[B, 1, 28, 28]`.
- Discriminator: flattened image 784 + one-hot label 10 → 794 → Linear 512 → LeakyReLU → Linear 256 → LeakyReLU → Linear 1 → logits `[B, 1]`.
- Loss: `BCEWithLogitsLoss`, tanpa sigmoid tambahan pada output Discriminator.
- Latent dimension 100; learning rate 0.0002; batch size 128; epochs 20; Adam betas `(0.5, 0.999)`; seed 42.
- Fake image di-detach saat update Discriminator. Saat update Generator, gradient tetap mengalir melalui Discriminator ke Generator; update optimizer dipisahkan.

Arsitektur, tensor, dan baseline tidak diubah oleh pergantian environment. Perubahan hyperparameter memerlukan persetujuan dan pencatatan.

## Persiapan lokal — menunggu persetujuan tahap berikutnya

1. Periksa path interpreter yang benar-benar dipilih VS Code dan cocokkan `sys.executable` serta versi pada eksekusi VS Code dan integrated terminal. Jangan menganggap Python pada PATH atau Python 3.13.2 yang pernah dilaporkan sebagai interpreter aktif.
2. Inventaris instalasi Python/arsitektur interpreter dan GPU/driver NVIDIA. Cek pasangan Python–PyTorch–Torchvision dan wheel Windows melalui [selector resmi PyTorch](https://pytorch.org/get-started/locally/). Jangan pin versi spekulatif.
3. Presentasikan perintah instalasi lengkap dan minta izin sebelum membuat `.venv`, mengganti interpreter, atau memasang paket. Jangan memodifikasi Python global.
4. Setelah disetujui, gunakan `.venv\Scripts\python.exe` untuk eksekusi dan `-m pip` agar paket terisolasi. Jangan membuat environment pada Phase A.
5. Verifikasi import, versi, `torch.cuda.is_available()`, dan operasi tensor GPU nyata yang disinkronkan. Target RTX 3050 Laptop/VRAM sekitar 4 GB adalah konteks yang dilaporkan, bukan hasil verifikasi sesi ini. Jangan memasang CUDA Toolkit arbitrer.
6. Jika CUDA tidak tersedia, gunakan CPU dengan peringatan dan catat alasan/device. Jangan mengurangi batch size atau mengubah baseline tanpa izin; ukur kebutuhan memori dahulu.

Untuk menjalankan baseline:

```powershell
.\.venv\Scripts\python.exe -m src.train --epochs 20 --batch-size 128 --seed 42 --learning-rate 0.0002 --device cuda --run-id baseline
```

Untuk memuat checkpoint terbaru pada konfigurasi yang sama:

```powershell
.\.venv\Scripts\python.exe -m src.train --epochs 20 --batch-size 128 --seed 42 --learning-rate 0.0002 --device cuda --run-id baseline --resume outputs\runs\baseline\checkpoints\latest.pt
```

Jangan menggunakan notebook Colab lama sebagai pengganti workflow lokal.

## Struktur target dan path lokal

Struktur berikut merupakan kontrak rancangan, bukan klaim semua folder/modul sudah dibuat:

```text
CLASSIC-CGAN-MNIST/
├── .roo/rules/
├── .venv/                  # Setelah izin; tidak dilacak Git
├── docs/
├── notebooks/              # Artefak Colab lama, tidak aktif
├── dataset/
├── src/
│   ├── models/
│   ├── data/
│   ├── training/
│   └── evaluation/
├── outputs/
│   ├── checkpoints/
│   ├── generated_images/
│   ├── plots/
│   └── metrics/
├── requirements.txt
└── README.md
```

Gunakan path relatif terhadap root proyek yang ditentukan eksplisit atau konfigurasi; jangan hardcode lokasi laptop atau mengandalkan working directory yang tidak diperiksa. Implementasi mendatang membuat direktori output otomatis dan memisahkan artefak per run ID. MNIST diunduh melalui API dataset resmi ke storage lokal setelah izin. Source modular berada di `src/`, bukan diduplikasi dalam notebook. Dataset, `.venv`, artefak besar, dan rahasia tidak untuk GitHub; tidak ada perubahan konfigurasi Git pada Phase A.

## Checkpoint lokal dan resume

- Latest setiap epoch selesai.
- Checkpoint berkala setiap 5 epoch; pertahankan seluruh checkpoint berkala baseline.
- Simpan state Generator, Discriminator, kedua optimizer, completed epoch/global step, konfigurasi, dan state RNG serta fixed noise/labels bila digunakan.
- Resume dari checkpoint valid dan lanjutkan epoch berikutnya; validasi schema, konfigurasi, tensor, dan device. Dukung pemetaan GPU-ke-CPU.
- Tulis file sementara pada filesystem lokal yang sama, verifikasi sebelum mengganti latest, dan pertahankan checkpoint valid sebelumnya saat gagal. Disk penuh/izin ditolak/file rusak harus dilaporkan; jangan dianggap sukses.
- Muat hanya checkpoint tepercaya dengan state dict dan restricted loading yang didukung.
- Baseline 20 epoch menghasilkan artefak pada `outputs/runs/baseline/`; smoke test GPU dan resume latest telah diuji.

## Dokumentasi dan batas Phase A

- [Master prompt](docs/MASTER_PROMPT.md): rancangan dan workflow.
- [Log eksperimen](docs/EXPERIMENT_LOG.md): template runtime lokal dan hasil aktual; belum ada hasil eksperimen.
- [Log interaksi](docs/LLM_INTERACTION_LOG.md): sejarah keputusan dan pembatalan Colab secara append-only.
- Rules `.roo/rules/` mengatur implementasi bertahap, persetujuan, tensor, debugging, dan kepatuhan akademik.

Phase A tidak mengubah source Python, `requirements.txt`, notebook, draft log, runtime, dependency, atau konfigurasi Git; tidak membuat `.venv`, mengunduh MNIST, atau menjalankan training. Langkah berikutnya adalah audit interpreter dan hardware lokal secara baca-saja, lalu proposal instalasi untuk persetujuan terpisah.
