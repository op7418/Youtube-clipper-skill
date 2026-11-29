#!/usr/bin/env python3
"""
生成总结文案
基于章节信息生成适合社交媒体的文案
"""

import sys
import json
from pathlib import Path
from typing import Dict


def generate_summary(
    chapter_info: Dict,
    output_path: str = None
) -> str:
    """
    生成总结文案

    注意：此函数需要在 Claude Code Skill 环境中调用
    Claude 会自动处理文案生成逻辑

    Args:
        chapter_info: 章节信息，包含：
            - title: 章节标题
            - time_range: 时间范围
            - summary: 核心摘要
            - keywords: 关键词列表
        output_path: 输出文件路径（可选）

    Returns:
        str: 生成的文案
    """
    print(f"\n📝 Menghasilkan teks ringkasan...")
    print(f"   Bab: {chapter_info.get('title', 'Tidak diketahui')}")

    # 输出章节信息（供 Claude 分析）
    print("\n" + "="*60)
    print("Informasi bab (format JSON):")
    print("="*60)
    print(json.dumps(chapter_info, indent=2, ensure_ascii=False))

    print("\n" + "="*60)
    print("Persyaratan pembuatan teks ringkasan:")
    print("="*60)
    print("""
Buatlah teks ringkasan yang cocok untuk media sosial berdasarkan informasi bab di atas.

Persyaratan teks ringkasan:
1. Judul yang menarik (10-20 kata)
2. Poin inti (3-5 poin, masing-masing 1-2 kalimat)
3. Cocok untuk platform:
   - Xiaohongshu (小红书): bahasa sehari-hari, ada emoji, maksimal 1000 kata
   - Douyin (抖音): padat, sorot kalimat kunci, maksimal 300 kata
   - WeChat (微信公众号): detail, struktur jelas, tanpa batasan kata

Format output (Markdown):

# [Judul]

## Poin Inti

1. Poin 1
2. Poin 2
3. Poin 3

## Platform yang Cocok

### Versi Xiaohongshu (1000 kata)
[Isi teks ringkasan]

### Versi Douyin (300 kata)
[Isi teks ringkasan]

### Versi WeChat
[Isi teks ringkasan]

## Tag

#Tag1 #Tag2 #Tag3
""")

    # 生成基础文案（占位符）
    summary_template = f"""# {chapter_info.get('title', '未命名章节')}

## 章节信息

- 时间范围: {chapter_info.get('time_range', 'N/A')}
- 核心摘要: {chapter_info.get('summary', 'N/A')}
- 关键词: {', '.join(chapter_info.get('keywords', []))}

## 核心观点

[待生成 - Claude 会在 Skill 执行时自动填充]

## 适合平台

### 小红书版本

[待生成]

### 抖音版本

[待生成]

### 微信公众号版本

[待生成]

## 标签

{' '.join(['#' + kw for kw in chapter_info.get('keywords', [])])}

---

生成时间: {chapter_info.get('generated_at', 'N/A')}
"""

    # 保存到文件（如果指定）
    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(summary_template)

        print(f"✅ Teks ringkasan telah disimpan: {output_path}")

    return summary_template


def load_chapter_info(json_path: str) -> Dict:
    """
    从 JSON 文件加载章节信息

    Args:
        json_path: JSON 文件路径

    Returns:
        Dict: 章节信息
    """
    json_path = Path(json_path)
    if not json_path.exists():
        raise FileNotFoundError(f"JSON file not found: {json_path}")

    print(f"📂 Memuat informasi bab: {json_path.name}")

    with open(json_path, 'r', encoding='utf-8') as f:
        chapter_info = json.load(f)

    return chapter_info


def create_chapter_info(
    title: str,
    time_range: str,
    summary: str,
    keywords: list
) -> Dict:
    """
    创建章节信息字典

    Args:
        title: 章节标题
        time_range: 时间范围（如 "00:00 - 03:15"）
        summary: 核心摘要
        keywords: 关键词列表

    Returns:
        Dict: 章节信息
    """
    from datetime import datetime

    return {
        'title': title,
        'time_range': time_range,
        'summary': summary,
        'keywords': keywords,
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("Penggunaan: python generate_summary.py <chapter_info_json> [output_file]")
        print("   atau: python generate_summary.py --create <title> <time_range> <summary> <keywords> [output_file]")
        print("\nArguments:")
        print("  chapter_info_json - Jalur berkas JSON informasi bab")
        print("  output_file       - Jalur berkas keluaran (opsional, default summary.md)")
        print("\nArgument mode pembuatan:")
        print("  --create    - Mode pembuatan")
        print("  title       - Judul bab")
        print("  time_range  - Rentang waktu (contoh '00:00 - 03:15')")
        print("  summary     - Ringkasan inti")
        print("  keywords    - Kata kunci (dipisah koma)")
        print("\nContoh:")
        print("  python generate_summary.py chapter.json")
        print("  python generate_summary.py chapter.json summary.md")
        print("  python generate_summary.py --create 'Kurva Eksponensial AGI' '00:00-03:15' 'Ringkasan inti' 'AGI,pertumbuhan eksponensial,Claude' summary.md")
        sys.exit(1)

    try:
        if sys.argv[1] == '--create':
            # 创建模式
            if len(sys.argv) < 6:
                print("❌ Mode pembuatan membutuhkan: title, time_range, summary, keywords")
                sys.exit(1)

            title = sys.argv[2]
            time_range = sys.argv[3]
            summary = sys.argv[4]
            keywords = sys.argv[5].split(',')
            output_file = sys.argv[6] if len(sys.argv) > 6 else 'summary.md'

            chapter_info = create_chapter_info(title, time_range, summary, keywords)

        else:
            # JSON 模式
            json_file = sys.argv[1]
            output_file = sys.argv[2] if len(sys.argv) > 2 else 'summary.md'

            chapter_info = load_chapter_info(json_file)

        # 生成文案
        summary = generate_summary(chapter_info, output_file)

        print("\n" + "="*60)
        print("Pratinjau teks ringkasan yang dihasilkan:")
        print("="*60)
        print(summary)

        print("\n⚠️  Tips: skrip ini perlu dijalankan dalam Claude Code Skill")
        print("   Claude akan menghasilkan konten teks ringkasan yang detail secara otomatis")
        print("   Saat ini hanya mengeluarkan templat")

    except Exception as e:
        print(f"\n❌ Kesalahan: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
