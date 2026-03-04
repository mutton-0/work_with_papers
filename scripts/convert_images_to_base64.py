#!/usr/bin/env python3
"""
convert_images_to_base64.py
将 Markdown 中的本地图片引用转换为 Base64 编码，便于上传到飞书

使用方式:
    python convert_images_to_base64.py <markdown_file> [output_file]

示例:
    # 覆盖原文件
    python convert_images_to_base64.py paper.md

    # 保存到新文件
    python convert_images_to_base64.py paper.md paper_feishu.md
"""

import re
import base64
import sys
from pathlib import Path


def image_to_base64(image_path):
    """
    将图片转换为 Base64 编码的 Data URL

    Args:
        image_path: 图片文件路径

    Returns:
        Data URL 格式的字符串: data:image/png;base64,xxx
    """
    with open(image_path, 'rb') as f:
        image_data = f.read()

    # 检测图片类型
    ext = Path(image_path).suffix.lower()
    mime_types = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.gif': 'image/gif',
        '.svg': 'image/svg+xml',
        '.webp': 'image/webp'
    }
    mime_type = mime_types.get(ext, 'image/png')

    # 转换为 Base64
    base64_str = base64.b64encode(image_data).decode('utf-8')

    return f"data:{mime_type};base64,{base64_str}"


def convert_markdown_images(md_content, md_file_path):
    """
    转换 Markdown 中的图片引用为 Base64 编码

    Args:
        md_content: Markdown 文本内容
        md_file_path: Markdown 文件路径（用于解析相对路径）

    Returns:
        转换后的 Markdown 内容
    """
    md_dir = Path(md_file_path).parent

    # 匹配图片引用：![alt](path)
    pattern = r'!\[(.*?)\]\((.*?)\)'

    stats = {
        'total': 0,
        'converted': 0,
        'skipped': 0,
        'failed': 0
    }

    def replace_image(match):
        stats['total'] += 1
        alt_text = match.group(1)
        image_path = match.group(2)

        # 跳过已经是 URL 的图片
        if image_path.startswith(('http://', 'https://', 'data:')):
            stats['skipped'] += 1
            return match.group(0)

        # 解析相对路径
        if Path(image_path).is_absolute():
            abs_image_path = Path(image_path)
        else:
            abs_image_path = (md_dir / image_path).resolve()

        if not abs_image_path.exists():
            print(f"  ⚠️  图片不存在: {image_path}")
            stats['failed'] += 1
            return match.group(0)

        # 检查文件大小（飞书可能有限制）
        size_mb = abs_image_path.stat().st_size / (1024 * 1024)
        if size_mb > 5:  # 超过 5MB
            print(f"  ⚠️  图片过大 ({size_mb:.1f}MB): {image_path}，跳过")
            stats['skipped'] += 1
            return match.group(0)

        # 转换为 Base64
        try:
            base64_data = image_to_base64(abs_image_path)
            print(f"  ✓ 转换: {image_path} ({size_mb:.2f}MB)")
            stats['converted'] += 1
            return f"![{alt_text}]({base64_data})"
        except Exception as e:
            print(f"  ❌ 转换失败: {image_path} - {e}")
            stats['failed'] += 1
            return match.group(0)

    # 替换所有图片引用
    converted_md = re.sub(pattern, replace_image, md_content)

    # 打印统计信息
    print(f"\n📊 转换统计:")
    print(f"  - 总计: {stats['total']} 张图片")
    print(f"  - 已转换: {stats['converted']} 张")
    print(f"  - 已跳过: {stats['skipped']} 张（URL或过大）")
    print(f"  - 失败: {stats['failed']} 张")

    return converted_md


def process_markdown_file(md_file_path, output_path=None):
    """
    处理单个 Markdown 文件

    Args:
        md_file_path: 输入的 Markdown 文件路径
        output_path: 输出路径（如果为 None，则覆盖原文件）

    Returns:
        转换是否成功
    """
    md_path = Path(md_file_path)

    if not md_path.exists():
        print(f"❌ 文件不存在: {md_file_path}")
        return False

    if not md_path.suffix.lower() == '.md':
        print(f"❌ 不是 Markdown 文件: {md_file_path}")
        return False

    # 读取原始内容
    print(f"\n{'='*60}")
    print(f"处理文件: {md_file_path}")
    print(f"{'='*60}")

    with open(md_path, 'r', encoding='utf-8') as f:
        original_content = f.read()

    # 检查是否包含图片引用
    image_count = len(re.findall(r'!\[.*?\]\(.*?\)', original_content))
    if image_count == 0:
        print("  ℹ️  文件中没有图片引用，无需转换")
        return True

    print(f"  ℹ️  发现 {image_count} 处图片引用")

    # 转换图片
    converted_content = convert_markdown_images(original_content, md_path)

    # 计算大小变化
    original_size = len(original_content.encode('utf-8')) / (1024 * 1024)
    converted_size = len(converted_content.encode('utf-8')) / (1024 * 1024)
    size_increase = ((converted_size / original_size) - 1) * 100 if original_size > 0 else 0

    print(f"\n📦 文件大小:")
    print(f"  - 原始: {original_size:.2f} MB")
    print(f"  - 转换后: {converted_size:.2f} MB")
    print(f"  - 增加: {size_increase:+.1f}%")

    if converted_size > 20:
        print(f"  ⚠️  警告: 转换后文件超过 20MB，可能超出飞书限制")

    # 保存
    output_path = output_path or md_path
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(converted_content)

    print(f"\n✅ 保存到: {output_path}")
    print(f"{'='*60}\n")

    return True


def main():
    if len(sys.argv) < 2:
        print("图片转 Base64 工具 - 用于飞书上传")
        print("\n使用方式:")
        print("  python convert_images_to_base64.py <markdown_file> [output_file]")
        print("\n示例:")
        print("  # 覆盖原文件")
        print("  python convert_images_to_base64.py paper.md")
        print("\n  # 保存到新文件")
        print("  python convert_images_to_base64.py paper.md paper_feishu.md")
        print("\n  # 批量转换")
        print("  find . -name '*.md' -exec python convert_images_to_base64.py {} \\;")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    success = process_markdown_file(input_file, output_file)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
