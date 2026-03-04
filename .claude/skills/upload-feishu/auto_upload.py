#!/usr/bin/env python3
"""
auto_upload.py
飞书自动上传完整流程

步骤：
1. 提取Figure和Table
2. 生成纯文本MD（只保留公式，删除图片引用）
3. 用API导入到飞书（公式自动渲染）
4. 打开images文件夹，引导用户手动上传图片
5. 记录文档链接
6. 发送飞书通知
"""

import os
import sys
import json
import re
import subprocess
from pathlib import Path
from datetime import datetime


def prepare_text_only_md(md_file, output_file):
    """
    准备纯文本MD（删除所有图片引用，保留公式）

    Returns:
        删除的图片数量
    """
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 统计图片引用
    image_refs = re.findall(r'!\[([^\]]*)\]\(([^)]+)\)', content)

    # 删除所有图片引用行
    content = re.sub(r'!\[([^\]]*)\]\([^)]+\)\n*', '', content)

    # 删除图片说明行（*图X：...*）
    content = re.sub(r'\*图\d+：[^\n]*\*\n*', '', content)
    content = re.sub(r'\*表\d+：[^\n]*\*\n*', '', content)

    # 保存
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)

    return len(image_refs)


def main():
    print("\n" + "━"*60)
    print("📤 飞书自动上传流程")
    print("━"*60 + "\n")

    # 示例：处理InternVLA-A1
    analysis_dir = "0228_internvla_a1/InternVLA-A1/analysis"
    feishu_dir = "0228_internvla_a1/InternVLA-A1/InternVLA-A1_feishu"

    if not os.path.exists(feishu_dir):
        print(f"❌ 目录不存在: {feishu_dir}")
        print("请先运行: bash scripts/prepare_feishu_md.sh")
        return

    # 1. 准备纯文本MD
    print("📄 步骤1：准备纯文本MD（删除图片引用，保留公式）")

    original_md = f"{feishu_dir}/InternVLA-A1.md"
    text_only_md = f"{feishu_dir}/InternVLA-A1_text_only.md"

    img_count = prepare_text_only_md(original_md, text_only_md)

    print(f"   ✅ 已删除 {img_count} 个图片引用")
    print(f"   ✅ 保留所有LaTeX公式")
    print(f"   ✅ 生成: {text_only_md}\n")

    # 2. 读取MD内容
    with open(text_only_md, 'r', encoding='utf-8') as f:
        md_content = f.read()

    print("📊 文档信息：")
    print(f"   - 字符数: {len(md_content)}")
    print(f"   - 公式数: {md_content.count('$$')}")
    print(f"   - 图片引用: 0（已删除）\n")

    # 3. 输出给Claude使用
    print("━"*60)
    print("✅ 准备完成！")
    print("━"*60)
    print("\n下一步（Claude执行）：")
    print("  1. 用MCP API导入这个纯文本MD")
    print("  2. 打开images/文件夹")
    print("  3. 引导用户手动添加图片")
    print("  4. 记录文档链接")
    print("  5. 发送飞书通知\n")

    # 保存MD内容供Claude读取
    result = {
        "file": text_only_md,
        "content": md_content,
        "image_dir": f"{feishu_dir}/images",
        "image_count": len(list(Path(f"{feishu_dir}/images").glob("*.png")))
    }

    with open('.upload_ready.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("✅ 数据已保存到 .upload_ready.json\n")


if __name__ == "__main__":
    main()
