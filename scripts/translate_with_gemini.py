#!/usr/bin/env python3
"""
使用 Gemini 2.5 Flash Lite API 自動翻譯字幕
批量處理，快速且經濟
"""

import sys
import json
import os
from pathlib import Path
import google.generativeai as genai

def parse_srt(srt_path):
    """解析 SRT 文件"""
    with open(srt_path, 'r', encoding='utf-8') as f:
        content = f.read()

    blocks = content.strip().split('\n\n')
    subtitles = []

    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 3:
            index = lines[0]
            time = lines[1]
            text = '\n'.join(lines[2:])
            subtitles.append({
                'index': index,
                'time': time,
                'text': text
            })

    return subtitles

def translate_batch_with_gemini(texts, batch_size=30):
    """使用 Gemini API 批量翻譯"""
    genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))
    model = genai.GenerativeModel('gemini-2.5-flash-lite')

    # 批量翻譯
    batches = [texts[i:i + batch_size] for i in range(0, len(texts), batch_size)]
    translations = []

    for batch_num, batch in enumerate(batches, 1):
        print(f"   翻譯批次 {batch_num}/{len(batches)}...", end="", flush=True)

        # 構建提示詞
        numbered_texts = '\n'.join([f'{i+1}. {text}' for i, text in enumerate(batch)])

        prompt = f"""請將以下中文字幕翻譯為英文。

要求：
1. 保持 GMAT 考試相關術語的準確性（例如：Argument Evaluation, Critical Reasoning 等保持英文）
2. 自然流暢的英文表達
3. 簡潔精煉（適合字幕）
4. 保持原意

字幕文本（每行一條）：
{numbered_texts}

請按相同順序輸出翻譯結果，每行一條，格式：
1. [English translation]
2. [English translation]
...

只輸出翻譯結果，不要其他說明。"""

        try:
            response = model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.3,  # 較低溫度以獲得更一致的翻譯
                )
            )

            # 解析翻譯結果
            response_text = response.text.strip()
            translated_lines = []
            for line in response_text.split('\n'):
                line = line.strip()
                if line and '. ' in line:
                    # 移除編號
                    translated_text = line.split('. ', 1)[1] if '. ' in line else line
                    translated_lines.append(translated_text)

            # 確保翻譯數量匹配
            while len(translated_lines) < len(batch):
                translated_lines.append(batch[len(translated_lines)])

            translations.extend(translated_lines[:len(batch)])
            print(" ✅")

        except Exception as e:
            print(f" ❌ 錯誤: {str(e)[:50]}")
            # 失敗時使用原文
            translations.extend(batch)

    return translations

def main():
    """主函數"""
    if len(sys.argv) != 3:
        print("用法: python translate_with_gemini.py <input_srt> <output_json>")
        sys.exit(1)

    input_srt = sys.argv[1]
    output_json = sys.argv[2]

    print(f"🌐 使用 Gemini 2.5 Flash Lite 翻譯字幕...")
    print(f"   輸入: {Path(input_srt).name}")

    # 解析 SRT
    subtitles = parse_srt(input_srt)
    texts = [sub['text'] for sub in subtitles]

    print(f"   總條數: {len(subtitles)}")

    # 翻譯（中文→英文）
    translations = translate_batch_with_gemini(texts, batch_size=30)

    # 確保翻譯數量匹配
    if len(translations) < len(subtitles):
        print(f"⚠️  翻譯條數不足，補充原文")
        translations.extend(texts[len(translations):])

    # 生成輸出（原文=中文，translation=英文）
    result = []
    for sub, translation in zip(subtitles, translations):
        result.append({
            'time': sub['time'],
            'text': sub['text'],  # 中文原文
            'translation': translation  # 英文翻譯
        })

    # 保存 JSON
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"✅ 翻譯完成")
    print(f"   輸出: {Path(output_json).name}")

if __name__ == '__main__':
    main()
