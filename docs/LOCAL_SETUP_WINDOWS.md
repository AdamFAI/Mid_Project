# Setup lokal Windows pada laptop lain

Panduan CLASSIC-CGAN-MNIST untuk membuat environment baru di Windows/VS Code. Tidak mencakup download MNIST, implementasi model, atau training. Jangan menyalin `.venv` dari laptop lama: buat ulang dengan interpreter lokal.

## 1. Referensi yang sudah diuji

Hasil berikut berasal dari output pengguna pada 25 November 2026, bukan jaminan untuk laptop lain:

| Komponen             | Hasil pada laptop referensi                                              |
| -------------------- | ------------------------------------------------------------------------ |
| OS                   | Windows 11 (dilaporkan pengguna)                                         |
| Python               | 3.13.2, AMD64, 64-bit                                                    |
| pip                  | 24.3.1 di `.venv`                                                        |
| torch                | 2.14.1+cu132                                                             |
| torchvision          | 0.29.1+cu132                                                             |
| NumPy                | 2.5.4                                                                    |
| Matplotlib           | 3.11.2                                                                   |
| tqdm                 | 4.70.1                                                                   |
| Pillow               | 13.0.0                                                                   |
| GPU                  | NVIDIA GeForce RTX 3050 Laptop GPU, 4 GB                                 |
| Driver               | 595.97                                                                   |
| Compute capability   | 8.6                                                                      |
| CUDA runtime PyTorch | 13.2                                                                     |
| Uji                  | Import, pip check, perkalian tensor CUDA 1024×1024 dan synchronize lulus |

Versi pendukung adalah hasil resolver saat pengujian, bukan lockfile. Pada instalasi referensi, NumPy/Pillow ikut dipasang dari langkah indeks PyTorch; langkah PyPI kemudian menampilkan `already satisfied`. Jangan mengklaim keduanya diunduh dari PyPI pada instalasi referensi.

Panduan ini memasang dependency pendukung melalui PyPI **sebelum** PyTorch untuk menghindari pengulangan masalah tersebut. Urutan baru ini belum dijalankan dalam sesi referensi: **UNVERIFIED sampai diuji**. Dependency transitif PyTorch tetap dapat diambil dari indeks PyTorch.

## 2. Prasyarat dan batas kompatibilitas

- Windows x64, Python **3.13.2 64-bit**, VS Code dan ekstensi Python Microsoft.
- Salin/checkout file proyek ke direktori lokal yang dipercaya. Jangan salin `.venv`, credential, atau token.
- GPU NVIDIA yang didukung wheel cu132 dan driver yang kompatibel. GPU lain tidak otomatis kompatibel hanya karena NVIDIA-SMI berhasil.
- Jika laptop tidak memiliki GPU NVIDIA yang kompatibel, STOP. Jalur CPU memerlukan keputusan terpisah; tidak ada fallback otomatis.
- Verifikasi ulang sumber resmi sebelum instalasi. Jangan mengganti versi/index diam-diam jika wheel tidak tersedia.
- Tidak perlu memasang CUDA Toolkit lokal untuk pemakaian wheel prebuilt ini. `nvcc` tidak ditemukan bukan penghalang tersendiri.
- Angka CUDA pada NVIDIA-SMI adalah kemampuan driver, bukan versi runtime PyTorch terpasang.
- Periksa ruang drive proyek dan temporary. Instalasi referensi mengurangi ruang bebas D: sekitar 3,36 GB secara neto; kebutuhan puncak download/ekstraksi lebih besar dan angka itu bukan minimum yang dijamin. Sisakan ruang untuk dataset dan checkpoint nanti.

Sumber resmi:

- https://pytorch.org/get-started/previous-versions/
- https://download.pytorch.org/whl/cu132/torch/
- https://download.pytorch.org/whl/cu132/torchvision/
- https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html
- https://pypi.org/simple

Pada audit referensi, wheel `cp313-cp313-win_amd64` tersedia untuk pasangan di atas dan dokumentasi NVIDIA memetakan CUDA 13.2 ke cabang R595. Tetap uji runtime pada laptop tujuan.

## 3. Konfigurasi path dan preflight

Buka terminal **PowerShell** VS Code (prompt `PS ...>`). Jika prompt `>>>`, keluar dengan `exit()`. Jalankan blok secara berurutan di terminal yang sama. Jangan menjalankan blok berikutnya jika ada error.

**Ubah tiga path di bawah sesuai laptop tujuan.** Path contoh bukan kewajiban memakai drive D:. Direktori temporary harus berada pada drive lokal dengan ruang cukup; gunakan D: jika tersedia. Tidak ada aktivasi venv yang diperlukan.

```powershell
$ErrorActionPreference = 'Stop'
$ProjectRoot = 'D:\Semester 7\GENAI\CLASSIC-CGAN-MNIST'
$BasePython = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python313\python.exe'
$InstallTemp = 'D:\Temp\CLASSIC-CGAN-MNIST-PIP'
$VenvRoot = Join-Path $ProjectRoot '.venv'
$VenvPython = Join-Path $VenvRoot 'Scripts\python.exe'

if (-not (Test-Path -LiteralPath $ProjectRoot -PathType Container)) {
    throw 'Project root tidak tersedia.'
}
if (-not (Test-Path -LiteralPath $BasePython -PathType Leaf)) {
    throw 'Python dasar tidak tersedia. Periksa path; jangan memilih interpreter sembarang.'
}
& $BasePython -I -B -c "import sys, struct; print(sys.executable); print(sys.version); print('Bits:', struct.calcsize('P')*8); assert sys.version_info[:3] == (3,13,2); assert struct.calcsize('P')*8 == 64; assert sys.prefix == sys.base_prefix"
if ($LASTEXITCODE -ne 0) { throw 'Interpreter dasar tidak sesuai.' }

Get-PSDrive -PSProvider FileSystem | Select-Object Name,Used,Free | Format-Table -AutoSize
Write-Host "Current TEMP: $env:TEMP"
Write-Host "Current TMP: $env:TMP"
nvidia-smi
if ($LASTEXITCODE -ne 0) { throw 'Pemeriksaan NVIDIA gagal. STOP dan periksa hardware/driver.' }

if (Test-Path -LiteralPath $VenvRoot) {
    throw '.venv sudah ada. Jangan timpa/hapus; audit environment tersebut dahulu.'
}
```

Review nama GPU, driver, dan ruang disk sebelum melanjutkan. Jangan memperbarui driver atau memasang Toolkit otomatis.

## 4. Buat environment baru

```powershell
Set-Location -LiteralPath $ProjectRoot
& $BasePython -I -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Pembuatan venv gagal. Pertahankan folder parsial untuk diagnosis.' }

& $VenvPython -I -B -c "import sys, struct, os; print('Executable:', sys.executable); print('Version:', sys.version); print('Prefix:', sys.prefix); print('Base prefix:', sys.base_prefix); assert sys.version_info[:3] == (3,13,2); assert struct.calcsize('P')*8 == 64; assert sys.prefix != sys.base_prefix; assert os.path.normcase(os.path.abspath(sys.executable)) == os.path.normcase(os.path.abspath(sys.argv[1]))" $VenvPython
if ($LASTEXITCODE -ne 0) { throw 'Verifikasi venv gagal.' }
& $VenvPython -I -B -m pip --version
if ($LASTEXITCODE -ne 0) { throw 'pip tidak tersedia di venv.' }
```

Modul venv mem-bootstrap pip bawaan; tidak perlu upgrade pip. `.venv\.gitignore` yang dibuat Python bukan inisialisasi Git repository.

## 5. Instalasi dependency

Blok ini ditujukan untuk **venv baru**. Ia berhenti jika torch/torchvision sudah terpasang agar tidak mengganti paket yang ada secara otomatis.

TEMP/TMP hanya diubah pada proses PowerShell saat ini dan child process. `finally` memulihkannya ketika blok selesai/gagal; jangan mematikan paksa terminal karena pemulihan tidak dapat dijamin jika proses dihentikan paksa. Tidak ada penghapusan folder temporary oleh script.

```powershell
& $VenvPython -I -B -c "from importlib.metadata import distributions; installed = {d.metadata['Name'].lower() for d in distributions() if d.metadata['Name']}; found = installed.intersection({'torch', 'torchvision'}); print('Existing torch packages:', found); assert not found, 'Audit installed packages before continuing'"
if ($LASTEXITCODE -ne 0) { throw 'Preflight paket gagal.' }

$PreviousTemp = $env:TEMP
$PreviousTmp = $env:TMP
try {
    if (Test-Path -LiteralPath $InstallTemp) {
        if (-not (Test-Path -LiteralPath $InstallTemp -PathType Container)) {
            throw 'Lokasi temporary bukan direktori.'
        }
    } else {
        New-Item -ItemType Directory -Force -Path $InstallTemp | Out-Null
    }
    $env:TEMP = $InstallTemp
    $env:TMP = $InstallTemp
    & $VenvPython -I -B -c "import tempfile, os, sys; print('Install TEMP:', tempfile.gettempdir()); assert os.path.normcase(os.path.realpath(tempfile.gettempdir())) == os.path.normcase(os.path.realpath(sys.argv[1]))" $InstallTemp
    if ($LASTEXITCODE -ne 0) { throw 'Verifikasi temporary gagal.' }

    # Resolver PyPI memilih versi pendukung; hasil dapat berbeda dari referensi.
    & $VenvPython -I -m pip install --no-cache-dir --only-binary=:all: --index-url https://pypi.org/simple numpy matplotlib tqdm pillow
    if ($LASTEXITCODE -ne 0) { throw 'Instalasi dependency pendukung gagal. STOP.' }

    & $VenvPython -I -m pip install --no-cache-dir --only-binary=:all: --index-url https://download.pytorch.org/whl/cu132 torch==2.14.1 torchvision==0.29.1
    if ($LASTEXITCODE -ne 0) { throw 'Instalasi PyTorch CUDA gagal. STOP.' }

    & $VenvPython -I -m pip check
    if ($LASTEXITCODE -ne 0) { throw 'Dependency conflict. STOP.' }
    & $VenvPython -I -m pip list
    if ($LASTEXITCODE -ne 0) { throw 'pip list gagal.' }
}
finally {
    $env:TEMP = $PreviousTemp
    $env:TMP = $PreviousTmp
    Write-Host "Restored TEMP: $env:TEMP"
    Write-Host "Restored TMP: $env:TMP"
    Get-PSDrive -PSProvider FileSystem | Select-Object Name,Used,Free | Format-Table -AutoSize
}
```

Periksa log `Looking in indexes` dan URL unduhan. Jangan gunakan extra index/mirror tidak dikenal, `--trusted-host`, atau menonaktifkan TLS. Jika konfigurasi pip setempat menambahkan sumber lain, hentikan dan review konfigurasi sebelum melanjutkan. `-I` mengisolasi Python, tetapi bukan jaminan semua konfigurasi pip diabaikan.

Jika resolver mengganti dependency pendukung saat memasang torch, catat versi/sumber aktual dan review; jangan menganggap sumbernya tetap PyPI. Panduan ini bukan lockfile dengan hash dan tidak menjamin reproduksi bit-for-bit.

## 6. Verifikasi import dan operasi CUDA nyata

Jangan menyatakan GPU berhasil hanya dari NVIDIA-SMI atau `is_available()`. Jalankan seluruh tes berikut. Tidak ada dataset diunduh; `datasets` hanya diimpor.

```powershell
@'
import os
import sys
import struct
import torch
import torchvision
import numpy
import matplotlib
import tqdm
import PIL
from PIL import Image
from torchvision import datasets, transforms

print('Python executable:', sys.executable)
print('Python version:', sys.version)
print('Bits:', struct.calcsize('P') * 8)
print('Prefix:', sys.prefix)
print('Base prefix:', sys.base_prefix)
assert sys.version_info[:3] == (3, 13, 2)
assert struct.calcsize('P') * 8 == 64
assert sys.prefix != sys.base_prefix
assert os.path.normcase(os.path.abspath(sys.executable)) == os.path.normcase(os.path.abspath(sys.argv[1]))

for name, module in [('torch', torch), ('torchvision', torchvision), ('numpy', numpy), ('matplotlib', matplotlib), ('tqdm', tqdm), ('Pillow', PIL)]:
    print(name + ':', module.__version__)
print('Dependency imports: PASS')
assert torch.__version__ == '2.14.1+cu132'
assert torchvision.__version__ == '0.29.1+cu132'
print('CUDA build:', torch.version.cuda)
print('CUDA compiled:', torch.backends.cuda.is_built())
print('CUDA available:', torch.cuda.is_available())
assert torch.version.cuda == '13.2'
assert torch.backends.cuda.is_built()
if not torch.cuda.is_available():
    raise RuntimeError('CUDA unavailable. STOP; no CPU fallback.')

assert torch.cuda.device_count() >= 1
for index in range(torch.cuda.device_count()):
    print(f'GPU {index}:', torch.cuda.get_device_name(index))
    print(f'Capability {index}:', torch.cuda.get_device_capability(index))
print('Compiled architectures:', torch.cuda.get_arch_list())

# Laptop lain boleh memiliki model GPU berbeda; review nama GPU yang tercetak.
a = torch.randn(1024, 1024, device='cuda:0')
b = torch.randn(1024, 1024, device='cuda:0')
result = a @ b
torch.cuda.synchronize(0)
assert result.is_cuda
assert torch.isfinite(result).all().item()
print('Result device:', result.device)
print('CUDA tensor computation: PASS')
free, total = torch.cuda.mem_get_info(0)
print('GPU memory free (bytes):', free)
print('GPU memory total (bytes):', total)
print('CUDA runtime verification: PASS')
'@ | & $VenvPython -I -B -u - $VenvPython
if ($LASTEXITCODE -ne 0) { throw 'Import/CUDA test FAILED. Pertahankan instalasi untuk diagnosis.' }

& $VenvPython -I -B -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Final pip check gagal.' }
& $VenvPython -I -B -m pip --version
if ($LASTEXITCODE -ne 0) { throw 'Pemeriksaan pip gagal.' }
Get-PSDrive -PSProvider FileSystem | Select-Object Name,Used,Free | Format-Table -AutoSize
Write-Host "TEMP: $env:TEMP"
Write-Host "TMP: $env:TMP"
```

Import library dapat membuat cache runtime di profil pengguna. Flag `-B` mencegah penulisan bytecode oleh Python, bukan seluruh cache library. Jangan mengklaim tidak ada perubahan filesystem di luar venv tanpa audit.

## 7. Pilih interpreter VS Code

Setelah setup lulus:

1. Buka Command Palette → **Python: Select Interpreter**.
2. Pilih `<ProjectRoot>\.venv\Scripts\python.exe`.
3. Buka REPL baru, jalankan `import sys; print(sys.executable)`.
4. Periksa konfigurasi Run/Debug secara terpisah jika masih menggunakan interpreter lain.

Tidak perlu menjalankan `Activate.ps1` atau mengubah execution policy. Semua perintah dalam panduan menggunakan executable eksplisit.

## 8. Checklist pelaporan dan kegagalan

Catat hasil aktual, jangan menyalin status PASS dari laptop referensi:

| Item                              | Hasil laptop tujuan | Status     |
| --------------------------------- | ------------------- | ---------- |
| Python executable/version/bitness | Belum diuji         | UNVERIFIED |
| Isolasi dan pip version           | Belum diuji         | UNVERIFIED |
| torch/torchvision version         | Belum diuji         | UNVERIFIED |
| NumPy/Matplotlib/tqdm/Pillow      | Belum diuji         | UNVERIFIED |
| Driver, GPU, compute capability   | Belum diuji         | UNVERIFIED |
| CUDA build/availability           | Belum diuji         | UNVERIFIED |
| Tensor CUDA dan synchronize       | Belum diuji         | UNVERIFIED |
| pip check                         | Belum diuji         | UNVERIFIED |
| TEMP/TMP instalasi dan pemulihan  | Belum diuji         | UNVERIFIED |
| Disk sebelum/sesudah              | Belum diuji         | UNVERIFIED |
| Sumber paket dan perubahan folder | Belum diuji         | UNVERIFIED |

Gunakan VERIFIED hanya dengan output, FAILED untuk tes yang gagal, dan UNVERIFIED jika belum dijalankan.

Jika gagal:

- Simpan output lengkap dan traceback; redaksi token/credential jika muncul sebelum membagikannya.
- Jangan menghapus venv/paket atau mengulang instalasi tanpa menilai keadaan parsial.
- Wheel tidak ditemukan: review Python ABI, arsitektur OS, versi dan index resmi; jangan fallback ke source build atau downgrade otomatis.
- Import/DLL/CUDA gagal: review traceback, driver, runtime wheel dan dukungan GPU; NVIDIA-SMI sukses tidak membuktikan tensor CUDA akan sukses.
- Ruang disk habis: hentikan dan review penggunaan disk; jangan membersihkan folder yang sudah ada secara otomatis.
- pip check gagal: laporkan konflik; jangan memperbaiki dengan upgrade/downgrade arbitrer.

**STOP setelah environment diverifikasi.** Kelulusan uji ini bukan bukti training cGAN, batch 128, checkpoint/resume, atau data pipeline berhasil. Tahap MNIST dan training memerlukan review/persetujuan terpisah. Panduan ini tidak mengubah requirements.txt, baseline, driver, CUDA Toolkit, atau Git repository.
