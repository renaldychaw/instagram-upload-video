# Instagram Multi-Video Uploader

Web app untuk upload beberapa video sekaligus ke Instagram menggunakan Python + Flask.

## Fitur

- Login Instagram langsung dari browser (support 2FA)
- Drag & drop multiple video sekaligus
- Caption berbeda untuk tiap video
- Pilih posting sebagai **Feed** atau **Reel**
- Upload satu per satu atau semua sekaligus
- Status upload real-time
- Session tersimpan (tidak perlu login ulang)

## Tech Stack

- **Backend**: Python, Flask, [instagrapi](https://github.com/subzeroid/instagrapi)
- **Frontend**: HTML, CSS, Vanilla JavaScript

## Prasyarat

- Python 3.10+
- Akun Instagram Personal

## Instalasi

```bash
# Clone repository
git clone https://github.com/USERNAME/instagram-upload-video.git
cd instagram-upload-video

# Buat virtual environment
python -m venv venv

# Aktifkan venv
# Windows:
.\venv\Scripts\Activate.ps1
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Menjalankan

```bash
python app.py
```

Buka browser ke `http://localhost:5000`

## Cara Pakai

1. Login dengan username & password Instagram
2. Drag & drop video yang ingin diposting
3. Isi caption dan pilih tipe (Feed / Reel) untuk tiap video
4. Klik **Upload Semua** atau upload satu per satu

## Struktur Project

```
instagram-upload-video/
├── app.py              ← Backend Flask & API
├── requirements.txt    ← Python dependencies
├── .env.example        ← Contoh konfigurasi
├── .gitignore
├── uploads/            ← Folder sementara (di-ignore git)
└── templates/
    └── index.html      ← Web UI
```

## Konfigurasi (opsional)

Salin `.env.example` menjadi `.env`:

```bash
cp .env.example .env
```

## Peringatan

> Library `instagrapi` bukan API resmi Instagram/Meta. Penggunaan berlebihan dapat menyebabkan akun dibatasi atau diblokir. Gunakan dengan bijak dan pada akun yang tidak kritis.

## Lisensi

MIT
