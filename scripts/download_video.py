#!/usr/bin/env python3
"""
下载 YouTube 视频或处理本地媒体文件
使用 yt-dlp 下载视频（最高 1080p）和英文字幕
"""

import sys
import json
import importlib
from pathlib import Path
from typing import Optional, Union

from utils import (
    validate_url,
    format_file_size,
    get_video_duration_display,
    ensure_directory,
    get_media_duration_seconds
)


def _prepare_local_media(media_path: Union[str, Path], subtitle_path: Optional[Union[str, Path]] = None) -> dict:
    media_path_obj = Path(media_path).expanduser()
    if not media_path_obj.exists() or not media_path_obj.is_file():
        raise FileNotFoundError(f"Local media file not found: {media_path_obj}")

    media_ext = media_path_obj.suffix.lower()
    if media_ext not in {'.mp4', '.mp3'}:
        raise ValueError("Only mp4/mp3 local files are supported")

    subtitle_file = None
    if subtitle_path:
        subtitle_file = Path(subtitle_path).expanduser()
        if not subtitle_file.exists():
            raise FileNotFoundError(f"Subtitle file not found: {subtitle_file}")
        if subtitle_file.suffix.lower() not in {'.vtt', '.srt'}:
            raise ValueError("Subtitle file must be .vtt or .srt")

    duration = get_media_duration_seconds(media_path_obj)
    file_size = media_path_obj.stat().st_size
    title = media_path_obj.stem

    print(f"🎬 本地文件已加载: {media_path_obj.name}")
    print(f"   时长: {get_video_duration_display(duration)}")
    print(f"   大小: {format_file_size(file_size)}")

    if subtitle_file:
        print(f"✅ 字幕文件: {subtitle_file.name}")
    else:
        print("⚠️  未提供字幕文件")

    return {
        'video_path': str(media_path_obj),
        'subtitle_path': str(subtitle_file) if subtitle_file else None,
        'title': title,
        'duration': duration,
        'file_size': file_size,
        'video_id': media_path_obj.stem
    }


def download_video(url: str, output_dir: Optional[Union[str, Path]] = None, subtitle_path: Optional[Union[str, Path]] = None) -> dict:
    """
    下载 YouTube 视频和字幕

    Args:
        url: YouTube URL
        output_dir: 输出目录，默认为当前目录

    Returns:
        dict: {
            'video_path': 视频文件路径,
            'subtitle_path': 字幕文件路径,
            'title': 视频标题,
            'duration': 视频时长（秒）,
            'file_size': 文件大小（字节）
        }

    Raises:
        ValueError: 无效的 URL
        Exception: 下载失败
    """
    if Path(url).expanduser().exists():
        return _prepare_local_media(url, subtitle_path)

    if not validate_url(url):
        raise ValueError(f"Invalid YouTube URL: {url}")

    try:
        yt_dlp = importlib.import_module("yt_dlp")
    except ModuleNotFoundError:
        print("❌ Error: yt-dlp not installed")
        print("Please install: pip install yt-dlp")
        sys.exit(1)

    # 设置输出目录
    if output_dir is None:
        output_dir_path = Path.cwd()
    else:
        output_dir_path = Path(output_dir)

    output_dir_path = ensure_directory(output_dir_path)

    print(f"🎬 开始下载视频...")
    print(f"   URL: {url}")
    print(f"   输出目录: {output_dir_path}")

    # 配置 yt-dlp 选项
    ydl_opts = {
        # 视频格式：最高 1080p，优先 mp4
        'format': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best',

        # 输出模板：包含视频 ID（避免特殊字符问题）
        'outtmpl': str(output_dir_path / '%(id)s.%(ext)s'),

        # 下载字幕
        'writesubtitles': True,
        'writeautomaticsub': True,  # 自动字幕作为备选
        'subtitleslangs': ['en'],   # 英文字幕
        'subtitlesformat': 'vtt',   # VTT 格式

        # 不下载缩略图
        'writethumbnail': False,

        # 静默模式（减少输出）
        'quiet': False,
        'no_warnings': False,

        # 进度钩子
        'progress_hooks': [_progress_hook],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # 提取信息
            print("\n📊 获取视频信息...")
            info = ydl.extract_info(url, download=False)

            title = info.get('title', 'Unknown')
            duration = info.get('duration', 0)
            video_id = info.get('id', 'unknown')

            print(f"   标题: {title}")
            print(f"   时长: {get_video_duration_display(duration)}")
            print(f"   视频ID: {video_id}")

            # 下载视频
            print(f"\n📥 开始下载...")
            info = ydl.extract_info(url, download=True)

            # 获取下载的文件路径
            video_filename = ydl.prepare_filename(info)
            video_path = Path(video_filename)

            # 查找字幕文件
            subtitle_path = None
            subtitle_exts = ['.en.vtt', '.vtt']
            for ext in subtitle_exts:
                potential_sub = video_path.with_suffix(ext)
                # 处理带语言代码的字幕文件
                if not potential_sub.exists():
                    # 尝试 <filename>.en.vtt 格式
                    stem = video_path.stem
                    potential_sub = video_path.parent / f"{stem}.en.vtt"

                if potential_sub.exists():
                    subtitle_path = potential_sub
                    break

            # 获取文件大小
            file_size = video_path.stat().st_size if video_path.exists() else 0

            # 验证下载结果
            if not video_path.exists():
                raise Exception("Video file not found after download")

            print(f"\n✅ 视频下载完成: {video_path.name}")
            print(f"   大小: {format_file_size(file_size)}")

            if subtitle_path and subtitle_path.exists():
                print(f"✅ 字幕下载完成: {subtitle_path.name}")
            else:
                print(f"⚠️  未找到英文字幕")
                print(f"   提示：某些视频可能没有字幕或需要自动生成")

            return {
                'video_path': str(video_path),
                'subtitle_path': str(subtitle_path) if subtitle_path else None,
                'title': title,
                'duration': duration,
                'file_size': file_size,
                'video_id': video_id
            }

    except Exception as e:
        print(f"\n❌ 下载失败: {str(e)}")
        raise


def _progress_hook(d):
    """下载进度回调"""
    if d['status'] == 'downloading':
        # 显示下载进度
        if 'downloaded_bytes' in d and 'total_bytes' in d and d['total_bytes']:
            percent = d['downloaded_bytes'] / d['total_bytes'] * 100
            downloaded = format_file_size(d['downloaded_bytes'])
            total = format_file_size(d['total_bytes'])
            speed = d.get('speed', 0)
            speed_str = format_file_size(speed) + '/s' if speed else 'N/A'

            # 使用 \r 实现进度条覆盖
            bar_length = 30
            filled = int(bar_length * percent / 100)
            bar = '█' * filled + '░' * (bar_length - filled)

            print(f"\r   [{bar}] {percent:.1f}% - {downloaded}/{total} - {speed_str}", end='', flush=True)
        elif 'downloaded_bytes' in d:
            # 无总大小信息时，只显示已下载
            downloaded = format_file_size(d['downloaded_bytes'])
            speed = d.get('speed', 0)
            speed_str = format_file_size(speed) + '/s' if speed else 'N/A'
            print(f"\r   下载中... {downloaded} - {speed_str}", end='', flush=True)

    elif d['status'] == 'finished':
        print()  # 换行


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("Usage: python download_video.py <youtube_url> [output_dir]")
        print("   or: python download_video.py <local_media_path> [subtitle_path]")
        print("\nExample:")
        print("  python download_video.py https://youtube.com/watch?v=Ckt1cj0xjRM")
        print("  python download_video.py https://youtube.com/watch?v=Ckt1cj0xjRM ~/Downloads")
        print("  python download_video.py /path/to/video.mp4 /path/to/subtitles.vtt")
        print("  python download_video.py /path/to/audio.mp3 /path/to/subtitles.srt")
        sys.exit(1)

    source = sys.argv[1]
    arg2 = sys.argv[2] if len(sys.argv) > 2 else None

    try:
        if Path(source).expanduser().exists():
            subtitle_path = None
            if arg2 and Path(arg2).expanduser().exists():
                if Path(arg2).suffix.lower() in {'.vtt', '.srt'}:
                    subtitle_path = arg2
            result = download_video(source, subtitle_path=subtitle_path)
        else:
            result = download_video(source, output_dir=arg2)

        # 输出 JSON 结果（供其他脚本使用）
        print("\n" + "="*60)
        print("下载结果 (JSON):")
        print(json.dumps(result, indent=2, ensure_ascii=False))

    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
