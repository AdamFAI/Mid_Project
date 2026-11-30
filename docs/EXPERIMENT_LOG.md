# EXPERIMENT LOG — CLASSIC CGAN MNIST

## Status dan environment aktif

Belum ada hasil eksperimen yang dicatat. Dokumen ini adalah template, bukan bukti training, CUDA, atau resume berhasil.

Eksekusi wajib lokal pada Windows 11 melalui VS Code dan `.venv` khusus proyek, dibantu Zoo Code. Workflow: VS Code → Local `.venv` → MNIST Dataset → cGAN Model → Training → Evaluation → Local Outputs. Strategi Colab dibatalkan; Google Drive bukan dependency. Interpreter aktif dan komputasi RTX 3050 Laptop masih **UNVERIFIED**; jangan mengasumsikannya dari laporan Python 3.13.2 sebelumnya.

## Baseline acuan, bukan hasil pengukuran

- Model: Classic cGAN MLP; arsitektur dan dimensi mengikuti `.roo/rules/01-project-identity.md` dan `02-development-rules.md`.
- MNIST: 28 × 28, grayscale, kelas 0–9, normalisasi `[-1, 1]`.
- latent_dim: 100; learning_rate: 0.0002; batch_size: 128; epochs: 20.
- Adam betas: `(0.5, 0.999)`; random seed: 42; loss: `BCEWithLogitsLoss`.
- Latest checkpoint setiap epoch selesai; periodic setiap 5 epoch. Seluruh checkpoint periodic baseline dipertahankan.
- Resume memulihkan kedua model, kedua optimizer, epoch/global step, konfigurasi, dan RNG serta fixed noise/labels bila digunakan.

CPU fallback tidak otomatis mengubah baseline. Perubahan hyperparameter memerlukan persetujuan dan alasan yang dicatat.

## Template entri eksperimen

Salin template ini hanya untuk eksperimen aktual. Isi yang belum diperiksa dengan **UNVERIFIED**, bukan perkiraan; gunakan “tidak berlaku” disertai alasan bila relevan.

### Identitas dan persetujuan

- Run ID:
- Anggota/operator:
- Tujuan eksperimen:
- Timestamp mulai/selesai dan zona waktu:
- Commit/revisi source dan status perubahan lokal:
- Persetujuan eksekusi/perubahan konfigurasi:
- Status run: selesai / gagal / terputus.

### Interpreter dan dependency aktual

- OS:
- Path interpreter terpilih VS Code:
- `sys.executable` dan versi Python dari eksekusi VS Code:
- Interpreter integrated terminal dan bukti kesesuaian:
- Lokasi `.venv` dan arsitektur interpreter:
- Versi PyTorch/Torchvision dan dependency langsung lain:
- Sumber/pasangan build yang digunakan:
- Bukti pemeriksaan kompatibilitas:

Instalasi/perubahan interpreter memerlukan izin terpisah; jangan memodifikasi Python global. Dokumentasi dependency bukan izin instalasi.

### Device dan verifikasi CUDA/CPU

- Device aktual:
- GPU model, VRAM total/tersedia, dan driver NVIDIA:
- CUDA build PyTorch dan `torch.cuda.is_available()`:
- Bukti operasi tensor GPU nyata dan sinkronisasi:
- Hasil operasi CPU bila diuji:
- Alasan/peringatan fallback CPU:
- Penggunaan memori/kejadian OOM:

Nilai CUDA dari `nvidia-smi` saja bukan bukti komputasi PyTorch GPU berhasil. Jangan memasang CUDA Toolkit arbitrer atau mengurangi batch size tanpa persetujuan.

### Konfigurasi data dan training

- Seed serta pengaturan determinisme/RNG:
- Hyperparameter aktual dan perbedaan dari baseline:
- Persetujuan dan alasan perbedaan:
- Arsitektur/revisi model:
- Dataset source, split, ukuran, normalisasi, dan path lokal:
- DataLoader: batch size, shuffle, workers, drop_last:
- Fixed noise/labels untuk evaluasi:
- Epoch/global step mulai dan selesai:
- Durasi sesi dan durasi kumulatif bila resume:

### Penyimpanan lokal dan resume

- Root proyek dan path output configurable:
- Direktori lokal checkpoints/generated_images/plots/metrics per run ID:
- Checkpoint sumber resume, completed epoch dan hasil validasi konfigurasi/device:
- Latest checkpoint tersimpan dan epoch:
- Daftar periodic checkpoint pada kelipatan 5 epoch:
- Konfirmasi periodic baseline dipertahankan:
- Bukti save/load atau resume yang benar-benar diuji:
- Kegagalan tulis, disk penuh, izin, atau file rusak dan tindak lanjut:

Path relatif harus diselesaikan terhadap root proyek yang eksplisit. Direktori output dibuat oleh implementasi mendatang. Gunakan file sementara sebelum mengganti latest dan jangan menganggap gagal simpan sebagai sukses. Muat hanya checkpoint tepercaya dengan restricted loading yang didukung.

### Hasil dan bukti

- Generator loss / Discriminator loss dan metode agregasi:
- Metode evaluasi dan hasil aktual:
- Lokasi gambar, plot, metrics, dan bukti output:
- Error/traceback yang telah disamarkan dari rahasia:
- Kesimpulan dan keterbatasan:
- Referensi sesi LLM/debugging:

Jangan mengisi metrik contoh sebagai hasil nyata. Seed yang sama tidak menjamin hasil bitwise identik lintas CPU/GPU atau versi dependency.

## Rencana verifikasi, belum dijalankan

Pemeriksaan interpreter, import dependency, operasi CUDA/CPU, validasi tensor, save/load, resume GPU-ke-CPU, checkpoint rusak/config mismatch, path dengan spasi/working directory berbeda, dan kegagalan tulis. Phase A hanya mengisi dokumentasi; tidak membuat `.venv`, menginstal paket, mengunduh dataset, atau menjalankan eksperimen.

## Phase C1 — Hasil validasi data terukur, bukan eksperimen GAN — 2026-11-25

### Sumber bukti dan lingkup

Entri ini mencatat output PowerShell aktual yang **dijalankan pengguna** dan diberikan dalam percakapan, bukan hasil eksekusi terminal assistant pada sesi dokumentasi ini. Status historis/template di atas dipertahankan; hasil berikut memperbarui status validasi C1 saja. Nama operator, timestamp mulai/selesai, dan commit run tidak disertakan. Tidak ada training, model GAN, loss, evaluasi gambar generated, checkpoint, atau resume yang diuji.

- Interpreter eksplisit: `.venv\Scripts\python.exe` proyek; Python **3.13.2 x64**.
- PyTorch **2.14.1+cu132**, torchvision **0.29.1+cu132**; `torch.cuda.is_available()` **True** menurut output pengguna. Pipeline data yang diukur tetap CPU; ini bukan bukti training GPU atau uji tensor CUDA baru pada run ini.
- Provenance tetap: NumPy/Pillow terpasang transitif pada langkah instalasi torch; exact download index **UNVERIFIED**, bukan klaim verified PyPI. Tidak ada instalasi/perubahan environment pada sesi dokumentasi ini.
- Progress download keempat resource MNIST resmi melalui torchvision selesai menurut output pengguna. Root cache: `dataset/` relatif root proyek (`dataset/MNIST/raw/`). `MNIST dataset.zip` dan IDX lama di `MNIST dataset/` tetap tidak disentuh.
- Konfigurasi report: seed **42**, batch size **128**, workers **0**, `drop_last=False`, `train_shuffle=True`, `test_shuffle=False`.

### Hasil unittest dan report aktual

**8 tests seluruhnya OK, 23.980 s**, termasuk dua integration tests nyata (bukan skipped). Durasi ini adalah durasi unittest, bukan waktu CLI atau training. Cakupan: opsi konfigurasi invalid sebelum akses dataset, protected/escaping paths, root independen cwd (mock cwd pada unit test); batch failure paths, tipe integer/batch variabel, label invalid; seluruh dataset nyata beserta tail, serta shuffle reproducible dan urutan test.

| Ukuran terukur                 | Train                                                 | Test                                             |
| ------------------------------ | ----------------------------------------------------- | ------------------------------------------------ |
| Samples                        | 60000                                                 | 10000                                            |
| Class counts, urutan digit 0–9 | `[5923,6742,5958,6131,5842,5421,5918,6265,5851,5949]` | `[980,1135,1032,1010,982,892,958,1028,974,1009]` |
| Batches                        | 469                                                   | 79                                               |
| First image shape              | `[128,1,28,28]`                                       | `[128,1,28,28]`                                  |
| Last image shape               | `[96,1,28,28]`                                        | `[16,1,28,28]`                                   |
| Pixel min/max                  | `-1.0 / 1.0`                                          | `-1.0 / 1.0`                                     |
| Device / image dtype           | CPU / float32                                         | CPU / float32                                    |
| Incomplete batch observed      | True                                                  | True                                             |

Dasar klaim label dari kode: `validate_loader` memanggil `validate_batch` untuk setiap batch; label wajib tensor integer rank satu `[B]`, nilai 0–9, CPU pada pipeline, dan jumlahnya cocok dengan image `[B,1,28,28]`. `labels_to_one_hot` menghasilkan float32 `[B,10]`. Unit test memeriksa uint8/int8/int16/int32/int64 pada B=0,1,16,96,128, shape/dtype/CPU, jumlah per baris satu dan argmax sesuai label untuk batch nonkosong. Label non-tensor, float/bool/complex, rank scalar/dua dimensi, serta nilai -1/10/255 ditolak. B=0 berlaku untuk helper one-hot, bukan batch image kosong yang valid. Integration test tambahan memeriksa one-hot `[37,10]`; seed 42 menghasilkan urutan sampler sama dan first batch identik, seed 43 berbeda, serta test sampler berurutan. Ini bukan jaminan determinisme lintas hardware/versi atau seluruh epoch image identik.

### Visualisasi dan batas verifikasi

CLI melaporkan output `outputs/plots/mnist-real-_ggy4qto/real_mnist_training_samples.png`. Berdasarkan kode `save_real_samples`, plot memilih satu contoh **MNIST training asli** per digit 0–9 langsung dari dataset (tanpa memajukan sampler), memvalidasi contoh terpilih, dan gagal jika kelas tidak lengkap. Normalisasi dibalik ke `[0,1]`; grid 2×5 grayscale diberi judul digit dan penanda real/not generated. Backend Agg menyimpan PNG pada direktori unik dengan exclusive-create; path baru dicetak oleh CLI setelah fungsi simpan kembali tanpa error. Ini bukti alur pembuatan menurut kode dan output pengguna, bukan inspeksi visual atau uji otomatis isi/render PNG: **tampilan visual belum diperiksa** dan suite delapan tests tidak menguji fungsi plotting secara langsung.

Tidak ada runtime error pada run validasi pengguna ini; tidak ada perbaikan runtime yang diklaim. CLI kedua tidak menampilkan progress download, mengindikasikan reuse cache; **bukan uji offline terkontrol**. Failure paths jaringan, cache corrupt, disk penuh, dan permissions belum diuji. Tidak ada rerun unittest/CLI/download/training oleh assistant pada sesi final dokumentasi; review assistant terbatas pada kode/tests dan pencatatan bukti pengguna. Referensi: entri final dokumentasi Phase C1 tanggal 2026-11-25 di `docs/LLM_INTERACTION_LOG.md`.

## Phase C2 — Training baseline GPU aktual — 2026-11-29

### Lingkup eksekusi

Training dijalankan lokal oleh assistant pada sesi ini melalui `.venv\Scripts\python.exe`, bukan notebook Colab. Pembuatan dan eksekusi file yang mendukung training dilakukan untuk menyelesaikan tugas implementasi Training Loop & Hyperparameter Tuning.

- OS: Windows 11.
- Interpreter: Python 3.13.2 x64.
- `.venv`: metadata lama diperbaiki agar menunjuk ke executable Python lokal yang tersedia.
- PyTorch: `2.14.1+cu132`.
- Torchvision: `0.29.1+cu132`.
- GPU: NVIDIA GeForce RTX 3050 6GB Laptop GPU.
- `torch.cuda.is_available()`: `True`.
- Bukti operasi tensor CUDA nyata: operasi sinkronisasi menghasilkan `[2.0, 2.0]`.
- Data: MNIST training nyata 60.000 sample, batch size 128, tail 96, workers 0.

### Smoke test

Smoke training GPU satu epoch berhasil menggunakan run ID `smoke-gpu`.

- Epoch selesai: 1.
- Discriminator loss: `1.137973`.
- Generator loss: `1.162803`.
- Latest checkpoint berhasil disimpan dan diverifikasi.
- Grid digit serta plot loss berhasil dibuat.

Smoke test semula menemukan dua bug implementasi: model hasil checkpoint evaluasi belum dipindahkan ke CUDA, dan evaluasi menolak menimpa grid rerun. Kedua bug diperbaiki lalu smoke test ulang berhasil.

### Baseline 20 epoch

Konfigurasi aktual mengikuti baseline proyek:

- Run ID: `baseline`.
- Seed: `42`.
- Latent dimension: `100`.
- Batch size: `128`.
- Epoch: `20`.
- Learning rate: `0.0002`.
- Adam betas: `(0.5, 0.999)`.
- Loss: `BCEWithLogitsLoss`.
- Device: CUDA.

Progress loss epoch akhir:

| Epoch | Discriminator loss | Generator loss |
| --- | --- | --- |
| 1 | 1.137973 | 1.162803 |
| 5 | 0.888064 | 1.762592 |
| 10 | 1.078892 | 1.282134 |
| 15 | 1.182013 | 1.090082 |
| 20 | 1.239927 | 0.976942 |

Baseline berhasil menyelesaikan seluruh 20 epoch dan menghasilkan 9.380 global steps.

### Artefak aktual

- Metrics: `outputs/runs/baseline/metrics/training_metrics.csv`
- Loss plot: `outputs/runs/baseline/plots/loss_history.png`
- Grid generated digits: `outputs/runs/baseline/generated_images/digits_epoch_020.png`
- Latest checkpoint: `outputs/runs/baseline/checkpoints/latest.pt`
- Periodic checkpoint: epoch 5, 10, 15, dan 20.

Grid epoch 20 menampilkan 10 digit 0–9 yang dapat dikenali secara visual. Penilaian ini bersifat observasi manual, bukan metrik klasifikasi otomatis.

### Resume dan debugging

Latest checkpoint berhasil dimuat ulang pada CUDA dengan kondisi:

- Epoch completed dan global step tersedia.
- Generator/Discriminator state tersedia.
- Kedua optimizer tersedia.
- Fixed noise dan fixed labels tersedia.
- Schema/config baseline cocok.
- CPU dan CUDA RNG state dipulihkan setelah normalisasi tipe tensor.
- Evaluasi rerun berhasil menimpa artefak visual run yang sama.

Resume pengujian tidak melanjutkan epoch baru karena checkpoint sudah berada pada epoch 20 dan permintaan resume tetap memakai `--epochs 20`. Ini adalah bukti load/resume pada batas checkpoint, bukan bukti melanjutkan epoch 21.

## Phase C3 — Penyempurnaan resume, evaluasi, dan lanjutan 30 epoch — 2026-11-30

### Perbaikan implementasi yang diverifikasi

- Training fresh run sekarang menginisialisasi seed hanya pada start epoch 0. Resume melanjutkan RNG yang dipulihkan dari checkpoint dan tidak mengulang seed secara tidak sengaja.
- Fresh run membersihkan metrics lama pada run ID yang sama agar rerun tidak menumpuk baris epoch lama.
- Resume GPU-ke-CPU dan pemetaan checkpoint lintar-device kini memperbolehkan perbedaan `device`, `run_id`, dan `epochs` selama konfigurasi model/hyperparameter inti cocok.
- Plot loss membaca nomor epoch aktual dari metrics untuk mencegah plot menjadi kosong pada resume atau lanjutan epoch.
- Checkpoint telah ditambah pengujian save/load dan penolakan batch size yang tidak cocok.

### Lanjutan terkontrol 30 epoch

Run baru `optimized-30` dilanjutkan dari checkpoint baseline epoch 20:

- Device: CUDA, NVIDIA GeForce RTX 3050 6GB Laptop GPU.
- Seed dan konfigurasi model: tetap baseline.
- Epoch lanjutan: 21–30.
- Global step akhir: 14.070.
- Checkpoints: `latest.pt`, `epoch_025.pt`, dan `epoch_030.pt`.
- Grid: `outputs/runs/optimized-30/generated_images/digits_epoch_030.png`.
- Plot: `outputs/runs/optimized-30/plots/loss_history.png`.
- Metrics: `outputs/runs/optimized-30/metrics/training_metrics.csv`.

Loss epoch 30:

| Epoch | Discriminator loss | Generator loss |
| --- | --- | --- |
| 21 | 1.247491 | 0.960269 |
| 25 | 1.271063 | 0.921290 |
| 30 | 1.286401 | 0.888098 |

Grid epoch 30 tetap menampilkan digit 0–9 yang dikenali secara visual. Namun evaluasi centroid terhadap class mean MNIST test menghasilkan akurasi 60% pada baseline dan lanjutan 30 epoch, dengan mean distance sample utama meningkat dari 0.199524 menjadi 0.214507 pada lanjutan. Lanjutan belum terbukti lebih baik secara objektif daripada baseline, sehingga baseline epoch 20 dipertahankan sebagai hasil referensi utama. Lanjutan dicatat sebagai percobaan terkontrol, bukan replacement otomatis.

### Pengujian final

- 12 unit tests selesai dijalankan: 10 lulus dan 2 real-MNIST integration test dilewati saat suite default.
- 8 real-MNIST tests/pengujian integration: seluruhnya lulus pada run terpisah dengan cache lokal.
- Resume epoch 20 pada CUDA berhasil memuat checkpoint, memvalidasi konfigurasi, menghasilkan ulang grid, dan merender plot dari CSV.
