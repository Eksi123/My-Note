#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清理 GPT 回答中开头的重复文字部分
去除如"《XXX》的主角是："、"《XXX》的世界背景是："等前缀
"""

import json
import re


def clean_gpt_answer(answer: str) -> str:
    """清理 GPT 回答开头的重复前缀"""
    # 匹配模式1：《小说名》（作者：XXX）的主角/世界背景/开头部分/高潮部分/结尾是：
    pattern1 = r"^《[^》]+》（作者：[^）]+）的(?:主角|世界背景|开头部分|高潮部分|结尾)是：\s*"
    # 匹配模式2：《小说名》的主角/世界背景/开头部分/高潮部分/结尾是：
    pattern2 = r"^《[^》]+》的(?:主角|世界背景|开头部分|高潮部分|结尾)是：\s*"
    
    cleaned = re.sub(pattern1, "", answer)
    cleaned = re.sub(pattern2, "", cleaned)
    return cleaned


def process_dataset(input_path: str, output_path: str):
    """处理整个数据集"""
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned_count = 0
    for item in data:
        for conv in item.get("conversations", []):
            if conv.get("from") == "gpt":
                original = conv["value"]
                cleaned = clean_gpt_answer(original)
                if cleaned != original:
                    conv["value"] = cleaned
                    cleaned_count += 1

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"处理完成！共清理了 {cleaned_count} 条 GPT 回答")
    print(f"输出文件：{output_path}")


if __name__ == "__main__":
    input_file = "real_novel_qa_sharegpt.json"
    output_file = "real_novel_qa_sharegpt_cleaned.json"
    process_dataset(input_file, output_file)
