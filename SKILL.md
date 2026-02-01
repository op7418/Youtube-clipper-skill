---
name: youtube-clipper
description: >
  AI-powered YouTube video clipper for Korean-speaking users. Downloads videos and subtitles, generates semantic chapters using AI analysis (2-5 minutes each),
  automatically clips selected segments, translates subtitles to Korean-English bilingual format, burns subtitles into videos, and generates summaries.
  Use when users need to clip YouTube videos, create short video segments, or produce bilingual subtitle versions.
  Keywords: video editing, YouTube, subtitle translation, bilingual subtitles, video download, clip video, 영상편집, 자막번역
allowed-tools:
  - Read
  - Write
  - Bash
  - Glob
  - AskUserQuestion
model: claude-sonnet-4-5-20250514
---

# YouTube Video Clipper Skill

> **Installation**: For GitHub installation, see [README.md](README.md#installation). Recommended: `npx skills add https://github.com/op7418/Youtube-clipper-skill`

## Workflow

Execute YouTube video clipping in 6 stages:

### Stage 1: Environment Detection

**Goal**: Verify all required tools and dependencies

1. Check yt-dlp availability
   ```bash
   yt-dlp --version
   ```

2. Check FFmpeg version and libass support
   ```bash
   # Check ffmpeg-full first (macOS)
   /opt/homebrew/opt/ffmpeg-full/bin/ffmpeg -version

   # Check standard FFmpeg
   ffmpeg -version

   # Verify libass support (required for subtitle burning)
   ffmpeg -filters 2>&1 | grep subtitles
   ```

3. Check Python dependencies
   ```bash
   python3 -c "import yt_dlp; print('yt-dlp available')"
   python3 -c "import pysrt; print('pysrt available')"
   ```

**Environment check failures**:
- yt-dlp missing: Suggest `brew install yt-dlp` or `uv pip install yt-dlp`
- FFmpeg without libass: Guide to install ffmpeg-full
  ```bash
  brew install ffmpeg-full  # macOS
  ```
- Python dependencies missing: Suggest `uv pip install pysrt python-dotenv`

**Notes**:
- Standard Homebrew FFmpeg lacks libass, cannot burn subtitles
- ffmpeg-full path: `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg` (Apple Silicon)
- Must pass environment check before proceeding

---

### Stage 2: Download Video

**Goal**: Download YouTube video and English subtitles

1. Request YouTube URL from user

2. Execute download_video.py
   ```bash
   cd ~/.claude/skills/youtube-clipper
   python3 scripts/download_video.py <youtube_url>
   ```

3. Script operations:
   - Download video (max 1080p, mp4 format)
   - Download English subtitles (VTT format, auto-generated fallback)
   - Output file paths and video metadata

4. Display to user:
   - Video title
   - Duration
   - File size
   - Download path

**Output**:
- Video file: `<id>.mp4` (uses video ID to avoid special character issues)
- Subtitle file: `<id>.en.vtt`

---

### Stage 3: Chapter Analysis (Core Feature)

**Goal**: Analyze subtitle content with Claude AI to generate meaningful 2-5 minute chapters

1. Execute analyze_subtitles.py to parse VTT subtitles
   ```bash
   python3 scripts/analyze_subtitles.py <subtitle_path>
   ```

2. Script outputs structured subtitle data:
   - Full subtitle text with timestamps
   - Total duration
   - Subtitle count

3. **Perform AI analysis** (critical step):
   - Read complete subtitle content
   - Understand semantic content and topic transitions
   - Identify natural topic switching points
   - Generate 2-5 minute chapters (avoid coarse 30-minute segments)

4. For each chapter, generate:
   - **Title**: Concise topic summary (10-20 words)
   - **Time range**: Start and end times (format: MM:SS or HH:MM:SS)
   - **Core summary**: 1-2 sentences explaining segment content (50-100 words)
   - **Keywords**: 3-5 core concept terms

5. **Chapter generation principles**:
   - Granularity: 2-5 minutes per chapter (avoid extremes)
   - Completeness: Cover all video content without gaps
   - Meaningfulness: Each chapter represents independent topic
   - Natural segmentation: Split at topic transitions, not mechanical time intervals

6. Display chapter list to user (in Korean for Korean-speaking users):
   ```
   분석 완료, X개 챕터 생성:

   1. [00:00 - 03:15] AGI는 시간점이 아닌 지수 곡선
      핵심: AI 모델 성능은 4-12개월마다 2배 증가, 엔지니어들은 이미 Claude로 코딩
      키워드: AGI, exponential growth, Claude Code

   2. [03:15 - 06:30] AI 분야에서 한국의 위치
      핵심: 반도체 제재가 한국에 영향, DeepSeek 벤치마크 최적화가 실력을 대변하지 않음
      키워드: Korea, chip sanctions, DeepSeek

   [all chapters listed]

   모든 내용 커버됨, 누락 없음
   ```

---

### Stage 4: User Selection

**Goal**: User selects chapters to clip and processing options

1. Use AskUserQuestion to request chapter selection
   - Provide chapter numbers for selection
   - Support multiple selection

2. Ask processing options (in Korean for Korean-speaking users):
   - 이중 자막을 생성할까요? (Generate bilingual subtitles - English + Korean?)
   - 영상에 자막을 합성할까요? (Burn subtitles into video?)
   - 요약을 생성할까요? (Generate summary?)

3. Confirm selection and display processing plan

---

### Stage 5: Clip Processing

**Goal**: Execute processing tasks in parallel

For each selected chapter:

#### 5.1 Clip Video Segment
```bash
python3 scripts/clip_video.py <video_path> <start_time> <end_time> <output_path>
```
- Precise clipping with FFmpeg
- Maintain original quality
- Output: `<chapter_title>_clip.mp4`

#### 5.2 Extract Subtitle Segment
- Filter subtitles for time range
- Adjust timestamps (subtract start time to begin at 00:00:00)
- Convert to SRT format
- Output: `<chapter_title>_original.srt`

#### 5.3 Translate Subtitles (if selected)
```bash
python3 scripts/translate_subtitles.py <subtitle_path>
```
- **Batch translation optimization**: Translate 20 entries together (95% API call reduction)
- Translation strategy for Korean users:
  - Maintain technical term accuracy
  - Use natural conversational Korean
  - Keep concise and fluent
- Output: `<chapter_title>_translated.srt`

#### 5.4 Generate Bilingual Subtitle File (if selected)
- Merge English and Korean subtitles
- Format: SRT bilingual (each entry contains both languages)
- Style: English top, Korean bottom
- Output: `<chapter_title>_bilingual.srt`

#### 5.5 Burn Subtitles (if selected)
```bash
python3 scripts/burn_subtitles.py <video_path> <subtitle_path> <output_path>
```
- Use ffmpeg-full (libass support)
- **Use temporary directory for path space issues** (critical)
- Subtitle style:
  - Font size: 24
  - Bottom margin: 30
  - Color: White text + black outline
- Output: `<chapter_title>_with_subtitles.mp4`

#### 5.6 Generate Summary (if selected)
```bash
python3 scripts/generate_summary.py <chapter_info>
```
- Generate based on chapter title, summary, keywords
- Format for Korean social media (Naver Blog, Instagram, YouTube Community)
- Include: title, core insights, platform recommendations
- Output: `<chapter_title>_summary.md`

**Progress display** (in Korean):
```
챕터 1/3 처리 시작: AGI는 시간점이 아닌 지수 곡선

1/6 영상 구간 편집... 완료
2/6 자막 구간 추출... 완료
3/6 자막을 한국어로 번역... [=====>    ] 50% (26/52)
4/6 이중 자막 파일 생성... 완료
5/6 영상에 자막 합성... 완료
6/6 요약 생성... 완료

챕터 1 처리 완료
```

---

### Stage 6: Output Results

**Goal**: Organize output files and display to user

1. Create output directory
   ```
   ./youtube-clips/<datetime>/
   ```
   Located in current working directory

2. File structure:
   ```
   <chapter_title>/
   ├── <chapter_title>_clip.mp4              # Original clip (no subtitles)
   ├── <chapter_title>_with_subtitles.mp4   # With burned subtitles
   ├── <chapter_title>_bilingual.srt        # Bilingual subtitle file
   └── <chapter_title>_summary.md           # Summary
   ```

3. Display to user (in Korean):
   - Output directory path
   - File list with sizes
   - Preview command

   ```
   처리 완료

   출력 디렉토리: ./youtube-clips/20260121_143022/

   파일 목록:
     AGI_지수곡선_이중자막.mp4 (14 MB)
     AGI_지수곡선_이중자막.srt (2.3 KB)
     AGI_지수곡선_요약.md (3.2 KB)

   미리보기:
   open ./youtube-clips/20260121_143022/AGI_지수곡선_이중자막.mp4
   ```

4. Ask if user wants to continue with other chapters
   - If yes: return to Stage 4
   - If no: end skill

---

## Technical Details

### 1. FFmpeg Path Space Issues
**Problem**: FFmpeg subtitles filter fails to parse paths with spaces

**Solution**: burn_subtitles.py uses temporary directory
- Create temporary directory without spaces
- Copy files to temporary directory
- Execute FFmpeg
- Move output to target location

### 2. Batch Translation Optimization
**Problem**: Individual translation generates excessive API calls

**Solution**: Translate 20 entries together
- 95% API call reduction
- Improved translation speed
- Maintains consistency

### 3. Chapter Analysis Precision
**Goal**: Generate 2-5 minute chapters, avoid coarse 30-minute segments

**Method**:
- Understand subtitle semantics, identify topic transitions
- Find natural switching points
- Ensure complete discussion in each chapter
- Avoid mechanical time-based splitting

### 4. FFmpeg vs ffmpeg-full
**Differences**:
- Standard FFmpeg: No libass, cannot burn subtitles
- ffmpeg-full: Includes libass, supports subtitle burning

**Paths**:
- Standard: `/opt/homebrew/bin/ffmpeg`
- ffmpeg-full: `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg` (Apple Silicon)

---

## Error Handling

### Environment Issues
- Missing tools → Installation command suggestions
- FFmpeg without libass → ffmpeg-full installation guide
- Missing Python dependencies → uv pip install suggestions

### Download Issues
- Invalid URL → URL format verification prompt
- Missing subtitles → Auto-generated subtitle fallback
- Network errors → Retry suggestion

### Processing Issues
- FFmpeg execution failure → Detailed error display
- Translation failure → Retry mechanism (max 3 attempts)
- Insufficient disk space → Space clearing suggestion

---

## Output File Naming

- Video clip: `<chapter_title>_clip.mp4`
- Subtitle file: `<chapter_title>_bilingual.srt`
- Burned version: `<chapter_title>_with_subtitles.mp4`
- Summary: `<chapter_title>_summary.md`

**File name processing**:
- Remove special characters: `/`, `\`, `:`, `*`, `?`, `"`, `<`, `>`, `|`
- Replace spaces with underscores
- Limit length (max 100 characters)

---

## User Experience Guidelines

1. **Progress visibility**: Display progress and status for each step
2. **Clear error handling**: Specific error messages with solutions
3. **User control**: User selects chapters and processing options
4. **Quality output**: Meaningful chapter analysis, accurate fluent translation
5. **Complete results**: Provide original and processed versions

---

## Execution

When skill is triggered:
1. Start Stage 1 (Environment Detection)
2. Execute 6 stages sequentially
3. Proceed automatically after each stage
4. Provide solutions when issues occur
5. Display complete results at end

Core value: **AI-powered semantic chapter analysis** and **seamless technical processing** for extracting high-quality short segments from long videos. For Korean-speaking users, all user-facing messages in Korean while maintaining English for technical content and international standards.
