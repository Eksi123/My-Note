#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证 ShareGPT 格式数据集
"""

import json

def validate_sharegpt_data(file_path):
    """验证数据格式和完整性"""
    
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"总数据条数: {len(data)}")
    print("=" * 50)
    
    # 检查第一条和最后一条数据
    for idx in [0, -1]:
        entry = data[idx]
        print(f"\n检查第 {idx + 1} 条数据:")
        
        # 检查是否有 conversations 字段
        if "conversations" not in entry:
            print(f"  ❌ 缺少 conversations 字段")
            continue
        
        conversations = entry["conversations"]
        print(f"  ✓ conversations 数量: {len(conversations)}")
        
        # 检查是否有 10 轮对话 (5 个问题 + 5 个回答)
        if len(conversations) != 10:
            print(f"  ❌ 应该有 10 轮对话，实际有 {len(conversations)} 轮")
        else:
            print(f"  ✓ 对话轮数正确 (5 问 5 答)")
        
        # 检查每轮对话的格式
        for i, conv in enumerate(conversations):
            if "from" not in conv or "value" not in conv:
                print(f"  ❌ 第 {i + 1} 轮对话缺少 from 或 value 字段")
                continue
            
            expected_from = "human" if i % 2 == 0 else "gpt"
            if conv["from"] != expected_from:
                print(f"  ❌ 第 {i + 1} 轮对话的 from 字段错误，期望 {expected_from}，实际 {conv['from']}")
            
            if not conv["value"] or len(conv["value"]) < 10:
                print(f"  ❌ 第 {i + 1} 轮对话的 value 字段过短")
        
        # 提取小说名称
        if conversations and "value" in conversations[0]:
            title = conversations[0]["value"]
            print(f"  📖 小说: {title}")
    
    print("\n" + "=" * 50)
    print("数据验证完成!")
    
    # 统计信息
    total_conversations = sum(len(entry.get("conversations", [])) for entry in data)
    print(f"总对话轮数: {total_conversations}")
    print(f"平均每条约 {total_conversations / len(data):.1f} 轮对话")

if __name__ == "__main__":
    validate_sharegpt_data("novel_qa_sharegpt.json")
