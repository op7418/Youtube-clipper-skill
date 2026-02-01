# YouTube Clipper Skill

> Claude Code를 위한 AI 기반 영상 편집 도구. 동영상 다운로드, 의미 기반 챕터 생성, 구간 편집, 이중 자막 번역 및 영상에 자막 합성

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

[English](README.md) | 한국어

[기능](#기능) • [설치](#설치) • [사용 방법](#사용-방법) • [시스템 요구사항](#시스템-요구사항) • [설정](#설정) • [문제 해결](#문제-해결)

---

## 기능

- **AI 의미 분석** - 영상 내용을 이해하여 의미 있는 챕터 생성 (각 2-5분), 기계적인 시간 분할 방식이 아님
- **정밀 편집** - FFmpeg를 사용한 프레임 단위 정확도의 영상 구간 추출
- **이중 자막** - 자막을 한영 이중 언어로 일괄 번역, API 호출 95% 절감
- **자막 합성** - 이중 자막을 영상에 하드코딩, 커스텀 스타일 지원
- **콘텐츠 요약** - 소셜 미디어에 적합한 요약 자동 생성 (네이버 블로그, 인스타그램, 유튜브 커뮤니티)

---

## 설치

### 방법 1: npx skills (권장)

```bash
npx skills add https://github.com/op7418/Youtube-clipper-skill
```

이 명령어는 자동으로 skill을 `~/.claude/skills/youtube-clipper/` 디렉토리에 설치합니다.

### 방법 2: 수동 설치

```bash
git clone https://github.com/op7418/Youtube-clipper-skill.git
cd Youtube-clipper-skill
bash install_as_skill.sh
```

설치 스크립트가 수행하는 작업:
- `~/.claude/skills/youtube-clipper/`에 파일 복사
- Python 의존성 설치 (yt-dlp, pysrt, python-dotenv)
- 시스템 의존성 확인 (Python, yt-dlp, FFmpeg)
- `.env` 설정 파일 생성

---

## 시스템 요구사항

### 시스템 의존성

| 의존성 | 버전 | 용도 | 설치 방법 |
|--------|------|------|----------|
| **Python** | 3.8+ | 스크립트 실행 | [python.org](https://www.python.org/downloads/) |
| **yt-dlp** | 최신 | YouTube 동영상 다운로드 | `brew install yt-dlp` (macOS)<br>`sudo apt install yt-dlp` (Ubuntu)<br>`pip install yt-dlp` (pip) |
| **FFmpeg with libass** | 최신 | 동영상 처리 및 자막 합성 | `brew install ffmpeg-full` (macOS)<br>`sudo apt install ffmpeg libass-dev` (Ubuntu) |

### Python 패키지

설치 스크립트가 자동으로 다음 패키지를 설치합니다:
- `yt-dlp` - YouTube 다운로더
- `pysrt` - SRT 자막 파서
- `python-dotenv` - 환경 변수 관리

### 중요: FFmpeg libass 지원

**macOS 사용자 주의**: Homebrew의 기본 `ffmpeg` 패키지는 libass를 지원하지 않습니다 (자막 합성에 필수). `ffmpeg-full`을 설치해야 합니다:

```bash
# 기본 ffmpeg 제거 (설치되어 있는 경우)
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

### Claude Code에서 사용

Claude에게 YouTube 동영상을 편집하도록 요청하기만 하면 됩니다:

```
이 YouTube 동영상을 편집해줘: https://youtube.com/watch?v=VIDEO_ID
```

또는

```
Clip this YouTube video: https://youtube.com/watch?v=VIDEO_ID
```

### 작업 흐름

1. **환경 감지** - yt-dlp, FFmpeg, Python 의존성 확인
2. **동영상 다운로드** - 동영상 (최대 1080p)과 영문 자막 다운로드
3. **AI 챕터 분석** - Claude가 자막을 분석하여 의미 있는 챕터 생성 (각 2-5분)
4. **사용자 선택** - 편집할 챕터와 처리 옵션 선택
5. **처리** - 영상 편집, 자막 번역, 자막 합성 (선택 시)
6. **출력** - `./youtube-clips/<타임스탬프>/`에 파일 구성

### 출력 파일

각 편집된 챕터는 다음을 포함합니다:

```
./youtube-clips/20260122_143022/
└── 챕터제목/
    ├── 챕터제목_clip.mp4              # 원본 편집본 (자막 없음)
    ├── 챕터제목_with_subtitles.mp4   # 자막이 합성된 영상
    ├── 챕터제목_bilingual.srt        # 이중 자막 파일
    └── 챕터제목_summary.md           # 소셜 미디어 요약
```

---

## 설정

이 skill은 환경 변수를 사용하여 커스터마이징합니다. `~/.claude/skills/youtube-clipper/.env` 파일을 편집하세요:

### 주요 설정

```bash
# FFmpeg 경로 (비워두면 자동 감지)
FFMPEG_PATH=

# 출력 디렉토리 (기본값: 현재 작업 디렉토리)
OUTPUT_DIR=./youtube-clips

# 동영상 화질 제한 (720, 1080, 1440, 2160)
MAX_VIDEO_HEIGHT=1080

# 번역 배치 크기 (권장 20-25)
TRANSLATION_BATCH_SIZE=20

# 목표 번역 언어
TARGET_LANGUAGE=한국어

# 목표 챕터 길이 (초, 권장 180-300)
TARGET_CHAPTER_DURATION=180
```

전체 설정 옵션은 [.env.example](.env.example)을 참조하세요.

---

## 사용 예시

### 예시 1: 기술 인터뷰에서 핵심 내용 추출

**입력**:
```
이 영상을 편집해줘: https://youtube.com/watch?v=Ckt1cj0xjRM
```

**출력** (AI 생성 챕터):
```
1. [00:00 - 03:15] AGI는 시간점이 아닌 지수 곡선
2. [03:15 - 06:30] AI 분야에서 한국의 위치
3. [06:30 - 09:45] 반도체 제재의 영향
...
```

**결과**: 챕터 선택 → 이중 자막이 포함된 편집 영상 + 소셜 미디어 요약 획득

### 예시 2: 강의 영상에서 짧은 클립 생성

**입력**:
```
이 강의 영상을 편집하고 이중 자막을 만들어줘: https://youtube.com/watch?v=LECTURE_ID
```

**옵션**:
- 이중 자막 생성: 예
- 영상에 자막 합성: 예
- 요약 생성: 예

**결과**: 소셜 미디어 플랫폼에 바로 공유할 수 있는 고품질 편집 영상

---

## 핵심 차별화 기능

### AI 의미 기반 챕터 분석

기계적인 시간 분할과 달리, 이 skill은 Claude AI를 사용하여:
- 내용의 의미를 이해
- 자연스러운 주제 전환 지점 식별
- 의미 있는 챕터 제목과 요약 생성
- 누락 없이 완전한 커버리지 보장

**예시**:
```
❌ 기계적 분할: [0:00-30:00], [30:00-60:00]
✅ AI 의미 분석:
   - [00:00-03:15] AGI 정의
   - [03:15-07:30] 한국의 AI 현황
   - [07:30-12:00] 칩 제재 영향
```

### 배치 번역 최적화

한 번에 20개 자막을 번역, 개별 번역 방식이 아님:
- API 호출 95% 감소
- 속도 10배 향상
- 번역 일관성 향상

### 이중 자막 형식

생성된 자막 파일은 영어와 한국어를 모두 포함:

```srt
1
00:00:00,000 --> 00:00:03,500
This is the English subtitle
이것은 한국어 자막입니다

2
00:00:03,500 --> 00:00:07,000
Another English line
또 다른 한국어 줄
```

---

## 문제 해결

### FFmpeg 자막 합성 실패

**오류**: `Option not found: subtitles` 또는 `filter not found`

**해결책**: `ffmpeg-full` (macOS) 설치 또는 `libass-dev` (Ubuntu) 설치 확인:
```bash
# macOS
brew uninstall ffmpeg
brew install ffmpeg-full

# Ubuntu
sudo apt install ffmpeg libass-dev
```

### 동영상 다운로드 속도 느림

**해결책**: `.env`에서 프록시 설정:
```bash
YT_DLP_PROXY=http://proxy-server:port
# 또는
YT_DLP_PROXY=socks5://proxy-server:port
```

### 자막 번역 실패

**원인**: API 속도 제한 또는 네트워크 문제

**해결책**: skill이 자동으로 최대 3회 재시도합니다. 계속 실패하면 확인:
- 네트워크 연결
- Claude API 상태
- `.env`에서 `TRANSLATION_BATCH_SIZE` 감소

### 파일명에 특수 문자 포함

**문제**: 파일명의 `:`, `/`, `?` 등이 오류 발생 가능

**해결책**: skill이 자동으로 파일명 정리:
- 특수 문자 제거: `/ \ : * ? " < > |`
- 공백을 밑줄로 대체
- 길이를 100자로 제한

---

## 문서

- **[SKILL.md](SKILL.md)** - 전체 작업 흐름 및 기술 세부사항
- **[TECHNICAL_NOTES.md](TECHNICAL_NOTES.md)** - 구현 노트 및 설계 결정
- **[FIXES_AND_IMPROVEMENTS.md](FIXES_AND_IMPROVEMENTS.md)** - 변경 로그 및 버그 수정
- **[references/](references/)** - FFmpeg, yt-dlp, 자막 형식 가이드

---

## 기여

기여를 환영합니다! 다음과 같이 참여해주세요:
- [GitHub Issues](https://github.com/op7418/Youtube-clipper-skill/issues)를 통한 버그 보고
- 기능 요청 제출
- 개선을 위한 Pull Request 제출

---

## 라이선스

이 프로젝트는 MIT 라이선스를 따릅니다 - [LICENSE](LICENSE) 파일 참조.

---

## 감사의 말

- **[Claude Code](https://claude.ai/claude-code)** - AI 기반 CLI 도구
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** - YouTube 다운로드 엔진
- **[FFmpeg](https://ffmpeg.org/)** - 동영상 처리 도구

---

<div align="center">

**Made with ❤️ by [op7418](https://github.com/op7418)**

이 skill이 도움이 되었다면 ⭐️를 눌러주세요

</div>
