# LAPORAN AKHIR PROYEK CLASSIC CONDITIONAL GAN MNIST

## 1. Identitas Proyek

- **Nama proyek:** Implementasi Classic Conditional Generative Adversarial Network (cGAN) untuk generasi digit MNIST berdasarkan label kelas.
- **Framework:** Python dan PyTorch.
- **Model:** Multi-Layer Perceptron (MLP).
- **Dataset:** MNIST, 60.000 data training dan 10.000 data testing.
- **Gambar:** grayscale, 1 channel, resolusi 28 x 28.
- **Kelas:** digit 0 sampai 9.
- **Normalisasi:** pixel dari `[0, 1]` ke `[-1, 1]`.
- **Environment:** Windows 11, VS Code, `.venv` lokal.
- **Status:** implementasi, training baseline, checkpoint, resume, visualisasi, dan dokumentasi telah dijalankan.

## 2. Pembagian Tugas Kelompok

| Nama | Posisi | Tanggung Jawab |
|---|---|---|
| Nandana Tsany Farrel Arkananta | 2311102143 | Prompt Engineer & LLM Navigator | Prompt, keputusan arsitektur, review, dan integrasi |
| Adam Faizal | 2311102088 | Data Pipeline & Preprocessing Engineer | MNIST, preprocessing, DataLoader, tensor, dan pengujian data |
| Adam Nur Cahya Putera | 2311102118 | Training Loop & Hyperparameter Tuning Engineer | Training loop, loss, optimizer, eksperimen, dan tuning |
| Muhammad Raihan Wicaksono Sasongko | 2311102116 | Lead Documentarian & Error Handler | Dokumentasi interaksi, error, solusi, hasil eksperimen, dan laporan akhir |


## 3. Arsitektur Model

### 3.1 Generator

Generator menerima:

- Noise acak berukuran `[B, 100]`.
- One-hot label berukuran `[B, 10]`.

Alur:

```text
[B, 100] noise + [B, 10] label
-> [B, 110]
-> Linear 256 -> BatchNorm -> ReLU
-> Linear 512 -> BatchNorm -> ReLU
-> Linear 784 -> Tanh
-> [B, 1, 28, 28]
```

Implementasi berada pada [generator.py](../src/models/generator.py).

### 3.2 Discriminator

Discriminator menerima:

- Gambar berukuran `[B, 1, 28, 28]` yang di-flatten menjadi `[B, 784]`.
- One-hot label berukuran `[B, 10]`.

Alur:

```text
[B, 784] gambar + [B, 10] label
-> [B, 794]
-> Linear 512 -> LeakyReLU(0.2)
-> Linear 256 -> LeakyReLU(0.2)
-> Linear 1
-> logits [B, 1]
```

Implementasi berada pada [discriminator.py](../src/models/discriminator.py).

### 3.3 Konfigurasi Baseline

| Konfigurasi | Nilai |
|---|---|
| Latent dimension | 100 |
| Jumlah kelas | 10 |
| Ukuran gambar | 28 x 28 |
| Batch size | 128 |
| Epoch baseline | 20 |
| Learning rate | 0.0002 |
| Adam betas | `(0.5, 0.999)` |
| Random seed | 42 |
| Loss | `BCEWithLogitsLoss` |
| Device aktual | CUDA |

## 4. Implementasi

File utama yang digunakan:

| Modul | Lokasi | Fungsi |
|---|---|---|
| Konfigurasi | [config.py](../src/config.py) | Parameter baseline dan direktori output |
| Data pipeline | [mnist.py](../src/data/mnist.py) | Download, transformasi, DataLoader, dan validasi |
| Generator | [generator.py](../src/models/generator.py) | Generasi gambar dari noise dan label |
| Discriminator | [discriminator.py](../src/models/discriminator.py) | Klasifikasi real/fake dengan label |
| Training loop | [loop.py](../src/training/loop.py) | Update model, loss, dan metrics |
| Checkpoint | [checkpoint.py](../src/training/checkpoint.py) | Penyimpanan dan pemuatan checkpoint |
| Visualisasi | [visualize.py](../src/evaluation/visualize.py) | Grid digit dan plot loss |
| Entry point | [train.py](../src/train.py) | CLI training, resume, dan evaluasi |

Modul training membedakan update Discriminator dan Generator:

- Discriminator menerima gambar asli dan fake yang di-`detach()`.
- Update Generator menjaga gradient fake image agar mengalir melalui Discriminator ke Generator.
- Kedua optimizer dijalankan secara terpisah.

## 5. Environment dan Hardware

Environment aktual yang berhasil diverifikasi:

- OS: Windows 11.
- Python: 3.13.2 x64.
- PyTorch: `2.14.1+cu132`.
- Torchvision: `0.29.1+cu132`.
- GPU: NVIDIA GeForce RTX 3050 6GB Laptop GPU.
- `torch.cuda.is_available()`: `True`.
- Operasi tensor CUDA nyata berhasil dengan hasil sinkronisasi `[2.0, 2.0]`.

Pernyataan CPU fallback tetap didukung oleh kode. Jika CUDA tidak tersedia, CLI akan beralih ke CPU dan mencetak peringatan.

## 6. Data Pipeline MNIST

Data pipeline memuat MNIST melalui torchvision ke direktori relatif `dataset/`.

Hasil validasi training:

| Ukuran | Nilai |
|---|---|
| Jumlah sample | 60.000 |
| Jumlah batch | 469 |
| Batch pertama | `[128, 1, 28, 28]` |
| Batch terakhir | `[96, 1, 28, 28]` |
| Pixel minimum | `-1.0` |
| Pixel maksimum | `1.0` |
| Device | CPU |
| Dtype gambar | float32 |

Jumlah data per kelas training:

```text
[5923, 6742, 5958, 6131, 5842, 5421, 5918, 6265, 5851, 5949]
```

Hasil validasi testing:

- Jumlah sample: 10.000.
- Jumlah batch: 79.
- Batch terakhir: 16.
- Pixel range: `[-1.0, 1.0]`.
- Batch test berurutan dan tidak di-shuffle.

Jumlah data per kelas testing:

```text
[980, 1135, 1032, 1010, 982, 892, 958, 1028, 974, 1009]
```

## 7. Hasil Smoke Test

Smoke training satu epoch berhasil pada GPU dengan run ID `smoke-gpu`.

| Hasil | Nilai |
|---|---|
| Epoch | 1 |
| Discriminator loss | 1.137973 |
| Generator loss | 1.162803 |
| Checkpoint latest | Berhasil |
| Grid digit | Berhasil |
| Plot loss | Berhasil |

Bug yang ditemukan dan diperbaiki:

1. Generator hasil checkpoint evaluasi belum dipindahkan ke CUDA.
2. Evaluasi menolak menimpa grid rerun yang sudah ada.

Kedua perbaikan berhasil diuji melalui smoke test berikutnya.

## 8. Hasil Baseline 20 Epoch

Run baseline menggunakan 20 epoch, batch size 128, seed 42, learning rate 0.0002, dan Adam betas `(0.5, 0.999)`.

| Epoch | Discriminator Loss | Generator Loss |
|---:|---:|---:|
| 1 | 1.137973 | 1.162803 |
| 5 | 0.888064 | 1.762592 |
| 10 | 1.078892 | 1.282134 |
| 15 | 1.182013 | 1.090082 |
| 20 | 1.239927 | 0.976942 |

Baseline menghasilkan 9.380 global steps.

Artefak:

- [Training metrics baseline](../outputs/runs/baseline/metrics/training_metrics.csv).
- [Plot loss baseline](../outputs/runs/baseline/plots/loss_history.png).
- [Grid digit epoch 20](../outputs/runs/baseline/generated_images/digits_epoch_020.png).
- [Latest checkpoint](../outputs/runs/baseline/checkpoints/latest.pt).
- [Checkpoint epoch 5](../outputs/runs/baseline/checkpoints/epoch_005.pt).
- [Checkpoint epoch 10](../outputs/runs/baseline/checkpoints/epoch_010.pt).
- [Checkpoint epoch 15](../outputs/runs/baseline/checkpoints/epoch_015.pt).
- [Checkpoint epoch 20](../outputs/runs/baseline/checkpoints/epoch_020.pt).

Grid epoch 20 menampilkan digit 0 sampai 9 yang dapat dikenali secara visual. Penilaian ini merupakan observasi manual, bukan metrik klasifikasi otomatis.

## 9. Hasil Lanjutan 30 Epoch

Run `optimized-30` dilanjutkan dari checkpoint baseline epoch 20 pada konfigurasi yang sama.

| Epoch | Discriminator Loss | Generator Loss |
|---:|---:|---:|
| 21 | 1.247491 | 0.960269 |
| 25 | 1.271063 | 0.921290 |
| 30 | 1.286401 | 0.888098 |

Artefak tersedia pada:

- [Grid digit epoch 30](../outputs/runs/optimized-30/generated_images/digits_epoch_030.png).
- [Plot loss lanjutan](../outputs/runs/optimized-30/plots/loss_history.png).
- [Metrics lanjutan](../outputs/runs/optimized-30/metrics/training_metrics.csv).
- [Latest checkpoint lanjutan](../outputs/runs/optimized-30/checkpoints/latest.pt).
- [Checkpoint epoch 25](../outputs/runs/optimized-30/checkpoints/epoch_025.pt).
- [Checkpoint epoch 30](../outputs/runs/optimized-30/checkpoints/epoch_030.pt).

Evaluator centroid MNIST menghasilkan 60% ketepatan pada grid baseline dan grid 30 epoch. Mean squared distance terhadap class centroid meningkat dari `0.199524` pada baseline menjadi `0.214507` pada lanjutan. Dengan bukti saat ini, lanjutan 30 epoch belum terbukti lebih baik secara objektif daripada baseline dan tidak otomatis menggantikan baseline sebagai hasil referensi.

## 10. Checkpoint dan Resume

Checkpoint menyimpan:

- State Generator.
- State Discriminator.
- State kedua optimizer.
- Completed epoch.
- Global step.
- Konfigurasi training.
- RNG Python dan PyTorch.
- RNG CUDA jika tersedia.
- Fixed noise.
- Fixed labels.

Checkpoint ditulis melalui file sementara lokal, diverifikasi, lalu dipindahkan ke nama `latest.pt`.

Penyempurnaan yang telah diverifikasi:

- Resume dapat memulihkan epoch dan global step.
- Pemuatan dapat memetakan checkpoint ke device yang berbeda.
- Perbedaan `device`, `run_id`, dan `epochs` dapat diterima jika konfigurasi model inti tetap cocok.
- Mismatch batch size atau hyperparameter model inti ditolak.
- Schema checkpoint menggunakan restricted loading `weights_only=True`.
- Fresh training hanya menginisialisasi seed pada start epoch 0.
- Resume menggunakan RNG dari checkpoint.

Resume checkpoint epoch 20 pada CUDA berhasil memuat:

- 563.728 parameter Generator.
- 538.625 parameter Discriminator.
- Kedua optimizer.
- Fixed noise dan fixed labels.
- RNG checkpoint.

## 11. Pengujian

### 11.1 Unit dan Model Test

Suite unit final menjalankan 12 test:

- 10 test lulus.
- 2 real-MNIST integration test dilewati pada suite default.
- Hasil: `OK`.

Coverage meliputi:

- Shape Generator.
- Shape Discriminator.
- Range output.
- Validasi batch mismatch.
- Validasi tipe label.
- Validasi label 0 sampai 9.
- Protected dan escaping path.
- Opsi invalid sebelum akses dataset.
- Save/load checkpoint.
- Penolakan mismatch konfigurasi.

### 11.2 Real-MNIST Integration

Pengujian MNIST nyata terpisah berhasil:

- 8 test lulus.
- Dataset training dan testing diverifikasi.
- Tail batch diverifikasi.
- Distribusi kelas diverifikasi.
- Shuffle reproducible dengan seed 42 diverifikasi.
- Ordered test sampler diverifikasi.

## 12. Debugging dan Error

### Bug 1 — Generator checkpoint tidak berada pada CUDA

- **Gejala:** grid evaluasi gagal atau menghasilkan masalah device saat checkpoint dimuat.
- **Akar masalah:** model hasil checkpoint tidak dipindahkan ke device target sebelum inference.
- **Solusi:** pemuatan checkpoint memindahkan Generator dan Discriminator ke device target.
- **Pengujian:** smoke training GPU berhasil dan checkpoint bisa dimuat pada CUDA.

### Bug 2 — Grid rerun menolak penimpaan

- **Gejala:** rerun evaluasi tidak dapat menyimpan gambar dengan nama yang sama.
- **Akar masalah:** mekanisme visualisasi tidak mendukung overwrite artefak rerun.
- **Solusi:** evaluasi rerun diperbolehkan menimpa grid pada run yang sama.
- **Pengujian:** grid rerun baseline berhasil dibuat ulang.

### Bug 3 — Plot loss kosong

- **Gejala:** beberapa file `loss_history.png` tidak menampilkan kurva.
- **Akar masalah:** plot bergantung pada objek history yang tidak tersedia atau tidak konsisten pada resume.
- **Solusi:** plot dibuat ulang dari `training_metrics.csv` dengan kolom epoch aktual.
- **Pengujian:** plot baseline epoch 1 sampai 20 berhasil dibuat ulang; plot lanjutan epoch 21 sampai 30 juga berhasil dibuat.

### Bug 4 — Validasi checkpoint terlalu ketat lintas-device

- **Gejala:** checkpoint CUDA tidak dapat dimuat pada konfigurasi CPU dalam skenario kompatibel.
- **Akar masalah:** seluruh konfigurasi, termasuk `device`, `run_id`, dan `epochs`, dibandingkan secara identik.
- **Solusi:** hanya konfigurasi model dan hyperparameter inti dijadikan penentu kompatibilitas; field runtime diperbolehkan berbeda.
- **Pengujian:** unit test pemetaan checkpoint lintas-device lulus.

## 13. Dokumentasi yang Tersedia

Dokumen utama:

- [Master prompt](MASTER_PROMPT.md).
- [Log eksperimen](EXPERIMENT_LOG.md).
- [Log interaksi LLM](LLM_INTERACTION_LOG.md).
- [Draft log interaksi lama](LLM_INTERACTION_LOG_DRAFT_2026-11-25.md).
- [README proyek](../README.md).
- [Setup Windows lokal](LOCAL_SETUP_WINDOWS.md).
- [Dokumen aturan proyek](../.roo/rules/).

Catatan dokumentasi:

- Tautan Share Chat atau ekspor percakapan mentah belum tersedia.
- Nama operator untuk semua sesi tidak selalu tercatat.
- Status implementasi dan hasil eksperimen telah dibedakan secara eksplisit agar tidak tercampur dengan rancangan.

## 14. Perintah Reproduksi

### Menjalankan unit test

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

### Menjalankan real-MNIST integration test

```powershell
$env:MNIST_INTEGRATION="1"
$env:MNIST_DOWNLOAD="0"
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_mnist_data.py" -v
```

### Menjalankan baseline

```powershell
.\.venv\Scripts\python.exe -m src.train --epochs 20 --batch-size 128 --seed 42 --learning-rate 0.0002 --device cuda --run-id baseline
```

### Melanjutkan dari checkpoint baseline

```powershell
.\.venv\Scripts\python.exe -m src.train --epochs 30 --batch-size 128 --seed 42 --learning-rate 0.0002 --device cuda --run-id optimized-30 --resume "outputs\runs\baseline\checkpoints\latest.pt"
```

### Memuat resume pada batas baseline

```powershell
.\.venv\Scripts\python.exe -m src.train --epochs 20 --batch-size 128 --seed 42 --learning-rate 0.0002 --device cuda --run-id baseline --resume "outputs\runs\baseline\checkpoints\latest.pt"
```

## 15. Status Kepatuhan dan Checklist Akhir

### Sudah terpenuhi

- [x] Classic cGAN MLP menggunakan PyTorch.
- [x] Tidak menggunakan pretrained model.
- [x] MNIST diproses dan dinormalisasi ke `[-1, 1]`.
- [x] Generator menerima noise dan one-hot label.
- [x] Discriminator menerima gambar dan one-hot label.
- [x] Training baseline 20 epoch dijalankan.
- [x] Lanjutan 30 epoch dijalankan sebagai eksperimen terpisah.
- [x] Loss Generator dan Discriminator dicatat.
- [x] Grid digit 0 sampai 9 tersedia.
- [x] Plot loss tersedia.
- [x] Latest dan periodic checkpoint tersedia.
- [x] Save/load checkpoint diuji.
- [x] Resume checkpoint diuji.
- [x] Unit test tersedia.
- [x] Real-MNIST integration test tersedia.
- [x] Error debugging dan solusi dicatat.
- [x] Struktur implementasi modular.

## 16. Kesimpulan

Proyek Classic cGAN MNIST telah mencapai target teknis utama:

- Pipeline dataset berhasil.
- Model Generator dan Discriminator berhasil diimplementasikan.
- Training GPU berhasil dijalankan hingga 20 epoch baseline.
- Resume checkpoint berhasil.
- Grid digit 0 sampai 9 berhasil dibuat.
- Loss plot dan metrics berhasil disimpan.
- Unit test dan real-MNIST integration test berhasil.
- Dokumentasi proyek tersedia dalam bentuk Markdown.

Hasil baseline 20 epoch adalah referensi utama karena lanjutan 30 epoch belum terbukti lebih baik melalui evaluasi objektif. Untuk presentasi dan pengumpulan, laporan harus menyampaikan ini secara transparan dan tidak mengklaim bahwa epoch 30 memiliki peningkatan kualitas berdasarkan loss saja.
