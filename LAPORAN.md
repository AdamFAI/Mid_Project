# Laporan Akhir: Classic Conditional GAN MNIST

**Mata kuliah:** Generative AI · **Proyek:** Vibe Coding Generative AI from Scratch
**Repositori:** https://github.com/AdamFAI/Mid_Project

| No | Nama | NIM | Peran |
|---|---|---|---|
| 1 | Nandana Tsany Farrel Arkananta | Belum tersedia | Ketua: Prompt Engineer & LLM Navigator |
| 2 | Adam Faizal | Belum tersedia | Data Pipeline & Preprocessing Engineer |
| 3 | Adam Nur Cahya Putera | Belum tersedia | Training Loop & Hyperparameter Tuning Engineer |
| 4 | Muhammad Raihan Wicaksono Sasongko | Belum tersedia | Lead Documentarian & Error Handler |

---

## 1. Pendahuluan

Kelompok memilih **Classic Conditional Generative Adversarial Network (cGAN)** untuk menghasilkan gambar digit tulisan tangan MNIST dari angka 0 sampai 9 berdasarkan label kelas yang diberikan.

Dataset yang digunakan adalah MNIST:

- Gambar grayscale.
- Resolusi 28 × 28 piksel.
- Satu channel.
- Sepuluh kelas digit, yaitu 0–9.
- Pixel dinormalisasi ke rentang `[-1, 1]`.

Framework utama adalah Python dan PyTorch.

Tujuan proyek:

1. Membangun Generator dan Discriminator secara mandiri menggunakan PyTorch tanpa pretrained model.
2. Membuat data pipeline MNIST yang tervalidasi.
3. Melatih model baseline 20 epoch dengan konfigurasi yang telah ditentukan.
4. Melakukan pelanjutan training secara terkontrol dan membandingkan hasilnya.
5. Menyimpan checkpoint, grafik loss, metrik, dan grid hasil generasi.
6. Mendokumentasikan seluruh proses LLM, debugging, pengujian, dan keterbatasan.

## 2. Metodologi Vibe Coding

- **Aturan bersama** disusun di awal melalui `.roo/rules/`, `docs/MASTER_PROMPT.md`, `docs/LLM_INTERACTION_LOG.md`, dan `docs/EXPERIMENT_LOG.md`.
- **Implementasi bertahap** mengikuti alur `PLAN → REVIEW → APPROVE → IMPLEMENT → TEST → DOCUMENT`.
- **Satu modul kecil per tahap** diprioritaskan agar kontrak tensor dan tanggung jawab antaranggota tetap jelas.
- **Kontrak antar-modul** mencakup shape noise, label one-hot, gambar, logits, loss, checkpoint, dan direktori output.
- **Jenis prompt** yang dicatat mencakup perencanaan arsitektur, implementasi pipeline, training, debugging, review, penyempurnaan, dan dokumentasi.
- **Pemisahan status:** rancangan, unit test, eksperimen nyata, dan hasil simulasi dicatat secara terpisah agar tidak ada klaim yang dibuat tanpa bukti.

| Sesi Utama | Anggota Utama | Target |
|---|---|---|
| Inisiasi dan penyusunan master prompt | Nandana Tsany Farrel Arkananta | Pemilihan metode, arsitektur, pembagian tugas, dan aturan proyek |
| Data pipeline MNIST | Adam Faizal | Download, normalisasi, DataLoader, validasi tensor, dan pengujian |
| Training baseline dan lanjutan | Adam Nur Cahya Putera | Training loop, loss, optimizer, checkpoint, dan hasil eksperimen |
| Dokumentasi dan debugging | Muhammad Raihan Wicaksono Sasongko | Log interaksi, error, solusi, artefak, dan laporan akhir |

Catatan: riwayat prompt mentah setiap anggota dan tautan Share Chat belum tersedia lengkap dalam workspace. Dokumen proyek membedakan laporan kronologis dengan bukti percakapan mentah.

## 3. Data Pipeline (`src/data/mnist.py`)

| Item | Nilai |
|---|---|
| Dataset | MNIST dari torchvision |
| Direktori cache | `dataset/MNIST/raw/` |
| Training | 60.000 sample |
| Testing | 10.000 sample |
| Transformasi | `ToTensor()` lalu `Normalize((0.5,), (0.5,))` |
| Range pixel | `[-1, 1]` |
| Batch size default | 128 |
| Random seed | 42 |
| Shuffle train | Aktif |
| Shuffle test | Tidak aktif |
| Workers | 0 |
| Drop last | Tidak |

Data pipeline menampilkan batch sampai tail yang tidak lengkap dan memvalidasi setiap batch:

- Gambar harus bertipe `float32`.
- Gambar harus berukuran `[B, 1, 28, 28]`.
- Label harus bertipe integer rank satu `[B]`.
- Nilai label harus berada pada rentang 0–9.
- Label dikonversi menjadi one-hot `float32 [B, 10]`.
- Pixel harus berada pada rentang `[-1, 1]`.

Hasil validasi training:

| Ukuran terukur | Training | Testing |
|---|---|---|
| Sample | 60.000 | 10.000 |
| Batch | 469 | 79 |
| Batch pertama | `[128, 1, 28, 28]` | `[128, 1, 28, 28]` |
| Batch terakhir | `[96, 1, 28, 28]` | `[16, 1, 28, 28]` |
| Pixel minimum/maksimum | `-1,0 / 1,0` | `-1,0 / 1,0` |
| Dtype gambar | float32 | float32 |
| Device pipeline | CPU | CPU |

Jumlah sampel training per digit:

```text
Digit 0–9:
[5923, 6742, 5958, 6131, 5842, 5421, 5918, 6265, 5851, 5949]
```

Jumlah sampel testing per digit:

```text
Digit 0–9:
[980, 1135, 1032, 1010, 982, 892, 958, 1028, 974, 1009]
```

## 4. Arsitektur Model (`src/models/generator.py`, `src/models/discriminator.py`)

Generator menerima noise `torch.randn(B, 100)` dan label one-hot `[B, 10]`, kemudian menggabungkannya melalui concatenation:

```text
Noise [B, 100] + Label [B, 10]
→ [B, 110]
→ Linear 256 → BatchNorm → ReLU
→ Linear 512 → BatchNorm → ReLU
→ Linear 784 → Tanh
→ Gambar [B, 1, 28, 28]
```

Discriminator menerima gambar yang telah di-flatten dan label one-hot:

```text
Gambar [B, 784] + Label [B, 10]
→ [B, 794]
→ Linear 512 → LeakyReLU(0,2)
→ Linear 256 → LeakyReLU(0,2)
→ Linear 1
→ Logits [B, 1]
```

| Komponen | Detail |
|---|---|
| Generator | MLP dengan 563.728 parameter |
| Discriminator | MLP dengan 538.625 parameter |
| Conditioning | Concatenation antara noise/gambar dengan one-hot label |
| Activation Generator | ReLU pada hidden layer dan Tanh pada output |
| Activation Discriminator | LeakyReLU dengan slope 0,2 |
| Output Discriminator | Logits tanpa sigmoid |
| Loss | `BCEWithLogitsLoss` |
| Optimizer | Adam |
| Learning rate | 0,0002 |
| Betas | `(0,5, 0,999)` |
| Latent dimension | 100 |
| Batch size | 128 |
| Random seed | 42 |

### 4.1 Uji Kewarasan

Pengujian model mencakup:

- Generator menghasilkan `[B, 1, 28, 28]`.
- Nilai output Generator finite dan berada pada rentang `[-1, 1]`.
- Discriminator menghasilkan logits `[B, 1]`.
- Batch noise dan label berbeda ukuran ditolak.
- Batch gambar dan label berbeda ukuran ditolak.
- Batch Generator dan Discriminator dipisahkan dari checkpoint resume.

## 5. Training dan Tuning (`src/training/loop.py`, `src/train.py`)

Training dilakukan dengan:

- Adam pada kedua optimizer.
- `BCEWithLogitsLoss`.
- Gambar fake di-`detach()` saat memperbarui Discriminator.
- Gambar fake tidak di-`detach()` saat memperbarui Generator.
- Gradient dan `optimizer.step()` dipisahkan untuk kedua model.
- Metrics rata-rata per epoch ditulis ke CSV.
- Checkpoint latest disimpan setiap epoch.
- Checkpoint berkala disimpan pada kelipatan 5 epoch.
- Fixed noise dan fixed label digunakan untuk visualisasi digit 0–9.

Perangkat:

- OS Windows 11.
- PyTorch `2.14.1+cu132`.
- Torchvision `0,29.1+cu132`.
- NVIDIA GeForce RTX 3050 6 GB Laptop GPU.
- `torch.cuda.is_available()` bernilai `True`.
- Operasi tensor CUDA nyata berhasil disinkronkan dan menghasilkan `[2.0, 2.0]`.

Jika CUDA tidak tersedia, kode menyediakan fallback CPU dengan peringatan dan tidak mengubah baseline secara otomatis.

### 5.1 Smoke Test

Smoke training satu epoch berhasil menggunakan run ID `smoke-gpu`:

| Hasil | Nilai |
|---|---|
| Epoch selesai | 1 |
| Discriminator loss | 1,137973 |
| Generator loss | 1,162803 |
| Latest checkpoint | Berhasil |
| Grid digit | Berhasil |
| Plot loss | Berhasil |

Bug yang ditemukan dan diperbaiki pada smoke test:

1. Model hasil checkpoint evaluasi belum dipindahkan ke CUDA.
2. Evaluasi menolak menimpa grid rerun yang sudah ada.

### 5.2 Baseline 20 Epoch

Konfigurasi baseline:

| Konfigurasi | Nilai |
|---|---|
| Run ID | `baseline` |
| Seed | 42 |
| Batch size | 128 |
| Epoch | 20 |
| Learning rate | 0,0002 |
| Adam betas | `(0,5, 0,999)` |
| Device | CUDA |

Progress loss:

| Epoch | Discriminator Loss | Generator Loss |
|---:|---:|---:|
| 1 | 1,137973 | 1,162803 |
| 5 | 0,888064 | 1,762592 |
| 10 | 1,078892 | 1,282134 |
| 15 | 1,182013 | 1,090082 |
| 20 | 1,239927 | 0,976942 |

Baseline menghasilkan 9.380 global steps.

Artefak baseline:

- `outputs/runs/baseline/metrics/training_metrics.csv`
- `outputs/runs/baseline/plots/loss_history.png`
- `outputs/runs/baseline/generated_images/digits_epoch_020.png`
- `outputs/runs/baseline/checkpoints/latest.pt`
- Checkpoint berkala epoch 5, 10, 15, dan 20.

Grid epoch 20 menampilkan semua digit 0–9 yang dapat dikenali secara visual. Penilaian ini bersifat observasi manual, bukan metrik klasifikasi otomatis.

### 5.3 Training Lanjutan 30 Epoch

Run `optimized-30` dilanjutkan dari checkpoint baseline epoch 20 dengan seed dan hyperparameter baseline yang tetap.

| Epoch | Discriminator Loss | Generator Loss |
|---:|---:|---:|
| 21 | 1,247491 | 0,960269 |
| 25 | 1,271063 | 0,921290 |
| 30 | 1,286401 | 0,888098 |

Artefak lanjutan:

- `outputs/runs/optimized-30/metrics/training_metrics.csv`
- `outputs/runs/optimized-30/plots/loss_history.png`
- `outputs/runs/optimized-30/generated_images/digits_epoch_030.png`
- `outputs/runs/optimized-30/checkpoints/latest.pt`
- Checkpoint epoch 25 dan 30.

Grid epoch 30 tetap menampilkan digit 0–9 yang dapat dikenali secara visual. Namun evaluator centroid MNIST menghasilkan 60% ketepatan baik pada grid baseline maupun grid lanjutan. Mean squared distance terhadap class centroid berubah dari `0,199524` menjadi `0,214507`, sehingga lanjutan belum terbukti lebih baik secara objektif daripada baseline.

Dengan bukti tersebut, baseline 20 epoch dipertahankan sebagai hasil referensi utama. Run lanjutan dicatat sebagai percobaan terkontrol, bukan penggantian otomatis.

## 6. Hasil dan Evaluasi

| Konfigurasi | Epoch | Discriminator Loss | Generator Loss |
|---|---:|---:|---:|
| Smoke test | 1 | 1,137973 | 1,162803 |
| Baseline | 20 | 1,239927 | 0,976942 |
| Lanjutan | 30 | 1,286401 | 0,888098 |

Temuan:

- Pipeline dataset dinormalisasi dan divalidasi dengan benar.
- Training baseline menyelesaikan seluruh 20 epoch tanpa traceback proyek.
- Grid digit 0–9 dapat dikenali secara visual.
- Lanjutan 10 epoch menurunkan Generator loss tetapi bukan bukti perbaikan objektif kualitas gambar.
- Loss yang lebih rendah tidak selalu menyatakan kualitas visual lebih baik pada GAN.
- Evaluasi belum menggunakan FID atau classifier terlatih.
- Evaluasi centroid sederhana menunjukkan hasil 60%, sehingga belum layak digunakan sebagai satu-satunya penilaian kualitas.

## 7. Checkpoint dan Resume

Checkpoint menyimpan:

- State Generator.
- State Discriminator.
- State kedua optimizer.
- Completed epoch.
- Global step.
- Konfigurasi training.
- RNG Python.
- RNG PyTorch CPU dan CUDA.
- Fixed noise.
- Fixed labels.

Checkpoint ditulis melalui file sementara pada filesystem lokal yang sama, diverifikasi dengan `torch.load(weights_only=True)`, lalu diganti ke `latest.pt`.

Penyempurnaan resume yang telah diverifikasi:

- Fresh training menginisialisasi seed hanya pada start epoch 0.
- Resume memulihkan RNG dari checkpoint.
- Pemuatan dapat memetakan checkpoint ke device yang berbeda.
- Perbedaan `device`, `run_id`, dan `epochs` diperbolehkan jika konfigurasi model inti cocok.
- Mismatch batch size atau hyperparameter model inti ditolak.
- Resume epoch 20 berhasil memuat kedua model, kedua optimizer, fixed noise/labels, dan RNG.

Resume epoch 20 pada CUDA berhasil memuat:

- 563.728 parameter Generator.
- 538.625 parameter Discriminator.
- Kedua optimizer.
- Fixed noise dan fixed labels.
- RNG checkpoint.

## 8. Pengujian

Pengujian final menggunakan `unittest`:

- 12 test dijalankan pada suite default.
- 10 test lulus.
- 2 real-MNIST integration test dilewati pada suite default.
- Hasil suite default: `OK`.

Pengujian real-MNIST terpisah:

- 8 test berhasil lulus.
- Dataset training/testing terverifikasi.
- Tail batch terverifikasi.
- Distribusi kelas terverifikasi.
- Shuffle reproducible dengan seed 42 terverifikasi.
- Test sampler berurutan terverifikasi.

Coverage mencakup:

- Shape Generator.
- Shape Discriminator.
- Range output.
- Validasi batch mismatch.
- Validasi tipe dan nilai label.
- Opsi dataset invalid.
- Path keluar workspace dan protected path.
- Save/load checkpoint.
- Mismatch konfigurasi checkpoint.

## 9. Penanganan Error

Semua error penting dicatat untuk dibedakan antara error kode, error environment, dan kendala alat.

| # | Error | Modul | Akar Masalah | Solusi |
|---|---|---|---|---|
| 1 | Model checkpoint tidak berada pada CUDA | Visualisasi/checkpoint | Generator hasil load belum dipindahkan ke device target | Memindahkan model ke device setelah checkpoint dimuat |
| 2 | Grid rerun menolak overwrite | Evaluasi | Mekanisme plot lama tidak mendukung penimpaan artefak run sama | Membuka mode write rerun pada run yang sama |
| 3 | Plot loss kosong | Visualisasi | Plot bergantung pada objek history lama yang tidak lengkap | Membuat plot ulang dari CSV metrics |
| 4 | Checkpoint lintas-device ditolak | Checkpoint | Seluruh config dibandingkan secara identik, termasuk device/runtime | Hanya membandingkan konfigurasi model dan hyperparameter inti |
| 5 | Fresh rerun menumpuk metrics lama | Training | File CSV tidak dibersihkan pada start epoch 0 | Menghapus metrics lama pada fresh run |
| 6 | Resume mengulang seed | Training/RNG | Seed baru diterapkan meskipun resume sudah memulihkan RNG | Seed hanya diinisialisasi jika start epoch 0 |
| 7 | Unit test dan integration campur | Pengujian | Integration MNIST memerlukan cache/dataset nyata | Integration diberi environment flag dan skipped pada suite default |

Tidak ada unresolved traceback pada run baseline dan lanjutan akhir.

## 10. Kerja Sama Tim

- **Nandana Tsany Farrel Arkananta** bertanggung jawab atas master prompt, pembagian tugas, keputusan arsitektur, review, dan integrasi.
- **Adam Faizal** bertanggung jawab atas dataset MNIST, transformasi, DataLoader, validasi tensor, dan pengujian data pipeline.
- **Adam Nur Cahya Putera** bertanggung jawab atas training loop, loss, optimizer, eksperimen baseline, lanjutan training, dan pencatatan metrics.
- **Muhammad Raihan Wicaksono Sasongko** bertanggung jawab atas pencatatan interaksi LLM, debugging, artefak hasil, eksperimen, dan laporan akhir.

Integrasi dijaga melalui kontrak tensor yang konsisten:

- Data pipeline menghasilkan `[B, 1, 28, 28]` dan label `[B, 10]`.
- Generator menghasilkan `[B, 1, 28, 28]`.
- Discriminator menghasilkan `[B, 1]`.
- Training loop menyimpan metrics dan checkpoint pada run ID terpisah.
- Lead Documentarian mengompilasi fakta aktual dan membedakannya dari rancangan.

Workspace saat ini bukan repository Git. Karena itu, kontribusi setiap anggota belum dapat diverifikasi melalui branch atau commit.

## 11. Keterbatasan dan Pengembangan

1. **Hyperparameter tuning:** eksperimen learning rate dan batch size yang terstruktur belum mencakup grid perbandingan. Lanjutan epoch merupakan uji lanjutan, bukan tuning objektif.
2. **Evaluasi kualitas:** belum ada FID, Inception-like classifier, atau human evaluation formal.
3. **Baseline:** baseline hanya mencakup 20 epoch, sehingga belum diketahui apakah tambahan epoch lebih lama akan memberikan peningkatan nyata.
4. **Tuning learning:** Generator loss turun pada lanjutan, tetapi Discriminator loss meningkat. Hal ini tidak cukup untuk menyimpulkan training stabil atau kualitas meningkat.
5. **Data test:** dataset MNIST testing digunakan untuk evaluasi, tetapi belum ada test set bebas dari analisis visual dan tuning.
6. **Requirements:** `requirements.txt` masih kosong dan perlu diisi agar environment dapat direproduksi dari mesin lain.
7. **Dokumentasi interaksi:** tautan Share Chat atau ekspor percakapan mentah belum tersedia.
8. **Traceability:** tidak ada history Git, sehingga bukti kontribusi individu belum dapat dipetakan ke commit.

Pengembangan lanjutan yang direkomendasikan:

- Menambah grid learning rate dan batch size dengan jumlah epoch yang sama.
- Menambah seed independent untuk mengukur rata-rata dan variansi hasil.
- Menyimpan checkpoint model terbaik berdasarkan metrik visual atau klasifikasi, bukan loss satu sisi.
- Melatih classifier MNIST untuk mengukur apakah grid hasil sesuai label.
- Mengimplementasikan FID atau reconstruction-based evaluation yang sesuai untuk dataset kecil.
- Mengisi `requirements.txt` dan mencatat versi dependency lengkap.
- Menyusun branch atau history kolaborasi di Git untuk membuktikan kontribusi.
- Melampirkan tautan atau ekspor percakapan LLM setiap anggota.

## 12. Kesimpulan

Proyek Classic cGAN MNIST berhasil mencapai target teknis utama:

- Pipeline MNIST berhasil memuat dan memvalidasi 60.000 data training serta 10.000 data testing.
- Generator dan Discriminator berhasil dibangun sebagai MLP PyTorch.
- Conditioning label berhasil diterapkan pada kedua model.
- Training baseline 20 epoch berhasil dijalankan pada RTX 3050 menggunakan CUDA.
- Training lanjutan 30 epoch berhasil dijalankan sebagai eksperimen terpisah.
- Grid digit 0–9 berhasil dibuat pada epoch 20 dan 30.
- Grafik loss dan metrics tersedia.
- Latest dan periodic checkpoint berhasil disimpan.
- Resume dan pemetaan checkpoint lintas-device berhasil diuji.
- Unit test dan real-MNIST integration test berhasil dijalankan.
- Perubahan kode, bug, hasil, dan keterbatasan telah didokumentasikan.

Baseline 20 epoch adalah hasil referensi utama karena lanjutan 30 epoch tidak terbukti lebih baik melalui evaluasi objektif. Generator loss turun pada lanjutan, tetapi Discriminator loss meningkat dan evaluator centroid tetap berada pada 60%. Karena itu, laporan tidak menyatakan bahwa epoch 30 otomatis menghasilkan kualitas terbaik hanya berdasarkan loss.

Proyek telah menjadi implementasi Classic cGAN MNIST yang teruji secara teknis dan dapat dijalankan ulang. Langkah yang tersisa utamanya adalah evaluasi kualitas yang lebih kuat, grid tuning hiperparameter, reproduksibilitas dependency, dan pengarsipan riwayat interaksi serta kontribusi individu secara lengkap.

## Lampiran

| Bukti | Lokasi |
|---|---|
| Master prompt | `docs/MASTER_PROMPT.md` |
| Log interaksi LLM | `docs/LLM_INTERACTION_LOG.md` |
| Draft log interaksi | `docs/LLM_INTERACTION_LOG_DRAFT_2026-11-25.md` |
| Log eksperimen | `docs/EXPERIMENT_LOG.md` |
| Laporan proyek terperinci | `docs/FINAL_PROJECT_REPORT.md` |
| README proyek | `README.md` |
| Pipeline MNIST | `src/data/mnist.py` |
| Generator | `src/models/generator.py` |
| Discriminator | `src/models/discriminator.py` |
| Training loop | `src/training/loop.py` |
| Checkpoint | `src/training/checkpoint.py` |
| Visualisasi | `src/evaluation/visualize.py` |
| Unit dan integration test | `tests/` |
| Smoke test | `outputs/runs/smoke-gpu/` |
| Hasil baseline 20 epoch | `outputs/runs/baseline/` |
| Hasil lanjutan 30 epoch | `outputs/runs/optimized-30/` |
