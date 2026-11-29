# YouTube Clipper Skill

> Pemotong video YouTube berbasis AI untuk Claude Code. Unduh video, buat bab semantik, potong segmen, terjemahkan subtitle ke format bilingual, dan bakar subtitle ke dalam video.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

English | [简体中文](README.zh-CN.md) | [Bahasa Indonesia](README.id.md)

[Fitur](#fitur) • [Instalasi](#instalasi) • [Persyaratan](#persyaratan) • [Penggunaan](#penggunaan) • [Konfigurasi](#konfigurasi) • [Contoh](#contoh) • [Fitur unggul](#fitur-unggul) • [Pemecahan masalah](#pemecahan-masalah) • [Dokumentasi](#dokumentasi) • [Kontribusi](#kontribusi) • [Lisensi](#lisensi) • [Ucapan terima kasih](#ucapan-terima-kasih)

---

## Fitur

- **Analisis semantik AI**: bab dibuat per 2-5 menit berdasarkan isi video, bukan pembagian waktu yang seragam
- **Pemotongan presisi**: FFmpeg memotong segmen dengan waktu yang akurat hingga tingkat frame
- **Subtitle bilingual**: terjemahan batch ke Inggris/Indonesia memangkas panggilan API hingga 95%
- **Pembakaran subtitle**: subtitle bilingual disematkan permanen ke dalam video, gayanya bisa diatur
- **Ringkasan konten**: konten media sosial (Xiaohongshu, Douyin, WeChat) dibuat otomatis

---

## Instalasi

### Opsi 1: npx skills (disarankan)

```bash
npx skills add https://github.com/op7418/Youtube-clipper-skill
```

Perintah ini menginstal skill ke `~/.claude/skills/youtube-clipper/`.

### Opsi 2: instalasi manual

```bash
git clone https://github.com/op7418/Youtube-clipper-skill.git
cd Youtube-clipper-skill
bash install_as_skill.sh
```

Skrip instalasi akan:
- menyalin berkas ke `~/.claude/skills/youtube-clipper/`
- menginstal dependensi Python (yt-dlp, pysrt, python-dotenv)
- memeriksa dependensi sistem (Python, yt-dlp, FFmpeg)
- membuat berkas konfigurasi `.env`

---

## Persyaratan

### Dependensi sistem

| Dependensi | Versi | Tujuan | Instalasi |
|------------|-------|--------|-----------|
| **Python** | 3.8+ | Eksekusi skrip | [python.org](https://www.python.org/downloads/) |
| **yt-dlp** | Terbaru | Unduhan YouTube | `brew install yt-dlp` (macOS)<br>`sudo apt install yt-dlp` (Ubuntu)<br>`pip install yt-dlp` (pip) |
| **FFmpeg dengan libass** | Terbaru | Pemrosesan video dan pembakaran subtitle | `brew install ffmpeg-full` (macOS)<br>`sudo apt install ffmpeg libass-dev` (Ubuntu) |

### Paket Python

Skrip instalasi menginstal paket-paket ini otomatis:
- `yt-dlp`: pengunduh YouTube
- `pysrt`: pengurai subtitle SRT
- `python-dotenv`: pengelola variabel lingkungan

### Penting: dukungan libass di FFmpeg

**Pengguna macOS**: paket `ffmpeg` standar dari Homebrew tidak menyertakan libass, padahal libass dibutuhkan untuk membakar subtitle. Instal `ffmpeg-full`:

```bash
# Hapus ffmpeg standar (jika terinstal)
brew uninstall ffmpeg

# Instal ffmpeg-full (termasuk libass)
brew install ffmpeg-full
```

**Cek dukungan libass**:
```bash
ffmpeg -filters 2>&1 | grep subtitles
# Harus menghasilkan: subtitles    V->V  (...)
```

---

## Penggunaan

### Di Claude Code

Minta Claude memotong video YouTube:

```
Clip this YouTube video: https://youtube.com/watch?v=VIDEO_ID
```

atau

```
剪辑这个 YouTube 视频：https://youtube.com/watch?v=VIDEO_ID
```

atau

```
Potong video YouTube ini: https://youtube.com/watch?v=VIDEO_ID
```

### Alur kerja

1. **Pemeriksaan lingkungan**: yt-dlp, FFmpeg, dan dependensi Python dicek
2. **Unduh video**: video (hingga 1080p) dan subtitle bahasa Inggris diunduh
3. **Analisis bab**: Claude membaca subtitle lalu membagi video menjadi bab 2-5 menit
4. **Pilihan pengguna**: pilih bab yang akan dipotong dan opsi pemrosesan
5. **Pemrosesan**: video dipotong, subtitle diterjemahkan, subtitle dibakar kalau diminta
6. **Keluaran**: berkas tersusun di `./youtube-clips/<stempel waktu>/`

### Berkas keluaran

Untuk setiap bab yang dipotong:

```
./youtube-clips/20260122_143022/
└── Judul_Bab/
    ├── Judul_Bab_clip.mp4              # Klip asli (tanpa subtitle)
    ├── Judul_Bab_with_subtitles.mp4    # Dengan subtitle yang dibakar
    ├── Judul_Bab_bilingual.srt         # Berkas subtitle bilingual
    └── Judul_Bab_summary.md            # Konten media sosial
```

---

## Konfigurasi

Skill ini memakai variabel lingkungan untuk penyesuaian. Edit `~/.claude/skills/youtube-clipper/.env`:

### Pengaturan utama

```bash
# Jalur FFmpeg (terdeteksi otomatis jika kosong)
FFMPEG_PATH=

# Direktori keluaran (default: direktori kerja saat ini)
OUTPUT_DIR=./youtube-clips

# Batas kualitas video (720, 1080, 1440, 2160)
MAX_VIDEO_HEIGHT=1080

# Ukuran batch terjemahan (20-25 disarankan)
TRANSLATION_BATCH_SIZE=20

# Bahasa target untuk terjemahan
TARGET_LANGUAGE=Bahasa Indonesia

# Durasi target bab dalam detik (180-300 disarankan)
TARGET_CHAPTER_DURATION=180
```

`TARGET_LANGUAGE=Bahasa Indonesia` dipakai sebagai contoh. `中文` dan `English` juga bisa dipakai.

Daftar opsi lengkap ada di [.env.example](.env.example).

---

## Contoh

### Contoh 1: sorotan dari wawancara teknologi

**Masukan**:
```
Clip this video: https://youtube.com/watch?v=Ckt1cj0xjRM
```

**Keluaran** (bab yang dihasilkan AI):
```
1. [00:00 - 03:15] AGI sebagai kurva eksponensial, bukan titik waktu
2. [03:15 - 06:30] Kesenjangan China dalam pengembangan AI
3. [06:30 - 09:45] Dampak larangan ekspor chip
...
```

**Hasil**: pilih bab, lalu dapatkan klip dengan subtitle bilingual dan konten media sosial.

### Contoh 2: klip pendek dari kursus

**Masukan**:
```
Clip this lecture video and create bilingual subtitles: https://youtube.com/watch?v=LECTURE_ID
```

**Opsi**:
- Hasilkan subtitle bilingual: Ya
- Bakar subtitle ke dalam video: Ya
- Hasilkan ringkasan: Ya

**Hasil**: klip siap dibagikan di media sosial.

---

## Fitur unggul

### Analisis bab semantik

Skill ini memakai Claude untuk membaca isi video:
- memahami alur pembicaraan
- menemukan titik pergantian topik
- menulis judul dan ringkasan tiap bab
- memastikan tidak ada bagian yang terlewat

**Contoh**:
```
❌ Pemotongan mekanis: [0:00-30:00], [30:00-60:00]
✅ Analisis semantik AI:
   - [00:00-03:15] Definisi AGI
   - [03:15-07:30] Kondisi AI di China
   - [07:30-12:00] Dampak larangan chip
```

### Terjemahan batch

Dua puluh subtitle masuk dalam satu permintaan, bukan satu per satu:
- panggilan API turun 95%
- terjemahan 10x lebih cepat
- istilah teknis diterjemahkan lebih konsisten

### Format subtitle bilingual

Berkas subtitle berisi Inggris dan Indonesia:

```srt
1
00:00:00,000 --> 00:00:03,500
This is the English subtitle
Ini adalah subtitle bahasa Indonesia

2
00:00:03,500 --> 00:00:07,000
Another English line
Baris subtitle bahasa Indonesia lainnya
```

---

## Pemecahan masalah

### Pembakaran subtitle gagal

**Error**: `Option not found: subtitles` atau `filter not found`

**Solusi**: instal `ffmpeg-full` (macOS), atau pastikan `libass-dev` terpasang (Ubuntu):
```bash
# macOS
brew uninstall ffmpeg
brew install ffmpeg-full

# Ubuntu
sudo apt install ffmpeg libass-dev
```

### Unduhan lambat

**Solusi**: atur proxy di `.env`:
```bash
YT_DLP_PROXY=http://proxy-server:port
# atau
YT_DLP_PROXY=socks5://proxy-server:port
```

### Terjemahan gagal

**Penyebab**: kena batas API atau jaringan bermasalah.

**Solusi**: skill mencoba ulang sampai 3 kali. Kalau tetap gagal, periksa:
- koneksi jaringan
- status API Claude
- nilai `TRANSLATION_BATCH_SIZE` di `.env`, coba turunkan

### Nama berkas mengandung karakter khusus

**Masalah**: nama berkas dengan `:`, `/`, `?`, dan sejenisnya bisa memicu error.

**Solusi**: skill membersihkan nama berkas otomatis:
- karakter `/ \ : * ? " < > |` dihapus
- spasi diganti garis bawah
- panjang dibatasi 100 karakter

---

## Dokumentasi

- **[SKILL.md](SKILL.md)**: alur kerja dan detail teknis
- **[TECHNICAL_NOTES.md](TECHNICAL_NOTES.md)**: catatan implementasi dan keputusan desain
- **[FIXES_AND_IMPROVEMENTS.md](FIXES_AND_IMPROVEMENTS.md)**: catatan perubahan dan perbaikan bug
- **[references/](references/)**: panduan FFmpeg, yt-dlp, dan format subtitle

---

## Kontribusi

Kontribusi terbuka untuk siapa saja:
- laporkan bug lewat [GitHub Issues](https://github.com/op7418/Youtube-clipper-skill/issues)
- ajukan permintaan fitur
- buka pull request untuk perbaikan

---

## Lisensi

Proyek ini memakai Lisensi MIT. Lihat berkas [LICENSE](LICENSE).

---

## Ucapan terima kasih

- **[Claude Code](https://claude.ai/claude-code)**: alat CLI berbasis AI
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)**: pengunduh YouTube
- **[FFmpeg](https://ffmpeg.org/)**: alat pemrosesan video

---

<div align="center">

**Dibuat dengan ❤️ oleh [op7418](https://github.com/op7418)**

Kalau skill ini berguna, beri bintang ⭐️

</div>
