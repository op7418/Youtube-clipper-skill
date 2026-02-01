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

> **Installation**: If you're installing this skill from GitHub, please refer to [README.md](README.md#installation) for installation instructions. The recommended method is `npx skills add https://github.com/op7418/Youtube-clipper-skill`.

## Workflow

You will execute the YouTube video clipping task following these 6 stages:

### Stage 1: Environment Detection

**Goal**: Ensure all required tools and dependencies are installed

1. Check if yt-dlp is available
   ```bash
   yt-dlp --version
   ```

2. Check FFmpeg version and libass support
   ```bash
   # Prioritize ffmpeg-full (macOS)
   /opt/homebrew/opt/ffmpeg-full/bin/ffmpeg -version

   # Check standard FFmpeg
   ffmpeg -version

   # Verify libass support (required for subtitle burning)
   ffmpeg -filters 2>&1 | grep subtitles
   ```

3. Check Python dependencies
   ```bash
   python3 -c "import yt_dlp; print('✅ yt-dlp available')"
   python3 -c "import pysrt; print('✅ pysrt available')"
   ```

**If environment check fails**:
- yt-dlp not installed: Suggest `brew install yt-dlp` or `pip install yt-dlp`
- FFmpeg without libass: Guide to install ffmpeg-full
  ```bash
  brew install ffmpeg-full  # macOS
  ```
- Python dependencies missing: Suggest `pip install pysrt python-dotenv`

**Notes**:
- Standard Homebrew FFmpeg does not include libass, cannot burn subtitles
- ffmpeg-full path: `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg` (Apple Silicon)
- Must pass environment check before proceeding

---

### Stage 2: Download Video

**Goal**: Download YouTube video and English subtitles

1. Ask user for YouTube URL

2. Call download_video.py script
   ```bash
   cd ~/.claude/skills/youtube-clipper
   python3 scripts/download_video.py <youtube_url>
   ```

3. Script will:
   - Download video (up to 1080p, mp4 format)
   - Download English subtitles (VTT format, auto-generated as fallback)
   - Output file paths and video information

4. Display to user:
   - Video title
   - Duration
   - File size
   - Download path

**Output**:
- Video file: `<id>.mp4` (named with video ID to avoid special character issues)
- Subtitle file: `<id>.en.vtt`

---

### Stage 3: Chapter Analysis (Core Differentiator)

**Goal**: Use Claude AI to analyze subtitle content and generate meaningful chapters (2-5 minute granularity)

1. Call analyze_subtitles.py to parse VTT subtitles
   ```bash
   python3 scripts/analyze_subtitles.py <subtitle_path>
   ```

2. Script outputs structured subtitle data:
   - Full subtitle text (with timestamps)
   - Total duration
   - Subtitle count

3. **You need to perform AI analysis** (most critical step):
   - Read full subtitle content
   - Understand content semantics and topic transitions
   - Identify natural topic switching points
   - Generate 2-5 minute granularity chapters (avoid coarse 30-minute chunks)

4. For each chapter, generate:
   - **Title**: Concise topic summary (10-20 words)
   - **Time range**: Start and end times (format: MM:SS or HH:MM:SS)
   - **Core summary**: 1-2 sentences explaining what this segment covers (50-100 words)
   - **Keywords**: 3-5 core concept terms

5. **Chapter generation principles**:
   - Granularity: Each chapter 2-5 minutes (not too short or too long)
   - Completeness: Ensure all video content is covered without gaps
   - Meaningfulness: Each chapter should be a relatively independent topic
   - Natural segmentation: Split at topic transitions, not mechanically by time

6. Display chapter list to user in Korean (for Korean-speaking users):
   ```
   📊 분석 완료, X개 챕터 생성:

   1. [00:00 - 03:15] AGI는 시간점이 아닌 지수 곡선
      핵심: AI 모델 성능은 4-12개월마다 2배 증가, 엔지니어들은 이미 Claude로 코딩
      키워드: AGI, exponential growth, Claude Code

   2. [03:15 - 06:30] AI 분야에서 한국의 위치
      핵심: 반도체 제재가 한국에 영향, DeepSeek 벤치마크 최적화가 실력을 대변하지 않음
      키워드: Korea, chip sanctions, DeepSeek

   ... (all chapters)

   ✓ 모든 내용 커버됨, 누락 없음
   ```

---

### Stage 4: User Selection

**Goal**: Let user select chapters to clip and processing options

1. Use AskUserQuestion tool to let user select chapters
   - Provide chapter numbers for selection
   - Support multiple selection (can select multiple chapters)

2. Ask processing options (in Korean for Korean-speaking users):
   - 이중 자막을 생성할까요? (Generate bilingual subtitles - English + Korean?)
   - 영상에 자막을 합성할까요? (Burn subtitles into video as hard subs?)
   - 요약을 생성할까요? (Generate summary?)

3. Confirm user selection and display processing plan

---

### Stage 5: Clip Processing (Core Execution Stage)

**Goal**: Execute multiple processing tasks in parallel

For each chapter selected by the user, execute the following steps:

#### 5.1 Clip Video Segment
```bash
python3 scripts/clip_video.py <video_path> <start_time> <end_time> <output_path>
```
- Precise clipping with FFmpeg
- Maintain original video quality
- Output: `<chapter_title>_clip.mp4`

#### 5.2 Extract Subtitle Segment
- Filter subtitles from the full subtitle file for this time range
- Adjust timestamps (subtract start time so it begins at 00:00:00)
- Convert to SRT format
- Output: `<chapter_title>_original.srt`

#### 5.3 Translate Subtitles (if user selected)
```bash
python3 scripts/translate_subtitles.py <subtitle_path>
```
- **Batch translation optimization**: Translate 20 subtitle entries together (saves 95% API calls)
- Translation strategy for Korean-speaking users:
  - Maintain technical term accuracy
  - Use natural conversational Korean (suitable for short videos)
  - Keep concise and fluent (avoid verbosity)
- Output: `<chapter_title>_translated.srt`

#### 5.4 Generate Bilingual Subtitle File (if user selected)
- Merge English and Korean subtitles
- Format: SRT bilingual (each subtitle entry contains both English and Korean)
- Style: English on top, Korean below
- Output: `<chapter_title>_bilingual.srt`

#### 5.5 Burn Subtitles into Video (if user selected)
```bash
python3 scripts/burn_subtitles.py <video_path> <subtitle_path> <output_path>
```
- Use ffmpeg-full (with libass support)
- **Use temporary directory to solve path space issues** (critical!)
- Subtitle style:
  - Font size: 24
  - Bottom margin: 30
  - Color: White text + black outline
- Output: `<chapter_title>_with_subtitles.mp4`

#### 5.6 Generate Summary (if user selected)
```bash
python3 scripts/generate_summary.py <chapter_info>
```
- Generate summary based on chapter title, summary, and keywords
- Create format suitable for Korean social media platforms (Naver Blog, Instagram, YouTube Community)
- Include: title, core insights, suitable platforms
- Output: `<chapter_title>_summary.md`

**Progress display (in Korean for Korean-speaking users)**:
```
🎬 챕터 1/3 처리 시작: AGI는 시간점이 아닌 지수 곡선

1/6 영상 구간 편집... ✅
2/6 자막 구간 추출... ✅
3/6 자막을 한국어로 번역... [=====>    ] 50% (26/52)
4/6 이중 자막 파일 생성... ✅
5/6 영상에 자막 합성... ✅
6/6 요약 생성... ✅

✨ 챕터 1 처리 완료
```

---

### Stage 6: Output Results

**Goal**: Organize output files and display to user

1. Create output directory
   ```
   ./youtube-clips/<datetime>/
   ```
   Output directory is located in the current working directory

2. Organize file structure:
   ```
   <chapter_title>/
   ├── <chapter_title>_clip.mp4              # Original clip (no subtitles)
   ├── <chapter_title>_with_subtitles.mp4   # With burned subtitles
   ├── <chapter_title>_bilingual.srt        # Bilingual subtitle file
   └── <chapter_title>_summary.md           # Summary
   ```

3. Display to user (in Korean for Korean-speaking users):
   - Output directory path
   - File list (with file sizes)
   - Quick preview command

   ```
   ✨ 처리 완료!

   📁 출력 디렉토리: ./youtube-clips/20260121_143022/

   파일 목록:
     🎬 AGI_지수곡선_이중자막.mp4 (14 MB)
     📄 AGI_지수곡선_이중자막.srt (2.3 KB)
     📝 AGI_지수곡선_요약.md (3.2 KB)

   빠른 미리보기:
   open ./youtube-clips/20260121_143022/AGI_지수곡선_이중자막.mp4
   ```

4. Ask if user wants to continue clipping other chapters
   - If yes, return to Stage 4 (User Selection)
   - If no, end Skill

---

## Key Technical Points

### 1. FFmpeg Path Space Issues
**Problem**: FFmpeg subtitles filter cannot correctly parse paths with spaces

**Solution**: burn_subtitles.py uses temporary directory
- Create temporary directory without spaces
- Copy files to temporary directory
- Execute FFmpeg
- Move output file back to target location

### 2. Batch Translation Optimization
**Problem**: Individual translation generates massive API calls

**Solution**: Translate 20 subtitle entries together at once
- Saves 95% API calls
- Improves translation speed
- Maintains translation consistency

### 3. Chapter Analysis Precision
**Goal**: Generate 2-5 minute chapters, avoid coarse 30-minute chunks

**Method**:
- Understand subtitle semantics, identify topic transitions
- Find natural topic switching points
- Ensure each chapter contains complete discussion
- Avoid mechanical time-based splitting

### 4. FFmpeg vs ffmpeg-full
**Differences**:
- Standard FFmpeg: No libass support, cannot burn subtitles
- ffmpeg-full: Includes libass, supports subtitle burning

**Paths**:
- Standard: `/opt/homebrew/bin/ffmpeg`
- ffmpeg-full: `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg` (Apple Silicon)

---

## Error Handling

### Environment Issues
- Missing tools → Suggest installation commands
- FFmpeg without libass → Guide to install ffmpeg-full
- Missing Python dependencies → Suggest pip install

### Download Issues
- Invalid URL → Suggest checking URL format
- Missing subtitles → Try auto-generated subtitles
- Network errors → Suggest retry

### Processing Issues
- FFmpeg execution fails → Display detailed error information
- Translation fails → Retry mechanism (up to 3 times)
- Disk space insufficient → Suggest clearing space

---

## Output File Naming Convention

- Video clip: `<chapter_title>_clip.mp4`
- Subtitle file: `<chapter_title>_bilingual.srt`
- Burned version: `<chapter_title>_with_subtitles.mp4`
- Summary: `<chapter_title>_summary.md`

**File name processing**:
- Remove special characters (`/`, `\`, `:`, `*`, `?`, `"`, `<`, `>`, `|`)
- Replace spaces with underscores
- Limit length (max 100 characters)

---

## User Experience Key Points

1. **Progress visibility**: Show progress and status for each step
2. **Friendly error handling**: Clear error messages and solutions
3. **User control**: User selects chapters to clip and processing options
4. **High quality**: Meaningful chapter analysis, accurate and fluent translation
5. **Completeness**: Provide both original and processed versions

---

## Execution Start

When user triggers this Skill:
1. Immediately start Stage 1 (Environment Detection)
2. Execute the 6 stages in sequence
3. Automatically proceed to next stage after each stage completion
4. Provide clear solutions when problems occur
5. Display complete output results at the end

Remember: This Skill's core value is **AI-powered semantic chapter analysis** and **seamless technical processing**, enabling users to quickly extract high-quality short video segments from long videos. For Korean-speaking users, all user-facing messages and interactions should be in Korean, while maintaining English for technical content and international standards.
