# PROJECT IDENTITY — CLASSIC CONDITIONAL GAN

## 1. Identitas Proyek

Nama proyek:

Implementasi Classic Conditional Generative Adversarial Network (cGAN) untuk Generasi Gambar Digit MNIST Berdasarkan Label Kelas.

Bidang: Generative AI / Deep Learning / Computer Vision.

Framework: Python dan PyTorch.

Dataset: MNIST.

### Environment aktif — Phase A, 25 November 2026

Pengembangan dan eksekusi wajib lokal melalui Visual Studio Code di Windows 11, dengan Zoo Code sebagai AI assistant dan Python virtual environment khusus proyek (`.venv`). Strategi Google Colab dibatalkan; Google Drive bukan dependency dan tidak ada workflow eksekusi cloud.

Workflow: VS Code → Local `.venv` → MNIST Dataset → cGAN Model → Training → Evaluation → Local Outputs.

Target GPU adalah NVIDIA RTX 3050 Laptop, bergantung pada verifikasi driver, kompatibilitas PyTorch/CUDA, dan komputasi GPU nyata. Sediakan fallback CPU dengan peringatan. Interpreter terpilih VS Code dan eksekusi GPU masih **UNVERIFIED**; laporan Python 3.13.2 sebelumnya tidak membuktikan interpreter aktif. Jangan mengubah baseline karena perangkat berbeda tanpa persetujuan.

Dataset dan artefak disimpan lokal menggunakan path relatif terhadap root proyek atau konfigurasi. Latest checkpoint disimpan setiap epoch; checkpoint berkala setiap 5 epoch dan seluruh checkpoint berkala baseline dipertahankan. Resume wajib memulihkan state kedua model, kedua optimizer, epoch, dan konfigurasi. Detail operasional mengikuti `02-development-rules.md`.

## 2. Tujuan Proyek

Membangun model Conditional GAN klasik yang mampu menghasilkan gambar digit tulisan tangan berdasarkan label kelas yang diberikan.

Model harus dapat menghasilkan digit 0 sampai 9 sesuai kondisi (class label) yang diterima Generator.

Contoh:

- Label 0 menghasilkan digit 0.
- Label 3 menghasilkan digit 3.
- Label 7 menghasilkan digit 7.

## 3. Dataset

Gunakan dataset MNIST dengan karakteristik:

- Resolusi gambar: 28 × 28 piksel.
- Channel: 1 (grayscale).
- Jumlah kelas: 10.
- Label: 0 sampai 9.
- Normalisasi pixel: [-1, 1].

Gunakan dataset MNIST standar dari sumber resmi melalui API dataset PyTorch.

Jangan mengganti dataset tanpa persetujuan Prompt Engineer.

## 4. Arsitektur Model

Implementasikan Classic Conditional GAN menggunakan Multi-Layer Perceptron (MLP).

### A. Generator

Fungsi: menghasilkan gambar digit berdasarkan random noise dan label kelas.

Input:

- Latent noise: 100 dimensi.
- One-hot class label: 10 dimensi.
- Total input: 110 dimensi.

Proses:

1. Concatenate noise dan one-hot label.
2. Fully Connected: 256 neuron.
3. Batch Normalization.
4. ReLU.
5. Fully Connected: 512 neuron.
6. Batch Normalization.
7. ReLU.
8. Fully Connected: 784 neuron.
9. Tanh.
10. Reshape menjadi [Batch, 1, 28, 28].

### B. Discriminator

Fungsi: membedakan gambar asli dan gambar hasil Generator dengan mempertimbangkan label kelas.

Input:

- Flattened image: 784 dimensi.
- One-hot class label: 10 dimensi.
- Total input: 794 dimensi.

Proses:

1. Flatten gambar menjadi 784 dimensi.
2. Concatenate gambar dan one-hot label.
3. Fully Connected: 512 neuron.
4. LeakyReLU.
5. Fully Connected: 256 neuron.
6. LeakyReLU.
7. Fully Connected: 1 neuron.
8. Output logits tanpa sigmoid.

## 5. Baseline Hyperparameters

Gunakan konfigurasi awal:

- Latent dimension: 100.
- Learning rate: 0.0002.
- Batch size: 128.
- Epoch: 20.
- Optimizer: Adam.
- Betas: (0.5, 0.999).
- Loss function: BCEWithLogitsLoss.
- Random seed: 42.

Konfigurasi ini merupakan baseline awal dan bukan konfigurasi final yang tidak boleh diubah.

Setiap perubahan hyperparameter harus memiliki alasan teknis dan dicatat dalam experiment log.

## 6. Batasan Arsitektur

- Gunakan Classic Conditional GAN.
- Gunakan MLP untuk Generator dan Discriminator.
- Tidak menggunakan pretrained model.
- Tidak menggunakan CNN sebagai pengganti arsitektur utama tanpa persetujuan.
- Tidak menggunakan Pix2Pix, CycleGAN, Diffusion Model, atau Transformer.
- Implementasikan mekanisme conditioning melalui concatenation.
- Pertahankan konsistensi dimensi tensor.
- Jangan menambahkan kompleksitas yang tidak diperlukan.

## 7. Target Akhir

Model harus mampu:

1. Menerima random noise dan label kelas.
2. Menghasilkan gambar digit MNIST.
3. Menghasilkan gambar dengan kondisi kelas 0–9.
4. Melakukan training menggunakan Generator dan Discriminator.
5. Menyimpan checkpoint model.
6. Menghasilkan visualisasi gambar.
7. Menampilkan grafik Generator loss dan Discriminator loss.
8. Memungkinkan evaluasi hasil generasi berdasarkan label.

## 8. Prinsip Teknis

Prioritaskan implementasi yang sederhana, modular, dapat dipahami, dan dapat diuji.

Jangan mengubah rancangan utama secara sepihak.

Setiap keputusan teknis harus dapat dijelaskan secara logis dan dapat dipertanggungjawabkan saat presentasi.
