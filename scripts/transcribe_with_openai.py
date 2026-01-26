#!/usr/bin/env python3
"""
使用 OpenAI Whisper API 轉錄視頻生成字幕
無需本地模型，通過 API 處理
"""

import sys
import os
import subprocess
from pathlib import Path
from dotenv import load_dotenv

try:
    from openai import OpenAI
except ImportError:
    print("❌ Error: openai not installed")
    print("Please install: pip install openai")
    sys.exit(1)


def extract_audio(video_path: Path, audio_path: Path) -> None:
    """從視頻提取音頻（優化為低於 25MB 限制）"""
    print(f"🎵 提取音頻...")

    cmd = [
        'ffmpeg',
        '-i', str(video_path),
        '-vn',  # 不要視頻
        '-acodec', 'libmp3lame',  # MP3 編碼
        '-ar', '16000',  # 16kHz 採樣率（Whisper 推薦）
        '-ac', '1',  # 單聲道
        '-b:a', '32k',  # 32kbps 比特率（更低以符合 25MB 限制）
        '-y',  # 覆蓋已存在的文件
        str(audio_path)
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception(f"Audio extraction failed: {result.stderr}")

    file_size_mb = audio_path.stat().st_size / 1024 / 1024
    print(f"✅ 音頻提取完成: {audio_path.name} ({file_size_mb:.1f} MB)")

    if file_size_mb > 25:
        raise Exception(f"Audio file too large ({file_size_mb:.1f} MB). OpenAI API limit is 25 MB. Please use a shorter video or implement chunking.")


def transcribe_with_openai(audio_path: Path, api_key: str) -> dict:
    """使用 OpenAI GPT-4o Transcribe API 轉錄音頻"""
    print(f"🎙️  使用 OpenAI GPT-4o Transcribe API 轉錄...")
    print(f"   提示：73 分鐘視頻，預估費用約 $0.44")
    print(f"   模型：gpt-4o-transcribe (更高準確度)")

    client = OpenAI(api_key=api_key)

    with open(audio_path, 'rb') as audio_file:
        # 使用 json 格式獲取時間戳信息（gpt-4o-transcribe 不支援 verbose_json）
        transcript = client.audio.transcriptions.create(
            model="gpt-4o-transcribe",
            file=audio_file,
            response_format="json",
            timestamp_granularities=["segment"],  # 獲取段落級時間戳
            language="en"  # 指定英文
        )

    print(f"✅ 轉錄完成")
    return transcript


def convert_to_vtt(transcript: dict, output_path: Path) -> None:
    """將 Whisper 輸出轉換為 VTT 格式"""
    print(f"💾 轉換為 VTT 格式...")

    vtt_lines = ["WEBVTT\n"]

    # Whisper verbose_json 返回 segments
    for segment in transcript.segments:
        start_time = format_timestamp(segment['start'])
        end_time = format_timestamp(segment['end'])
        text = segment['text'].strip()

        vtt_lines.append(f"\n{start_time} --> {end_time}")
        vtt_lines.append(text)

    output_path.write_text('\n'.join(vtt_lines), encoding='utf-8')
    print(f"✅ VTT 文件已保存: {output_path.name}")


def format_timestamp(seconds: float) -> str:
    """將秒數轉換為 VTT 時間戳格式 (HH:MM:SS.mmm)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)

    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"


def transcribe_video(video_path: str, output_path: str = None) -> str:
    """
    使用 OpenAI Whisper API 轉錄視頻生成字幕

    Args:
        video_path: 視頻文件路徑
        output_path: 輸出字幕文件路徑（VTT 格式），默認為 video_path 同目錄下的 .en.vtt

    Returns:
        str: 輸出字幕文件路徑
    """
    # 載入環境變量
    load_dotenv()
    api_key = os.getenv('OPENAI_API_KEY')

    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in .env file")

    video_path = Path(video_path)
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    # 設置輸出路徑
    if output_path is None:
        output_path = video_path.parent / f"{video_path.stem}.en.vtt"
    else:
        output_path = Path(output_path)

    print(f"🎬 使用 OpenAI Whisper API 轉錄視頻")
    print(f"   輸入: {video_path.name}")
    print(f"   大小: {video_path.stat().st_size / 1024 / 1024:.1f} MB")

    # 臨時音頻文件
    audio_path = video_path.parent / f"{video_path.stem}_temp_audio.mp3"

    try:
        # 1. 提取音頻
        extract_audio(video_path, audio_path)

        # 2. 轉錄
        transcript = transcribe_with_openai(audio_path, api_key)

        # 3. 轉換為 VTT
        convert_to_vtt(transcript, output_path)

        print(f"\n✅ 轉錄完成！")
        print(f"   字幕文件: {output_path}")

        return str(output_path)

    finally:
        # 清理臨時音頻文件
        if audio_path.exists():
            print(f"🗑️  清理臨時文件...")
            audio_path.unlink()


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("Usage: python transcribe_with_openai.py <video_path> [output_path]")
        print("\nExample:")
        print("  python transcribe_with_openai.py video.mp4")
        print("  python transcribe_with_openai.py video.mp4 subtitle.vtt")
        sys.exit(1)

    video_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None

    try:
        result_path = transcribe_video(video_path, output_path)
        print(f"\n{'='*60}")
        print(f"✨ 成功！字幕文件已保存到: {result_path}")

    except Exception as e:
        print(f"\n❌ 錯誤: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
