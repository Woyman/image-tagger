# WD14 Image Tagger (Local Web App)

Aplikasi web lokal yang ringan untuk mengekstrak **tag / prompt dari gambar secara 100% offline** menggunakan model `SmilingWolf/wd-convnext-tagger-v3` (ONNX).

Cocok dipakai untuk membuat prompt gambar bagi **Stable Diffusion, SDXL, Pony, Illustrious, Draw Things, atau ComfyUI** tanpa perlu upload gambar ke server pihak ketiga.

## Fitur Utama

- **100% Offline & Privat** — setelah unduh model sekali di awal (~395 MB), semua proses berjalan langsung di komputer Anda.
- **Cepat & Ringan** — berjalan di CPU menggunakan ONNX Runtime (tidak wajib punya GPU NVIDIA / PyTorch).
- **Antarmuka Browser Simpel** — tinggal *drag & drop*, pilih file, atau paste gambar langsung (`Ctrl + V` / `Cmd + V`).
- **Filter Real-Time** — geser *threshold* atau ubah opsi format prompt tanpa perlu analisis ulang gambar.
- **Edit Tag Cepat** — klik tag mana saja untuk mencoret/mengecualikannya sebelum disalin.

## Persyaratan

- **Git**
- **Python 3.9 atau lebih baru**
- Koneksi internet **sekali di awal** untuk mengunduh dependensi dan file model (~500 MB total).

## Cara Install & Menjalankan

### 1. Clone repository

```bash
git clone https://github.com/Woyman/image-tagger.git
cd image-tagger
```

### 2. Buat virtual environment & install dependensi

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows (Command Prompt / PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Jalankan aplikasi

```bash
python app.py
```

*(Saat pertama kali dijalankan, aplikasi akan otomatis mengunduh model `SmilingWolf/wd-convnext-tagger-v3` ke folder `models/`. Setelah itu bisa dipakai sepenuhnya offline.)*

> **Shortcut macOS / Linux:** setelah langkah install selesai, selanjutnya cukup jalankan `./start.sh`.

### 4. Buka di browser

Buka alamat berikut di browser Anda:

```
http://127.0.0.1:7860
```

> **Ingin ganti port?** (misalnya jika `7860` sedang dipakai aplikasi lain):
> - **macOS / Linux:** `PORT=7861 python app.py`
> - **Windows (PowerShell):** `$env:PORT=7861; python app.py`

## Cara Pakai

1. **Masukkan gambar** lewat *drag & drop*, klik kotak upload, atau langsung tekan **`Ctrl + V`** (Windows/Linux) / **`Cmd + V`** (macOS) untuk paste gambar dari clipboard.
2. **Sesuaikan pengaturan di sebelah kiri:**
   - **General Threshold** *(default `0.35`)* — batas minimum keyakinan untuk tag umum (pose, pakaian, latar, dll). Makin kecil makin banyak tag keluar; makin besar makin ketat/akurat.
   - **Character Threshold** *(default `0.85`)* — batas minimum deteksi nama karakter anime/game.
   - **Ganti `_` → spasi** — ubah format `long_hair` menjadi `long hair` (lebih cocok untuk sebagian besar generator gambar).
   - **Escape `()`** — tambahkan `\` sebelum tanda kurung agar tidak terbaca sebagai bobot prompt (*prompt weighting*).
   - **Sertakan karakter / rating** — aktifkan atau matikan sesuai kebutuhan.
3. **Coret tag yang tidak diinginkan** — klik langsung tag di panel bawah untuk mengecualikan atau mengembalikannya ke prompt.
4. Klik **Copy Prompt**, lalu tempel ke aplikasi generator gambar pilihan Anda.

## Cara Mematikan Aplikasi

- Tekan **`Ctrl + C`** di jendela terminal tempat `app.py` sedang berjalan.
- Menutup tab browser atau me-restart komputer sepenuhnya aman—model sudah tersimpan lokal di folder `models/`, sehingga tidak perlu diunduh ulang saat dijalankan kembali.

## Struktur Folder

```text
.
├── app.py                 # Server lokal Flask & runner ONNX WD14 v3
├── templates/index.html   # Tampilan web UI (offline, tanpa CDN)
├── requirements.txt       # Daftar library Python
├── start.sh               # Shortcut untuk macOS / Linux
└── models/                # File model lokal (otomatis dibuat saat pertama kali jalan)
```
