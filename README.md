# UCWebDownloader - Utilitas Ekstraksi Tautan

UCWebDownloader adalah alat baris perintah (CLI) yang mengotomatiskan ekstraksi tautan unduhan video langsung dan metadata teknis dari folder berbagi UCWeb Drive menggunakan penelusuran direktori rekursif.

Alat ini menyediakan cara yang efisien untuk mengumpulkan URL sumber secara massal untuk kebutuhan pengarsipan atau alur kerja pemrosesan otomatis.

## Fitur

- **Pemindaian Rekursif**: Menelusuri subdirektori secara otomatis dengan perlindungan loop sirkular.
- **Antarmuka Terminal**: Pelacakan progres waktu nyata dan laporan status bertema.
- **Metadata File**: Mengambil ukuran file, stempel waktu pembuatan, dan detail kualitas video.
- **Ekstraksi Bersih**: Format output dioptimalkan agar mudah disalin dan ditempel dengan andal.

## Instalasi & Persiapan

1. Klon repositori:
   
   ```bash
   git clone https://github.com/RozhakDev/UCWebDownloader.git
   ```

2. Masuk ke direktori:
   
   ```bash
   cd UCWebDownloader
   ```

3. Instal dependensi:
   
   ```bash
   pip install -r requirements.txt
   ```

4. Jalankan aplikasi:
   
   ```bash
   python -m src.ucwebdownloader
   ```

## Pratinjau

![Pratinjau CLI](assets/screenshots/cli_preview.png)

## Struktur Folder

```text
UCWebDownloader/
├── src/
│   └── ucwebdownloader/
│       ├── cli/        # Antarmuka pengguna dan pemformatan
│       ├── core/       # Logika API dan ekstraksi
│       └── utils/      # Utilitas pembantu bersama
├── requirements.txt    # Dependensi proyek
└── README.md           # Dokumentasi proyek
```

## Persyaratan

- Python 3.8 atau lebih tinggi
- `requests`: Untuk menangani komunikasi API
- `rich`: Untuk gaya terminal dan animasi

## Catatan

> Seluruh aktivitas penggunaan alat ini merupakan tanggung jawab penuh pengguna. Pastikan untuk menggunakan utilitas ini secara bijak sesuai dengan kebijakan layanan penyedia konten dan batasan teknis yang berlaku.

## Lisensi

Didistribusikan di bawah Lisensi MIT. Lihat [LICENSE](LICENSE) untuk informasi lebih lanjut.