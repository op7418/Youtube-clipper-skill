#!/usr/bin/env python3
"""
從 JSON 翻譯數據生成雙語 SRT 字幕
"""

import sys
import json

def main():
    """主函數"""
    if len(sys.argv) != 3:
        print("用法: python merge_bilingual_from_json.py <translation_json> <output_srt>")
        sys.exit(1)

    json_file = sys.argv[1]
    output_file = sys.argv[2]

    print(f"📝 從 JSON 生成雙語字幕...")

    # 讀取 JSON
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 生成 SRT
    with open(output_file, 'w', encoding='utf-8') as f:
        for i, item in enumerate(data, 1):
            f.write(f"{i}\n")
            f.write(f"{item['time']}\n")
            f.write(f"{item['text']}\n")
            f.write(f"{item['translation']}\n")
            f.write("\n")

    print(f"✅ 雙語字幕生成完成")
    print(f"   輸出: {output_file}")
    print(f"   條數: {len(data)}")

if __name__ == '__main__':
    main()
