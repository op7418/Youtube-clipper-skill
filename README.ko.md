# YouTube Clipper Skill

> AI 기반 영상 편집 도구. 동영상 다운로드, 의미 기반 챕터 생성, 구간 편집, 이중 자막 번역 및 영상에 자막 합성

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

[English](README.md) | 한국어

---

## 기능

- **AI 의미 분석** - 영상 내용을 이해하여 의미 있는 챕터 생성 (각 2-5분), 기계적인 시간 분할 방식이 아님
- **정밀 편집** - FFmpeg를 사용한 프레임 단위 정확도의 영상 구간 추출
- **이중 자막** - 자막을 한영 이중 언어로 일괄 번역, API 호출 95% 절감
- **자막 합성** - 이중 자막을 영상에 하드코딩, 커스텀 스타일 지원
- **콘텐츠 요약** - 소셜 미디어에 적합한 요약 자동 생성

---

## 설치

### 방법 1: npx skills (권장)

```bash
npx skills add https://github.com/op7418/Youtube-clipper-skill
```

자동으로 `~/.claude/skills/youtube-clipper/` 디렉토리에 설치됩니다.

### 방법 2: 수동 설치

```bash
git clone https://github.com/op7418/Youtube-clipper-skill.git
cd Youtube-clipper-skill
bash install_as_skill.sh
```

설치 스크립트 수행 작업:
- `~/.claude/skills/youtube-clipper/`에 파일 복사
- Python 의존성 설치 (yt-dlp, pysrt, python-dotenv)
- 시스템 의존성 확인 (Python, yt-dlp, FFmpeg)
- `.env` 설정 파일 생성

---

## 시스템 요구사항

### 필수 의존성

| 항목 | 버전 | 용도 | 설치 |
|------|------|------|------|
| **Python** | 3.8+ | 스크립트 실행 | [python.org](https://python.org) |
| **uv** | 최신 | Python 패키지 관리 | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| **yt-dlp** | 최신 | YouTube 다운로드 | `brew install yt-dlp` (macOS)<br>`apt install yt-dlp` (Ubuntu) |
| **FFmpeg (libass 포함)** | 최신 | 영상 처리, 자막 합성 | `brew install ffmpeg-full` (macOS)<br>`apt install ffmpeg libass-dev` (Ubuntu) |

### Python 패키지

설치 스크립트가 자동으로 설치:
```bash
uv pip install yt-dlp pysrt python-dotenv
```

### FFmpeg libass 지원 확인

**macOS 중요**: 기본 `ffmpeg`는 libass 미포함. `ffmpeg-full` 필수:

```bash
# 기본 ffmpeg 제거
brew uninstall ffmpeg

# ffmpeg-full 설치 (libass 포함)
brew install ffmpeg-full
```

**libass 지원 확인**:
```bash
ffmpeg -filters 2>&1 | grep subtitles
# 출력 예상: subtitles    V->V  (...)
```

---

## 사용 방법

### 기본 사용

YouTube 영상 편집 요청:

```
이 YouTube 동영상을 편집해줘: https://youtube.com/watch?v=VIDEO_ID
```

또는

```
Clip this YouTube video: https://youtube.com/watch?v=VIDEO_ID
```

### 작업 흐름

1. **환경 확인** - yt-dlp, FFmpeg, Python 의존성 확인
2. **동영상 다운로드** - 동영상 (최대 1080p)과 영문 자막 다운로드
3. **AI 챕터 분석** - 자막 분석하여 의미 있는 챕터 생성 (각 2-5분)
4. **사용자 선택** - 편집할 챕터와 처리 옵션 선택
5. **처리** - 영상 편집, 자막 번역, 자막 합성 (선택 시)
6. **출력** - `./youtube-clips/<타임스탬프>/`에 파일 구성

### 출력 파일

```
./youtube-clips/20260122_143022/
└── 챕터제목/
    ├── 챕터제목_clip.mp4              # 원본 편집본
    ├── 챕터제목_with_subtitles.mp4   # 자막 합성 버전
    ├── 챕터제목_bilingual.srt        # 이중 자막 파일
    └── 챕터제목_summary.md           # 소셜 미디어 요약
```

---

## 설정

환경 변수 커스터마이징: `~/.claude/skills/youtube-clipper/.env` 편집

### 주요 설정

```bash
# FFmpeg 경로 (비워두면 자동 감지)
FFMPEG_PATH=

# 출력 디렉토리
OUTPUT_DIR=./youtube-clips

# 영상 화질 제한 (720, 1080, 1440, 2160)
MAX_VIDEO_HEIGHT=1080

# 번역 배치 크기 (권장 20-25)
TRANSLATION_BATCH_SIZE=20

# 목표 언어
TARGET_LANGUAGE=한국어

# 목표 챕터 길이 (초, 권장 180-300)
TARGET_CHAPTER_DURATION=180
```

전체 옵션: [.env.example](.env.example) 참조

---

## 핵심 차별화 기능

### AI 의미 기반 챕터 분석

기계적 시간 분할 대신 Claude AI 사용:
- 내용의 의미 이해
- 자연스러운 주제 전환 지점 식별
- 의미 있는 챕터 제목과 요약 생성
- 완전한 커버리지 보장

**비교**:
```
기계적 분할: [0:00-30:00], [30:00-60:00]
AI 의미 분석:
   - [00:00-03:15] AGI 정의
   - [03:15-07:30] 한국의 AI 현황
   - [07:30-12:00] 칩 제재 영향
```

### 배치 번역 최적화

한 번에 20개 자막 번역:
- API 호출 95% 감소
- 속도 10배 향상
- 번역 일관성 향상

### 이중 자막 형식

영어와 한국어 동시 포함:

```srt
1
00:00:00,000 --> 00:00:03,500
This is the English subtitle
이것은 한국어 자막입니다
```

---

## 문제 해결

### FFmpeg 자막 합성 실패

**오류**: `Option not found: subtitles`

**해결**: `ffmpeg-full` 설치 확인

```bash
# macOS
brew uninstall ffmpeg
brew install ffmpeg-full

# Ubuntu
sudo apt install ffmpeg libass-dev
```

### 동영상 다운로드 속도 저하

**해결**: `.env`에서 프록시 설정

```bash
YT_DLP_PROXY=http://proxy-server:port
# 또는
YT_DLP_PROXY=socks5://proxy-server:port
```

### 자막 번역 실패

**원인**: API 속도 제한 또는 네트워크 문제

**해결**: 자동 재시도 (최대 3회). 계속 실패 시:
- 네트워크 연결 확인
- Claude API 상태 확인
- `.env`에서 `TRANSLATION_BATCH_SIZE` 감소

---

## 문서

- **[SKILL.md](SKILL.md)** - 전체 작업 흐름 및 기술 세부사항
- **[TECHNICAL_NOTES.md](TECHNICAL_NOTES.md)** - 구현 노트 및 설계 결정
- **[.env.example](.env.example)** - 환경 변수 설정 예시

---

## 라이선스

MIT License - [LICENSE](LICENSE) 참조

---

## 참고

- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** - YouTube 다운로드 엔진
- **[FFmpeg](https://ffmpeg.org/)** - 동영상 처리 도구
- **[uv](https://github.com/astral-sh/uv)** - Python 패키지 관리자
