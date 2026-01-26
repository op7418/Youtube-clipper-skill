# 技术坑点记录

本文档记录 YouTube Clipper Skill 开发过程中遇到的关键技术问题和解决方案。

## 1. FFmpeg libass 支持问题

### 问题描述
标准 Homebrew FFmpeg 不包含 libass 库，导致无法使用 `subtitles` 滤镜烧录字幕。

### 错误信息
```
No such filter: 'subtitles'
```

或者在检查滤镜时：
```bash
$ ffmpeg -filters 2>&1 | grep subtitles
# 无输出
```

### 根本原因
- Homebrew 的标准 `ffmpeg` formula 为了减小包体积，不包含某些非核心库
- libass 是字幕渲染库，用于 `subtitles` 滤镜
- 没有 libass，FFmpeg 无法烧录字幕到视频

### 解决方案

#### macOS
使用 `ffmpeg-full` 替代标准 FFmpeg：

```bash
# 安装 ffmpeg-full
brew install ffmpeg-full

# 路径（Apple Silicon）
/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg

# 路径（Intel）
/usr/local/opt/ffmpeg-full/bin/ffmpeg

# 验证 libass 支持
/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg -filters 2>&1 | grep subtitles
```

#### 其他系统
从源码编译 FFmpeg，确保包含 libass：

```bash
# Ubuntu/Debian
sudo apt-get install libass-dev
./configure --enable-libass
make
sudo make install

# 验证
ffmpeg -filters 2>&1 | grep subtitles
```

### 检测逻辑
`burn_subtitles.py` 中实现的检测逻辑：

1. 优先检查 `ffmpeg-full` 路径（macOS）
2. 检查标准 `ffmpeg` 是否支持 libass
3. 如果都不满足，提示安装指南

```python
def detect_ffmpeg_variant():
    # 检查 ffmpeg-full（macOS）
    if platform.system() == 'Darwin':
        full_path = '/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg'
        if Path(full_path).exists():
            return {'type': 'full', 'path': full_path}

    # 检查标准 ffmpeg
    standard_path = shutil.which('ffmpeg')
    if standard_path:
        has_libass = check_libass_support(standard_path)
        return {'has_libass': has_libass}
```

---

## 2. 文件路径空格问题

### 问题描述
FFmpeg `subtitles` 滤镜无法正确处理包含空格的文件路径，即使使用引号或转义也无效。

### 错误信息
```
[Parsed_subtitles_0 @ 0x...] Unable to find '/path/with'
```

注意路径被截断在空格处（`/path/with spaces` → `/path/with`）。

### 示例
```bash
# 失败的尝试
ffmpeg -i video.mp4 -vf "subtitles='/path/with spaces/sub.srt'" output.mp4
ffmpeg -i video.mp4 -vf "subtitles=/path/with\ spaces/sub.srt" output.mp4
ffmpeg -i video.mp4 -vf subtitles="'/path/with spaces/sub.srt'" output.mp4

# 都会报错：Unable to find '/path/with'
```

### 根本原因
FFmpeg `subtitles` 滤镜的路径解析存在 bug，无法正确处理：
- 引号内的空格
- 转义的空格
- 混合引号

这是 FFmpeg 的已知限制。

### 解决方案：使用临时目录

核心思路：将文件复制到**无空格路径**的临时目录，处理后再移回。

```python
import tempfile
import shutil

def burn_subtitles(video_path, subtitle_path, output_path):
    # 1. 创建临时目录（路径保证无空格）
    temp_dir = tempfile.mkdtemp(prefix='youtube_clipper_')
    # 例如: /tmp/youtube_clipper_abc123

    try:
        # 2. 复制文件到临时目录
        temp_video = os.path.join(temp_dir, 'video.mp4')
        temp_subtitle = os.path.join(temp_dir, 'subtitle.srt')
        shutil.copy(video_path, temp_video)
        shutil.copy(subtitle_path, temp_subtitle)

        # 3. 执行 FFmpeg（路径无空格）
        cmd = [
            'ffmpeg',
            '-i', temp_video,
            '-vf', f'subtitles={temp_subtitle}',
            temp_output
        ]
        subprocess.run(cmd, check=True)

        # 4. 移动输出文件到目标位置
        shutil.move(temp_output, output_path)

    finally:
        # 5. 清理临时目录
        shutil.rmtree(temp_dir, ignore_errors=True)
```

### 为什么这样有效？
- `tempfile.mkdtemp()` 生成的路径不包含空格（通常是 `/tmp/xxx`）
- FFmpeg 可以正确处理无空格的路径
- 对用户透明，输入输出可以有任意路径

### 其他尝试过但无效的方案
❌ 使用双引号：`subtitles="/path/with spaces/sub.srt"`
❌ 使用单引号：`subtitles='/path/with spaces/sub.srt'`
❌ 转义空格：`subtitles=/path/with\ spaces/sub.srt`
❌ 混合引号：`subtitles="'/path/with spaces/sub.srt'"`
❌ FFmpeg `-filter_complex`：仍然有同样问题

✅ **唯一有效**：临时目录方案

---

## 3. VTT 转 SRT 格式转换

### 格式差异

| 项目 | VTT | SRT |
|------|-----|-----|
| 头部 | `WEBVTT` | 无 |
| 序号 | 可选 | 必需（从1开始） |
| 时间分隔符 | `.` (点) | `,` (逗号) |
| 样式信息 | 支持 | 不支持 |

### 时间戳格式

```
VTT:  00:00:00.000 --> 00:00:03.500
SRT:  00:00:00,000 --> 00:00:03,500
              ↑                  ↑
            逗号                逗号
```

### 转换实现

```python
def vtt_to_srt(vtt_path, srt_path):
    # 1. 移除 WEBVTT 头部
    content = content.replace('WEBVTT\n\n', '')

    # 2. 移除样式信息
    content = re.sub(r'STYLE.*?-->', '', content, flags=re.DOTALL)

    # 3. 转换时间戳分隔符
    # . → , (仅在时间戳中)
    content = re.sub(
        r'(\d{2}:\d{2}:\d{2})\.(\d{3})',
        r'\1,\2',
        content
    )

    # 4. 添加序号（如果没有）
    # ...
```

### 注意事项
- VTT 可能包含位置信息（`align:start position:0%`），需要移除
- VTT 可能有多行文本，转 SRT 时保持多行
- 时间戳格式严格：`HH:MM:SS,mmm`（必须有小时）

---

## 4. 字幕时间戳调整

### 问题描述
剪辑视频后，字幕时间戳需要相对于新的起始时间。

### 示例
原视频：
```
[00:02:00] 字幕1
[00:02:03] 字幕2
[00:02:06] 字幕3
```

剪辑 02:00-02:10 后，字幕应该变为：
```
[00:00:00] 字幕1
[00:00:03] 字幕2
[00:00:06] 字幕3
```

### 实现
```python
def adjust_subtitle_time(time_seconds, offset):
    """
    调整字幕时间戳

    Args:
        time_seconds: 原始时间（秒）
        offset: 偏移量（秒），即剪辑起始时间

    Returns:
        float: 调整后的时间
    """
    adjusted = time_seconds - offset
    return max(0.0, adjusted)  # 确保不为负数
```

### 边界情况处理
1. 字幕完全在时间范围内：保留
2. 字幕完全在时间范围外：丢弃
3. 字幕跨越边界：
   - 起始时间调整为 0（如果在范围前）
   - 结束时间调整为片段时长（如果在范围后）

---

## 5. 批量翻译优化

### 问题
逐条翻译字幕会产生大量 API 调用，速度慢且成本高。

### 数据
- 一个 30 分钟视频：约 600 条字幕
- 逐条翻译：600 次 API 调用
- 批量翻译（20条/批）：30 次 API 调用
- **节省 95% API 调用**

### 实现策略

```python
def translate_batch(subtitles, batch_size=20):
    batches = []
    for i in range(0, len(subtitles), batch_size):
        batch = subtitles[i:i + batch_size]
        batches.append(batch)

    # 每批一起翻译
    for batch in batches:
        # 合并为单个文本
        batch_text = '\n'.join([sub['text'] for sub in batch])

        # 一次 API 调用翻译整批
        translations = translate_text(batch_text)

        # 分配翻译结果
        # ...
```

### 批量大小选择
- **20 条**是平衡点：
  - 小于 20：API 调用过多
  - 大于 30：单次输入过长，翻译质量下降
  - 20-25：最佳范围

### 翻译质量保证
批量翻译时需要：
1. 保持上下文连贯性
2. 每条字幕单独翻译（不要合并）
3. 返回 JSON 数组，顺序对应

---

## 6. yt-dlp 最佳实践

### 格式选择
```python
'format': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best'
```

解释：
- `bestvideo[height<=1080]`：视频最高 1080p
- `[ext=mp4]`：优先 mp4 格式（兼容性好）
- `+bestaudio[ext=m4a]`：合并最佳音频
- `/best[height<=1080][ext=mp4]`：备选方案
- `/best`：最终备选

### 为什么限制 1080p？
1. 文件大小：4K 视频太大（可能 5-10GB）
2. 处理速度：FFmpeg 处理时间长
3. 输出场景：短视频平台主要是 1080p 或更低
4. 存储空间：节省磁盘

### 字幕下载
```python
'writesubtitles': True,
'writeautomaticsub': True,  # 自动字幕作为备选
'subtitleslangs': ['en'],   # 英文字幕
'subtitlesformat': 'vtt',   # VTT 格式
```

优先级：
1. 人工字幕（如果有）
2. 自动字幕（YouTube 自动生成）

### 输出模板
```python
'outtmpl': '%(title)s [%(id)s].%(ext)s'
```

结果示例：
```
Anthropic's Amodei on AI [Ckt1cj0xjRM].mp4
Anthropic's Amodei on AI [Ckt1cj0xjRM].en.vtt
```

包含视频 ID 的好处：
- 唯一性：不会重复
- 可追溯：可以找到原视频

---

## 7. 双语字幕样式

### SRT 格式双语
```srt
1
00:00:00,000 --> 00:00:03,500
This is English subtitle
这是中文字幕

2
00:00:03,500 --> 00:00:07,000
Another English line
另一行中文
```

### FFmpeg 烧录样式
```bash
subtitles=subtitle.srt:force_style='FontSize=24,MarginV=30'
```

参数说明：
- `FontSize=24`：字体大小（适合 1080p）
- `MarginV=30`：底部边距（像素）
- 默认：白色文字 + 黑色描边

### 样式调整建议

| 视频分辨率 | FontSize | MarginV |
|-----------|----------|---------|
| 720p      | 20       | 20      |
| 1080p     | 24       | 30      |
| 4K        | 48       | 60      |

---

## 8. Python 依赖管理

### 必需依赖
```bash
pip install yt-dlp pysrt python-dotenv
```

- `yt-dlp`：YouTube 视频下载
- `pysrt`：SRT 字幕解析和操作
- `python-dotenv`：环境变量管理（可选）

### 导入错误处理
```python
try:
    import yt_dlp
except ImportError:
    print("❌ Error: yt-dlp not installed")
    print("Please install: pip install yt-dlp")
    sys.exit(1)
```

在每个脚本中检查依赖，给出清晰的安装指导。

---

## 9. 跨平台路径处理

### 使用 pathlib
```python
from pathlib import Path

# ✅ 推荐
video_path = Path('/path/to/video.mp4')
if video_path.exists():
    ...

# ❌ 避免
video_path = '/path/to/video.mp4'
if os.path.exists(video_path):
    ...
```

### 路径拼接
```python
# ✅ 推荐
output_path = output_dir / 'video.mp4'

# ❌ 避免
output_path = output_dir + '/video.mp4'  # 在 Windows 上失败
```

---

## 10. 错误处理最佳实践

### 详细错误信息
```python
try:
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"❌ Command failed:")
        print(f"   Command: {' '.join(cmd)}")
        print(f"   Return code: {result.returncode}")
        print(f"   Error output:")
        print(result.stderr)
        raise RuntimeError("Command failed")
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
```

### 用户友好的错误消息
```python
# ❌ 不好
raise Exception("FFmpeg failed")

# ✅ 好
raise RuntimeError(
    "FFmpeg does not support libass (subtitles filter). "
    "Please install ffmpeg-full: brew install ffmpeg-full"
)
```

---

## 总结

| 问题 | 解决方案 | 优先级 |
|------|---------|--------|
| FFmpeg libass 缺失 | 安装 ffmpeg-full | 🔴 必须 |
| 路径空格问题 | 使用临时目录 | 🔴 必须 |
| VTT → SRT | 转换时间分隔符 | 🟡 重要 |
| 字幕时间调整 | 减去起始时间 | 🟡 重要 |
| API 调用过多 | 批量翻译（20条/批）| 🟢 优化 |
| 文件过大 | 限制 1080p | 🟢 优化 |

所有关键问题都有经过验证的解决方案，可以直接使用。

---

## 11. YouTube 下载 HTTP 403 Forbidden

### 问题描述
使用 yt-dlp 下载 YouTube 视频时，遇到 `HTTP Error 403: Forbidden`，无法下载视频。这是 YouTube 的反爬虫机制。

### 解决方案
使用 iOS/Android client 参数绕过检测：

```bash
yt-dlp \
  --extractor-args "youtube:player_client=ios,android" \
  --write-auto-sub \
  --sub-langs en \
  -f "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]" \
  -o "%(id)s.%(ext)s" \
  <youtube_url>
```

或在 Python 代码中：

```python
ydl_opts = {
    'format': '...',
    'extractor_args': {
        'youtube': {
            'player_client': ['ios', 'android']
        }
    }
}
```

### 为什么有效？
- YouTube 对移动端客户端的限制较宽松
- iOS/Android client 参数模拟移动设备访问
- 绕过桌面端的反爬虫检测

---

## 12. 视频无字幕 - Whisper API 转录

### 问题描述
某些 YouTube 视频没有提供字幕（人工或自动），无法使用现有字幕进行处理。

### 解决方案
使用 OpenAI Whisper API 自动转录：

```python
from openai import OpenAI

def transcribe_with_openai(audio_path, api_key):
    client = OpenAI(api_key=api_key)

    with open(audio_path, 'rb') as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="verbose_json"
        )

    return transcript
```

### 关键技术点

#### 1. 模型选择
- **whisper-1**: OpenAI 的生产级 Whisper 模型
- 支持长音频（无 token 限制）
- 自动语言检测
- 高质量时间戳

#### 2. 音频提取
```bash
# 使用 FFmpeg 提取音频
ffmpeg -i video.mp4 -vn -acodec pcm_s16le -ar 16000 audio.wav
```

#### 3. 文件大小限制
- OpenAI API 限制：25 MB
- 如果音频文件过大，需要降低比特率或分段处理

#### 4. 成本
- 价格：$0.006 / 分钟
- 73 分钟视频：约 $0.44
- 比人工转录便宜 100 倍以上

### 与 Gemini API 的对比
我们尝试过使用 Gemini 2.0 Flash 进行转录，但遇到 token 限制：

| 方案 | Token 限制 | 73 分钟视频 | 结果 |
|------|-----------|-----------|------|
| Gemini 2.0 Flash | 1M tokens | 1.3M tokens | ❌ 超限 |
| Gemini 1.5 Pro | 2M tokens | - | ❌ 404 错误 |
| Whisper-1 | 无限制 | 209 秒 | ✅ 成功 |

**结论**: 对于长视频转录，Whisper API 是更可靠的选择。

---

## 13. Gemini API 批量翻译优化

### 为什么选择 Gemini 而非 Claude？

| 对比项 | Gemini 2.5 Flash Lite | Claude API |
|--------|---------------------|-----------|
| 成本 | 约 $0.01/章节 | 约 $0.15/章节 |
| 速度 | 1-2 秒/批 | 2-3 秒/批 |
| 批量支持 | 原生支持 | 需自行实现 |
| 质量 | 良好（适合字幕） | 优秀 |

**结论**: 对于字幕翻译这种大批量、质量要求中等的任务，Gemini 性价比更高。

### 实现策略

#### 批量大小优化
从 20 条/批 → **30 条/批**：

```python
def translate_batch_with_gemini(texts, batch_size=30):
    genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))
    model = genai.GenerativeModel('gemini-2.5-flash-lite')

    batches = [texts[i:i + batch_size] for i in range(0, len(texts), batch_size)]

    for batch in batches:
        # 构建编号文本
        numbered_texts = '\n'.join([f'{i+1}. {text}' for i, text in enumerate(batch)])

        prompt = f"""请将以下英文字幕翻译为中文...

{numbered_texts}

请以 JSON 数组格式返回..."""

        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(temperature=0.3)
        )
```

#### JSON 输出格式
```json
[
  {"index": 1, "original": "English text", "translation": "中文文本"},
  {"index": 2, "original": "Another text", "translation": "另一段文本"}
]
```

**为什么用 JSON？**
- 结构化数据易于解析
- 避免翻译文本中的特殊字符干扰
- 便于批量验证和调试

---

## 14. 文案生成截断问题

### 问题描述
使用 Gemini 2.5 Flash 生成社交媒体文案时，12/18 章节的输出被截断在约 500 字节，未生成完整的三个平台版本。

### 原因分析
1. **max_output_tokens 过低**: 初始设置 3000，不足以生成完整文案（需要 8000+ tokens）
2. **无重试机制**: API 偶尔不稳定，一次失败就放弃
3. **无完整性检查**: 没有验证输出是否包含所有必需部分

### 解决方案

#### 1. 提高 token 限制
```python
generation_config=genai.GenerationConfig(
    temperature=0.7,
    max_output_tokens=8000,  # 从 3000 提高到 8000
)
```

#### 2. 实现重试机制
```python
def generate_summary_with_gemini(chapter, retry_count=3):
    for attempt in range(retry_count):
        try:
            response = model.generate_content(
                prompt,
                generation_config=config,
                request_options={"timeout": 120}  # 增加超时
            )

            text = response.text.strip()

            # 完整性检查
            if is_complete(text):
                return text
            else:
                print(f"⚠️  输出不完整，重试...")
                time.sleep(2)  # 等待后重试
                continue

        except Exception as e:
            if attempt < retry_count - 1:
                time.sleep(3)
                continue
            else:
                return None

    return None
```

#### 3. 完整性验证
```python
def is_complete(text):
    """检查文案是否完整"""
    required_sections = [
        "## 小红书版本",
        "## 抖音版本",
        "## 微信公众号版本"
    ]

    has_all_sections = all(section in text for section in required_sections)
    has_sufficient_length = len(text) > 2000

    return has_all_sections and has_sufficient_length
```

### 效果
- **成功率**: 100%（18/18 章节完整）
- **平均文件大小**: 10-15 KB（vs 之前的 500 bytes）
- **重试次数**: 大多数第一次成功，少数需要 2-3 次

---

## 15. 格式转换：JSON → SRT

### 为什么需要？
- **translate_with_gemini.py** 输出 JSON（便于批量处理和验证）
- **FFmpeg subtitles** 需要 SRT 格式（标准字幕格式）
- 需要一个桥接脚本转换格式

### 实现
```python
def merge_bilingual_from_json(json_file, output_file):
    """将 JSON 翻译数据转换为双语 SRT"""

    # 1. 读取 JSON
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 2. 写入 SRT
    with open(output_file, 'w', encoding='utf-8') as f:
        for i, item in enumerate(data, 1):
            f.write(f"{i}\n")                    # 序号
            f.write(f"{item['time']}\n")         # 时间戳
            f.write(f"{item['text']}\n")         # 中文（原文）
            f.write(f"{item['translation']}\n") # 英文（翻译）
            f.write("\n")                        # 空行
```

### JSON 格式
```json
[
  {
    "time": "00:00:00,000 --> 00:00:03,500",
    "text": "今天我们讨论 GMAT 假设题",
    "translation": "Today we discuss GMAT assumption questions"
  }
]
```

### 输出 SRT
```srt
1
00:00:00,000 --> 00:00:03,500
今天我们讨论 GMAT 假设题
Today we discuss GMAT assumption questions

2
00:00:03,500 --> 00:00:07,000
假设题是 CR 的核心题型
Assumption questions are core CR question types
```

---

## 总结（更新）

| 问题 | 解决方案 | 优先级 | 来源 |
|------|---------|--------|------|
| FFmpeg libass 缺失 | 安装 ffmpeg-full | 🔴 必须 | 原有 |
| 路径空格问题 | 使用临时目录 | 🔴 必须 | 原有 |
| YouTube HTTP 403 | iOS/Android client 参数 | 🔴 必须 | **新增** |
| 视频无字幕 | Whisper API 转录 | 🔴 必须 | **新增** |
| VTT → SRT | 转换时间分隔符 | 🟡 重要 | 原有 |
| 字幕时间调整 | 减去起始时间 | 🟡 重要 | 原有 |
| 文案生成截断 | 提高 tokens + 重试机制 | 🟡 重要 | **新增** |
| API 成本过高 | Gemini 替代 Claude | 🟢 优化 | **新增** |
| 批量翻译优化 | 30 条/批 + JSON 格式 | 🟢 优化 | 原有 + **新增** |
| 文件过大 | 限制 1080p | 🟢 优化 | 原有 |

**新增解决方案验证状态**:
- ✅ 已在 73 分钟 GMAT 视频（18 章节）实战测试
- ✅ 100% 成功率
- ✅ 总成本：~$0.74-0.89
