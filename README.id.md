# YouTube Clipper Skill

> Pemotong video YouTube berbasis AI untuk Claude Code. Unduh video, buat bab semantik, klip segmen, terjemahkan subtitle ke format bilingual, dan bakar subtitle ke dalam video.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

English | [简体中文](README.zh-CN.md) | [Bahasa Indonesia](README.id.md)

[Fitur](#fitur) • [Instalasi](#instalasi) • [Persyaratan](#persyaratan) • [Penggunaan](#penggunaan) • [Konfigurasi](#konfigurasi) • [Contoh](#contoh) • [Fitur Unggul](#fitur-unggul) • [Pemecahan Masalah](#pemecahan-masalah) • [Dokumentasi](#dokumentasi) • [Kontribusi](#kontribusi) • [Lisensi](#lisensi) • [Ucapan Terima Kasih](#ucapan-terima-kasih)

---

## Fitur

- **Analisis Semantik AI** - Hasilkan bab yang detail (2-5 menit setiapnya) dengan memahami konten video, bukan hanya pemotongan waktu mekanis
- **Pemotongan Tepat** - Gunakan FFmpeg untuk mengekstrak segmen video dengan timing yang akurat hingga frame
- **Subtitle Bilingual** - Terjemahkan subtitle secara batch ke Inggris/Indonesia dengan pengurangan panggilan API 95%
- **Pembakaran Subtitle** - Hardcode subtitle bilingual ke dalam video dengan gaya yang dapat disesuaikan
- **Ringkasan Konten** - Hasilkan otomatis konten media sosial (Xiaohongshu, Douyin, WeChat)

---

## Instalasi

### Opsi 1: npx skills (Direkomendasikan)

```bash
npx skills add https://github.com/op7418/Youtube-clipper-skill
```

Perintah ini akan secara otomatis menginstal skill ke `~/.claude/skills/youtube-clipper/`.

### Opsi 2: Instalasi Manual

```bash
git clone https://github.com/op7418/Youtube-clipper-skill.git
cd Youtube-clipper-skill
bash install_as_skill.sh
```

Skrip instalasi akan:
- Salin berkas ke `~/.claude/skills/youtube-clipper/`
- Instal dependensi Python (yt-dlp, pysrt, python-dotenv)
- Periksa dependensi sistem (Python, yt-dlp, FFmpeg)
- Buat berkas konfigurasi `.env`

---

## Persyaratan

### Dependensi Sistem

| Dependensi | Versi | Tujuan | Instalasi |
|------------|-------|--------|-----------|
| **Python** | 3.8+ | Eksekusi skrip | [python.org](https://www.python.org/downloads/) |
| **yt-dlp** | Terbaru | Unduhan YouTube | `brew install yt-dlp` (macOS)<br>`sudo apt install yt-dlp` (Ubuntu)<br>`pip install yt-dlp` (pip) |
| **FFmpeg with libass** | Terbaru | Pemrosesan video & pembakaran subtitle | `brew install ffmpeg-full` (macOS)<br>`sudo apt install ffmpeg libass-dev` (Ubuntu) |

### Paket Python

Ini secara otomatis diinstal oleh skrip instalasi:
- `yt-dlp` - Pengunduh YouTube
- `pysrt` - Parser SRT subtitle
- `python-dotenv` - Pengelolaan variabel lingkungan

### Penting: Dukungan FFmpeg libass

**Pengguna macOS**: Paket `ffmpeg` standar dari Homebrew TIDAK mencakup dukungan libass (diperlukan untuk pembakaran subtitle). Anda harus menginstal `ffmpeg-full`:

```bash
# Hapus ffmpeg standar (jika terinstal)
brew uninstall ffmpeg

# Instal ffmpeg-full (termasuk libass)
brew install ffmpeg-full
```

**Verifikasi dukungan libass**:
```bash
ffmpeg -filters 2>&1 | grep subtitles
# Harus menghasilkan: subtitles    V->V  (...)
```

---

## Penggunaan

### Di Claude Code

Cukup katakan kepada Claude untuk memotong video YouTube:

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

### Alur Kerja

1. **Pemeriksaan Lingkungan** - Memverifikasi yt-dlp, FFmpeg, dan dependensi Python
2. **Unduhan Video** - Mengunduh video (hingga 1080p) dan subtitle bahasa Inggris
3. **Analisis Bab AI** - Claude menganalisis subtitle untuk menghasilkan bab semantik (2-5 menit setiapnya)
4. **Pilihan Pengguna** - Pilih bab mana yang akan dipotong dan opsi pemrosesan
5. **Pemrosesan** - Memotong video, menterjemahkan subtitle, membakar subtitle (jika diminta)
6. **Keluaran** - Berkas terorganisir di `./youtube-clips/<stempel-waktu>/`

### Berkas Keluaran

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

Skill ini menggunakan variabel lingkungan untuk penyesuaian. Edit `~/.claude/skills/youtube-clipper/.env`:

### Pengaturan Utama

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

`TARGET_LANGUAGE=Bahasa Indonesia` (contoh bahasa Indonesia). `中文` dan `English` juga valid.

Untuk opsi konfigurasi lengkap, lihat [.env.example](.env.example).

---

## Contoh

### Contoh 1: Ekstrak highlights dari wawancara teknologi

**Masukan**:
```
Clip this video: https://youtube.com/watch?v=Ckt1cj0xjRM
```

**Keluaran** (bab yang dihasilkan AI):
```
1. [00:00 - 03:15] AGI as an exponential curve, not a point in time
2. [03:15 - 06:30] China's gap in AI development
3. [06:30 - 09:45] The impact of chip bans
...
```

**Hasil**: Pilih bab → Dapatkan klip video dengan subtitle bilingual + konten media sosial

### Contoh 2: Buat klip pendek dari kursus

**Masukan**:
```
Clip this lecture video and create bilingual subtitles: https://youtube.com/watch?v=LECTURE_ID
```

**Opsi**:
- Hasilkan subtitle bilingual: Ya
- Bakar subtitle ke dalam video: Ya
- Hasilkan ringkasan: Ya

**Hasil**: Klip berkualitas tinggi siap dibagikan di platform media sosial

---

## Fitur Unggul

### Analisis Bab Semantik AI

Berbeda dengan pemotongan waktu mekanis, skill ini menggunakan AI Claude untuk:
- Memahami semantik konten
- Mengidentifikasi transisi topik alami
- Menghasilkan judul dan ringkasan bab yang bermakna
- Memastikan cakupan lengkap tanpa celah

**Contoh**:
```
❌ Pemotongan mekanis: [0:00-30:00], [30:00-60:00]
✅ Analisis semantik AI:
   - [00:00-03:15] AGI definition
   - [03:15-07:30] China's AI landscape
   - [07:30-12:00] Chip ban impacts
```

### Optimasi Terjemahan Batch

Menerjemahkan 20 subtitle sekaligus bukan satu per satu:
- Pengurangan panggilan API 95%
- Terjemahan 10x lebih cepat
- Konsistensi terjemahan yang lebih baik

### Format Subtitle Bilingual

Berkas subtitle yang dihasilkan berisi Inggris/Indonesia:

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

## Pemecahan Masalah

### Pembakaran subtitle FFmpeg gagal

**Error**: `Option not found: subtitles` atau `filter not found`

**Solusi**: Instal `ffmpeg-full` (macOS) atau pastikan `libass-dev` terinstal (Ubuntu):
```bash
# macOS
brew uninstall ffmpeg
brew install ffmpeg-full

# Ubuntu
sudo apt install ffmpeg libass-dev
```

### Unduhan video lambat

**Solusi**: Atur proxy di `.env`:
```bash
YT_DLP_PROXY=http://proxy-server:port
# atau
YT_DLP_PROXY=socks5://proxy-server:port
```

### Terjemahan subtitle gagal

**Penyebab**: Pembatasan API atau masalah jaringan

**Solusi**: Skill secara otomatis mencoba ulang hingga 3 kali. Jika terus-menerus gagal, periksa:
- Konektivitas jaringan
- Status API Claude
- Kurangi `TRANSLATION_BATCH_SIZE` di `.env`

### Karakter khusus dalam nama berkas

**Masalah**: Nama berkas dengan `:`, `/`, `?`, dll. dapat menyebabkan error

**Solusi**: Skill secara otomatis membersihkan nama berkas dengan:
- Menghapus karakter khusus: `/ \ : * ? " < > |`
- Mengganti spasi dengan garis bawah
- Membatasi panjang hingga 100 karakter

---

## Dokumentasi

- **[SKILL.md](SKILL.md)** - Detail alur kerja dan teknis lengkap
- **[TECHNICAL_NOTES.md](TECHNICAL_NOTES.md)** - Catatan implementasi dan keputusan desain
- **[FIXES_AND_IMPROVEMENTS.md](FIXES_AND_IMPROVEMENTS.md)** - Catatan perubahan dan perbaikan bug
- **[references/](references/)** - Panduan FFmpeg, yt-dlp, dan format subtitle

---

## Kontribusi

Kontribusi dipersilakan! Silakan:
- Laporkan bug melalui [GitHub Issues](https://github.com/op7418/Youtube-clipper-skill/issues)
- Ajukan permintaan fitur
- Buka pull request untuk perbaikan

---

## Lisensi

Proyek ini dilisensikan di bawah Lisensi MIT - lihat berkas [LICENSE](LICENSE) untuk detail.

---

## Ucapan Terima Kasih

- **[Claude Code](https://claude.ai/claude-code)** - Alat CLI berbasis AI
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** - Mesin unduhan YouTube
- **[FFmpeg](https://ffmpeg.org/)** - Penggerak pemrosesan video

---

<div align="center">

**Made with ❤️ by [op7418](https://github.com/op7418)**

If this skill helps you, please give it a ⭐️

</div>
