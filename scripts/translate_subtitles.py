#!/usr/bin/env python3
"""
翻译字幕
批量翻译优化：每批 20 条字幕一起翻译，节省 95% API 调用
"""

import sys
import json
from pathlib import Path
from typing import List, Dict

from utils import seconds_to_time


def translate_subtitles_batch(
    subtitles: List[Dict],
    batch_size: int = 20,
    target_lang: str = "Bahasa Indonesia"
) -> List[Dict]:
    """
    批量翻译字幕

    注意：此函数需要在 Claude Code Skill 环境中调用
    Claude 会自动处理翻译逻辑

    Args:
        subtitles: 字幕列表（每项包含 {start, end, text}）
        batch_size: 每批翻译的字幕数量
        target_lang: 目标语言

    Returns:
        List[Dict]: 翻译后的字幕列表，每项包含 {start, end, text, translation}
    """
    print(f"\n🌐 Mulai menerjemahkan subtitle...")
    print(f"   Jumlah total: {len(subtitles)}")
    print(f"   Ukuran batch: {batch_size}")
    print(f"   Bahasa target: {target_lang}")

    # 准备批量翻译数据
    batches = []
    for i in range(0, len(subtitles), batch_size):
        batch = subtitles[i:i + batch_size]
        batches.append(batch)

    print(f"   Dibagi menjadi {len(batches)} batch")

    # 输出待翻译文本（供 Claude 处理）
    print("\n" + "="*60)
    print("Subtitle yang akan diterjemahkan (format JSON):")
    print("="*60)
    print(json.dumps(subtitles, indent=2, ensure_ascii=False))

    print("\n" + "="*60)
    print("Persyaratan terjemahan:")
    print("="*60)
    print(f"""
Terjemahkan subtitle di atas ke dalam {target_lang}.

Persyaratan terjemahan:
1. Jaga keakuratan istilah teknis
2. Ekspresi dalam bahasa sehari-hari (cocok untuk video pendek)
3. Ringkas dan lancar (hindari yang bertele-tele)
4. Pertahankan makna asli, jangan menambah atau mengurangi konten

Format output (JSON):
[
  {{"start": 0.0, "end": 3.5, "text": "Asli", "translation": "Terjemahan"}},
  {{"start": 3.5, "end": 7.2, "text": "Asli", "translation": "Terjemahan"}},
  ...
]

Terjemahkan per batch, masing-masing {batch_size} baris.
""")

    # 注意：实际翻译由 Claude 在 Skill 执行时完成
    # 这个脚本只是准备数据和提供接口
    # 返回占位符数据
    translated_subtitles = []
    for sub in subtitles:
        translated_subtitles.append({
            'start': sub['start'],
            'end': sub['end'],
            'text': sub['text'],
            'translation': '[Belum diterjemahkan]'  # Claude 会在运行时替换
        })

    return translated_subtitles


def create_bilingual_subtitles(
    subtitles: List[Dict],
    output_path: str,
    english_first: bool = True
) -> str:
    """
    创建双语字幕文件（SRT 格式）

    Args:
        subtitles: 字幕列表（包含 text 和 translation）
        output_path: 输出文件路径
        english_first: 英文在上（True）或中文在上（False）

    Returns:
        str: 输出文件路径
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"\n📝 Membuat berkas subtitle bilingval...")
    print(f"   Keluaran: {output_path}")
    print(f"   Urutan: {'Bahasa Inggris di atas, Bahasa Indonesia di bawah' if english_first else 'Bahasa Indonesia di atas, Bahasa Inggris di bawah'}")

    with open(output_path, 'w', encoding='utf-8') as f:
        for i, sub in enumerate(subtitles, 1):
            # SRT 序号
            f.write(f"{i}\n")

            # SRT 时间戳
            start_time = seconds_to_time(sub['start'], include_hours=True, use_comma=True)
            end_time = seconds_to_time(sub['end'], include_hours=True, use_comma=True)
            f.write(f"{start_time} --> {end_time}\n")

            # 双语文本
            english = sub['text']
            chinese = sub.get('translation', '[Belum diterjemahkan]')

            if english_first:
                f.write(f"{english}\n{chinese}\n")
            else:
                f.write(f"{chinese}\n{english}\n")

            # 空行分隔
            f.write("\n")

    print(f"✅ Subtitle bilingval telah disimpan: {output_path}")
    return str(output_path)


def load_subtitles_from_srt(srt_path: str) -> List[Dict]:
    """
    从 SRT 文件加载字幕

    Args:
        srt_path: SRT 文件路径

    Returns:
        List[Dict]: 字幕列表
    """
    try:
        import pysrt
    except ImportError:
        print("❌ Kesalahan: pysrt tidak terpasang")
        print("Pasang: pip install pysrt")
        sys.exit(1)

    srt_path = Path(srt_path)
    if not srt_path.exists():
        raise FileNotFoundError(f"SRT file not found: {srt_path}")

    print(f"📂 Memuat subtitle SRT: {srt_path.name}")

    subs = pysrt.open(srt_path)
    subtitles = []

    for sub in subs:
        # 转换时间为秒数
        start = sub.start.hours * 3600 + sub.start.minutes * 60 + sub.start.seconds + sub.start.milliseconds / 1000
        end = sub.end.hours * 3600 + sub.end.minutes * 60 + sub.end.seconds + sub.end.milliseconds / 1000

        subtitles.append({
            'start': start,
            'end': end,
            'text': sub.text.replace('\n', ' ')  # 合并多行
        })

    print(f"   Ditemukan {len(subtitles)} baris subtitle")
    return subtitles


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("Penggunaan: python translate_subtitles.py <subtitle_file> [output_file] [batch_size] [target_lang]")
        print("\nArgumen:")
        print("  subtitle_file - Jalur berkas subtitle (format SRT)")
        print("  output_file   - Jalur berkas keluaran (opsional, default <nama_file_asli>_bilingual.srt)")
        print("  batch_size    - Jumlah subtitle per batch (opsional, default 20)")
        print("  target_lang   - Bahasa target (opsional, default Bahasa Indonesia)")
        print("\nContoh:")
        print("  python translate_subtitles.py subtitle.srt")
        print("  python translate_subtitles.py subtitle.srt bilingual.srt")
        print("  python translate_subtitles.py subtitle.srt bilingual.srt 30")
        print("  python translate_subtitles.py subtitle.srt bilingual.srt 30 Bahasa Inggris")
        print("\nCatatan:")
        print("  Ketika dijalankan di dalam Claude Code Skill, Claude akan menangani terjemahan secara otomatis")
        print("  Saat dijalankan sendiri, akan mengeluarkan data yang akan diterjemahkan untuk diproses manual")
        sys.exit(1)

    subtitle_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    batch_size = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    target_lang = sys.argv[4] if len(sys.argv) > 4 else "Bahasa Indonesia"

    try:
        # 加载字幕
        subtitles = load_subtitles_from_srt(subtitle_file)

        if not subtitles:
            print("❌ Tidak ada subtitle yang valid")
            sys.exit(1)

        # 翻译字幕（准备数据）
        translated = translate_subtitles_batch(subtitles, batch_size, target_lang)

        # 设置输出路径
        if output_file is None:
            subtitle_path = Path(subtitle_file)
            output_file = subtitle_path.parent / f"{subtitle_path.stem}_bilingual.srt"

        # 创建双语字幕
        # 注意：在实际使用中，Claude 会先完成翻译，然后再调用这个函数
        print("\n⚠️  Tips: skrip ini perlu dijalankan dalam Claude Code Skill")
        print("   Claude akan menangani logika terjemahan secara otomatis")
        print("   Saat ini hanya mengeluarkan data yang akan diterjemahkan")

    except Exception as e:
        print(f"\n❌ Kesalahan: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
