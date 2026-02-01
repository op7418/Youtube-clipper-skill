# YouTube Clipper Skill

> AI-powered YouTube video clipper. Download videos, generate semantic chapters, clip segments, translate subtitles to bilingual format, and burn subtitles into videos.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

English | [한국어](README.ko.md)

---

## Features

- **AI Semantic Analysis** - Generate fine-grained chapters (2-5 minutes) by understanding video content, not mechanical time splitting
- **Precise Clipping** - Use FFmpeg to extract video segments with frame-accurate timing
- **Bilingual Subtitles** - Batch translate subtitles with 95% API call reduction
- **Subtitle Burning** - Hardcode bilingual subtitles into videos with customizable styling
- **Content Summarization** - Auto-generate social media content

---

## Installation

### Option 1: npx skills (Recommended)

```bash
npx skills add https://github.com/op7418/Youtube-clipper-skill
```

Automatically installs to `~/.claude/skills/youtube-clipper/`.

### Option 2: Manual Installation

```bash
git clone https://github.com/op7418/Youtube-clipper-skill.git
cd Youtube-clipper-skill
bash install_as_skill.sh
```

Install script operations:
- Copy files to `~/.claude/skills/youtube-clipper/`
- Install Python dependencies (yt-dlp, pysrt, python-dotenv)
- Check system dependencies (Python, yt-dlp, FFmpeg)
- Create `.env` configuration file

---

## Requirements

### System Dependencies

| Dependency | Version | Purpose | Installation |
|------------|---------|---------|--------------|
| **Python** | 3.8+ | Script execution | [python.org](https://python.org) |
| **uv** | Latest | Python package management | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| **yt-dlp** | Latest | YouTube download | `brew install yt-dlp` (macOS)<br>`apt install yt-dlp` (Ubuntu) |
| **FFmpeg (libass)** | Latest | Video processing, subtitle burning | `brew install ffmpeg-full` (macOS)<br>`apt install ffmpeg libass-dev` (Ubuntu) |

### Python Packages

Install script automatically installs:
```bash
uv pip install yt-dlp pysrt python-dotenv
```

### FFmpeg libass Support

**macOS critical**: Standard `ffmpeg` lacks libass. Install `ffmpeg-full`:

```bash
# Remove standard ffmpeg
brew uninstall ffmpeg

# Install ffmpeg-full (includes libass)
brew install ffmpeg-full
```

**Verify libass support**:
```bash
ffmpeg -filters 2>&1 | grep subtitles
# Expected output: subtitles    V->V  (...)
```

---

## Usage

### Basic Usage

Request video clipping:

```
Clip this YouTube video: https://youtube.com/watch?v=VIDEO_ID
```

### Workflow

1. **Environment Check** - Verify yt-dlp, FFmpeg, Python dependencies
2. **Video Download** - Download video (max 1080p) and English subtitles
3. **AI Chapter Analysis** - Analyze subtitles to generate semantic chapters (2-5 min each)
4. **User Selection** - Select chapters to clip and processing options
5. **Processing** - Clip video, translate subtitles, burn subtitles (if requested)
6. **Output** - Organized files in `./youtube-clips/<timestamp>/`

### Output Files

```
./youtube-clips/20260122_143022/
└── Chapter_Title/
    ├── Chapter_Title_clip.mp4              # Original clip
    ├── Chapter_Title_with_subtitles.mp4    # With burned subtitles
    ├── Chapter_Title_bilingual.srt         # Bilingual subtitle file
    └── Chapter_Title_summary.md            # Social media content
```

---

## Configuration

Customize via environment variables: `~/.claude/skills/youtube-clipper/.env`

### Key Settings

```bash
# FFmpeg path (auto-detected if empty)
FFMPEG_PATH=

# Output directory
OUTPUT_DIR=./youtube-clips

# Video quality limit (720, 1080, 1440, 2160)
MAX_VIDEO_HEIGHT=1080

# Translation batch size (20-25 recommended)
TRANSLATION_BATCH_SIZE=20

# Target language
TARGET_LANGUAGE=Korean

# Target chapter duration (seconds, 180-300 recommended)
TARGET_CHAPTER_DURATION=180
```

Full options: [.env.example](.env.example)

---

## Key Differentiators

### AI Semantic Chapter Analysis

Uses Claude AI instead of mechanical time splitting:
- Understand content semantics
- Identify natural topic transitions
- Generate meaningful chapter titles and summaries
- Ensure complete coverage

**Comparison**:
```
Mechanical splitting: [0:00-30:00], [30:00-60:00]
AI semantic analysis:
   - [00:00-03:15] AGI definition
   - [03:15-07:30] AI landscape overview
   - [07:30-12:00] Industry impacts
```

### Batch Translation Optimization

Translate 20 subtitles at once:
- 95% API call reduction
- 10x faster translation
- Better consistency

### Bilingual Subtitle Format

Contains both English and target language:

```srt
1
00:00:00,000 --> 00:00:03,500
This is the English subtitle
이것은 한국어 자막입니다
```

---

## Troubleshooting

### FFmpeg Subtitle Burning Fails

**Error**: `Option not found: subtitles`

**Solution**: Install `ffmpeg-full`

```bash
# macOS
brew uninstall ffmpeg
brew install ffmpeg-full

# Ubuntu
sudo apt install ffmpeg libass-dev
```

### Slow Video Download

**Solution**: Set proxy in `.env`

```bash
YT_DLP_PROXY=http://proxy-server:port
# or
YT_DLP_PROXY=socks5://proxy-server:port
```

### Subtitle Translation Fails

**Cause**: API rate limiting or network issues

**Solution**: Automatic retry (max 3 attempts). If persistent:
- Check network connectivity
- Check Claude API status
- Reduce `TRANSLATION_BATCH_SIZE` in `.env`

---

## Documentation

- **[SKILL.md](SKILL.md)** - Complete workflow and technical details
- **[TECHNICAL_NOTES.md](TECHNICAL_NOTES.md)** - Implementation notes and design decisions
- **[.env.example](.env.example)** - Environment variable configuration

---

## License

MIT License - see [LICENSE](LICENSE)

---

## References

- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** - YouTube download engine
- **[FFmpeg](https://ffmpeg.org/)** - Video processing tool
- **[uv](https://github.com/astral-sh/uv)** - Python package manager
