# -*- coding: utf-8 -*-
"""
将 GPT 回答改写为偏文言白话风格
使用 OpenAI API 进行批量改写（优化版：逐条实时写入 + 超时控制）
"""

import json
import time
import os
from openai import OpenAI

# 系统提示词
SYSTEM_PROMPT = """你是一位精通古典文学的作家，擅长将现代白话文改写为偏文言白话的古典叙述风格。

改写要求：
1. 保持原文的核心信息和意思不变
2. 采用半文半白的语言风格，类似古典章回体小说的叙述方式
3. 适当使用古典词汇和句式，如"乃"、"其"、"遂"、"然"、"盖"等
4. 语言要典雅但不失通俗易懂，避免过于晦涩
5. 保持叙述的流畅性和连贯性
6. 不要添加原文没有的额外信息

示例：
原文：萧炎，天资聪颖的少年天才，十一岁就成为斗者。后因斗气突然消失沦为废物三年，在药老的指导下重新修炼，凭借坚强的意志和佛怒火莲等绝技，最终成为斗帝。
改写：萧炎者，天资颖慧之少年也，年方十一便已成就斗者之境。然斗气忽而消散，沦落为废人者三载，幸得药老指点，重新修炼，终凭坚忍意志与佛怒火莲等绝技，登临斗帝之位。

请只输出改写后的文本，不要添加任何解释。"""


def convert_to_classical_style(client: OpenAI, text: str) -> str:
    """将文本改写为偏文言白话风格"""
    try:
        response = client.chat.completions.create(
            model="qwen-turbo",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"请将以下内容改写为偏文言白话风格：\n\n{text}"}
            ],
            temperature=0.7,
            max_tokens=500,
            timeout=15
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"  ✗ {type(e).__name__}: {e}")
        return text


def process_dataset(input_path: str, output_path: str, client: OpenAI):
    """处理整个数据集，逐条实时写入"""
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    total_entries = len(data)
    total_rewrites = 0
    success_count = 0
    fail_count = 0
    
    # 初始化输出文件
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("[\n")

    print(f"开始处理 {total_entries} 条数据...")
    print("=" * 60)

    for idx, item in enumerate(data, 1):
        conversations = item.get("conversations", [])
        item_rewrites = 0
        
        # 改写所有 gpt 回答
        for conv in conversations:
            if conv.get("from") == "gpt":
                total_rewrites += 1
                item_rewrites += 1
                original = conv["value"]
                
                rewritten = convert_to_classical_style(client, original)
                conv["value"] = rewritten
                
                if rewritten != original:
                    success_count += 1
                else:
                    fail_count += 1

        # 实时写入当前条目
        with open(output_path, "a", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=2)
            # 如果不是最后一条，添加逗号
            if idx < total_entries:
                f.write(",\n")
            else:
                f.write("\n")

        # 打印进度
        print(f"✓ [{idx}/{total_entries}] 改写:{item_rewrites} 成功:{success_count} 失败:{fail_count}")

    # 关闭 JSON 数组
    with open(output_path, "a", encoding="utf-8") as f:
        f.write("]")

    print(f"\n{'=' * 60}")
    print(f"处理完成！")
    print(f"总条目：{total_entries} 条")
    print(f"总改写：{total_rewrites} 条 GPT 回答")
    print(f"成功：{success_count} 条")
    print(f"失败：{fail_count} 条")
    print(f"输出文件：{output_path}")


if __name__ == "__main__":
    # API 配置
    api_key = "sk-f29b7adf03ae4eeaa3565f98d5e1f650"

    if not api_key:
        print("请设置 API Key")
        exit(1)

    # 配置通义千问 API 端点
    client = OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
    )

    input_file = "real_novel_qa_sharegpt.json"
    output_file = "real_novel_qa_sharegpt_classical.json"

    # 检查输入文件是否存在
    if not os.path.exists(input_file):
        print(f"错误：找不到输入文件 {input_file}")
        exit(1)

    process_dataset(input_file, output_file, client)
