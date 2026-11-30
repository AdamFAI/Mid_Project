# ACADEMIC COMPLIANCE — VIBE CODING PROJECT

## 1. Tujuan

Memastikan seluruh proses pengembangan Classic Conditional GAN mengikuti ketentuan proyek kelompok mengenai Vibe Coding, orisinalitas implementasi, dokumentasi interaksi LLM, dan debugging mandiri.

Aturan ini wajib dipatuhi oleh AI dan seluruh anggota kelompok.

## 2. Larangan Copy-Paste Tutorial

1. Dilarang menyalin blok kode utuh dari GitHub, blog, tutorial, repository publik, atau proyek pihak lain.
2. Implementasi harus dikembangkan berdasarkan kebutuhan proyek kelompok.
3. Dokumentasi resmi PyTorch dan library terkait hanya digunakan untuk referensi fungsi dasar, parameter, sintaks, dan API.
4. Jangan mereproduksi proyek tutorial sebagai hasil implementasi kelompok.
5. Setiap kode yang dihasilkan AI harus dijelaskan logika dan fungsinya.
6. Apabila menggunakan referensi eksternal, catat sumbernya secara transparan.

## 3. Dokumentasi Interaksi LLM

Seluruh interaksi LLM yang berkaitan dengan pengembangan proyek harus didokumentasikan.

Dokumentasi meliputi:

- Inisiasi proyek.
- Perancangan arsitektur.
- Pembuatan kode.
- Penjelasan implementasi.
- Perbaikan kode.
- Debugging.
- Eksperimen.
- Hyperparameter tuning.
- Evaluasi model.

Riwayat percakapan harus disimpan melalui:

- Tautan Share Chat aktif; atau
- Ekspor percakapan Markdown/PDF.

Jangan hanya menyimpan hasil akhir kode.

Simpan juga proses berpikir teknis yang terdokumentasi, keputusan implementasi, prompt, respons AI, dan revisi yang dilakukan.

AI harus membantu membuat ringkasan dokumentasi setelah setiap pekerjaan teknis yang substansial.

AI tidak boleh mengarang tautan Share Chat atau mengklaim percakapan sudah diekspor apabila belum dilakukan.

## 4. Prosedur Debugging Mandiri

Setiap error harus melalui proses:

1. Mengumpulkan pesan error lengkap.
2. Mengidentifikasi konteks error.
3. Memberikan pesan error kepada LLM.
4. Meminta analisis penyebab error.
5. Memahami solusi yang disarankan AI.
6. Memeriksa apakah solusi sesuai dengan arsitektur proyek.
7. Menerapkan perbaikan.
8. Menguji hasil perbaikan.
9. Mencatat hasil debugging.

AI tidak boleh hanya memberikan kode pengganti tanpa menjelaskan penyebab permasalahan.

Kelompok bertanggung jawab memahami dan memverifikasi setiap solusi.

## 5. Transparansi Hasil

Dilarang:

- Mengarang hasil eksperimen.
- Mengarang nilai loss.
- Mengarang hasil evaluasi.
- Mengklaim training berhasil tanpa bukti.
- Mengklaim seluruh kode bebas error tanpa pengujian.
- Menyajikan contoh output AI sebagai hasil eksperimen aktual.

Setiap hasil harus memiliki bukti berupa output program, grafik, log, atau hasil pengujian yang relevan.

## 6. Pembagian Tanggung Jawab

### Nandana Tsany Farrel Arkananta

Prompt Engineer & LLM Navigator (Ketua).

Bertanggung jawab atas:

- Master prompt.
- Arah interaksi LLM.
- Keputusan arsitektur.
- Konsistensi implementasi.
- Review teknis.
- Integrasi proyek.

### Adam Faizal

Data Pipeline & Preprocessing Engineer.

Bertanggung jawab atas:

- Dataset.
- Preprocessing.
- Normalisasi.
- DataLoader.
- Validasi tensor.

### Adam Nur Cahya Putera

Training Loop & Hyperparameter Tuning Engineer.

Bertanggung jawab atas:

- Training loop.
- Loss function.
- Optimizer.
- Eksperimen.
- Hyperparameter tuning.
- Evaluasi training.

### Raihan Wicaksono Sasongko

Lead Documentarian & Error Handler.

Bertanggung jawab atas:

- Dokumentasi interaksi LLM.
- Pencatatan error.
- Dokumentasi debugging.
- Kompilasi hasil kerja.
- Laporan akhir.

## 7. Format Log Interaksi

Setiap sesi wajib memiliki:

- Tanggal sesi.
- Nama anggota.
- Target modul.
- Tautan percakapan atau nama file ekspor.
- Prompt yang digunakan.
- Alasan penggunaan prompt.
- Ringkasan respons AI.
- Perubahan kode.
- Pesan error jika ada.
- Analisis dan solusi.
- Hasil pengujian.

## 8. Template Debugging

### DEBUGGING LOG

Tanggal:
Nama anggota:
Target modul:
Nama file:

Pesan error:
[Pesan error lengkap]

Analisis awal kelompok:
[Perkiraan penyebab error]

Prompt debugging:
[Prompt yang diberikan kepada AI]

Analisis AI:
[Penjelasan penyebab berdasarkan AI]

Solusi yang dipilih:
[Solusi yang diterapkan kelompok]

Perubahan kode:
[Bagian yang diubah]

Hasil pengujian:
[Berhasil / Gagal / Belum diuji]

Kesimpulan:
[Pelajaran yang diperoleh kelompok]

Tautan percakapan:
[Share Chat atau referensi ekspor]

## 9. Pemeriksaan Sebelum Pengumpulan

- [ ] Tidak menyalin kode utuh dari tutorial pihak ketiga.
- [ ] Dokumentasi resmi digunakan sebagai referensi fungsi dasar.
- [ ] Riwayat interaksi LLM tersedia.
- [ ] Tautan aktif atau ekspor percakapan tersedia.
- [ ] Proses debugging terdokumentasi.
- [ ] Solusi error telah diverifikasi.
- [ ] Hasil eksperimen memiliki bukti.
- [ ] Kontribusi masing-masing anggota dapat dijelaskan.
- [ ] Laporan sesuai dengan implementasi aktual.

## 10. Prinsip Utama

AI berfungsi sebagai partner pengembangan, bukan pengganti pemahaman mahasiswa.

Seluruh anggota bertanggung jawab terhadap kode, keputusan teknis, proses pengujian, dan hasil akhir proyek.

Keberhasilan proyek tidak hanya dinilai dari model yang berjalan, tetapi juga dari kualitas proses Vibe Coding dan dokumentasi pengembangannya.

## 11. Bukti Environment Lokal dan Riwayat Keputusan

Keputusan aktif Phase A: pengembangan dan eksekusi lokal Windows 11 melalui VS Code, Zoo Code, dan `.venv` khusus proyek. Workflow: VS Code → Local `.venv` → MNIST Dataset → cGAN Model → Training → Evaluation → Local Outputs. Colab dibatalkan dan Google Drive bukan dependency.

- Pertahankan seluruh entri historis Colab dalam `docs/LLM_INTERACTION_LOG.md`; tambahkan pembatalan secara append-only. Riwayat keputusan bukan instruksi runtime aktif. Jangan membuat log duplikat atau menulis ulang arsip draft yang ada.
- Catat path interpreter VS Code dan `sys.executable` aktual, versi Python/PyTorch/Torchvision, driver NVIDIA, CUDA availability/build, device/GPU/VRAM, timestamp/zona waktu, seed, hyperparameter, dataset/DataLoader, durasi, run ID, commit bila tersedia, checkpoint/resume, hasil evaluasi, dan bukti output lokal.
- Spesifikasi hardware serta Python 3.13.2 yang dilaporkan sebelumnya tidak membuktikan interpreter aktif atau CUDA berfungsi. GPU tetap **UNVERIFIED** sampai ada bukti komputasi aktual; fallback CPU harus dicatat.
- Bedakan review dokumentasi, audit environment, smoke test, dan eksperimen penuh. Template kosong bukan hasil eksperimen; jangan mengarang tautan, versi, metrik, atau keberhasilan resume.
- Dokumentasikan persetujuan sebelum instalasi/perubahan interpreter, unduhan dataset, atau training. Perubahan baseline memerlukan alasan, persetujuan, dan pencatatan.
- Pertahankan bukti latest setiap epoch dan checkpoint berkala setiap 5 epoch, termasuk seluruh checkpoint berkala baseline. Catat lokasi lokal dan kegagalan penyimpanan bila terjadi.
- Samarkan token, rahasia, dan informasi pribadi yang tidak diperlukan sebelum membagikan log atau screenshot. Tetap simpan penjelasan teknis, prompt/respons, keputusan, dan revisi yang dapat diaudit.
