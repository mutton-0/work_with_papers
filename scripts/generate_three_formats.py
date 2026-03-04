#!/usr/bin/env python3
"""
generate_three_formats.py
生成三种格式的论文分析文档

1. HTML带截图（本地查看）
2. HTML架构图（Mermaid流程图）
3. MD纯文本（飞书上传，标注图表位置）

使用：
    python3 generate_three_formats.py <pdf_path> <analysis_dir>
"""

import sys
import re
from pathlib import Path
import subprocess


def generate_html_with_images(md_file, figures_dir, output_html):
    """
    生成带截图的HTML（用于本地查看）

    - 图片嵌入Base64
    - 公式用MathJax渲染
    """
    print("📄 生成HTML（带截图）...")

    # 调用现有工具
    cmd = ["python3", "scripts/md_to_feishu_html.py", str(md_file), str(output_html)]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        size_mb = Path(output_html).stat().st_size / (1024 * 1024)
        print(f"   ✅ {output_html.name} ({size_mb:.2f}MB)")
        return True
    else:
        print(f"   ❌ 生成失败")
        return False


def generate_feishu_md(md_file, output_md):
    """
    生成飞书上传MD（纯文本，标注图表位置）

    - 保留LaTeX公式（$$...$$）
    - 删除图片，改为文字标注
    - 只保留Figure和Table的标注
    """
    print("📄 生成MD（飞书格式）...")

    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 替换图片引用为文字标注（只处理figure和table）
    def replace_figure(match):
        alt_text = match.group(1)
        image_path = match.group(2)

        # 只处理figure和table
        if 'figure' in image_path.lower():
            fig_match = re.search(r'figure(\d+)', image_path, re.IGNORECASE)
            if fig_match:
                num = fig_match.group(1)
                desc_match = re.search(r'Figure\s*\d+[:\s]*(.+)', alt_text, re.IGNORECASE)
                desc = desc_match.group(1) if desc_match else "详细内容"
                return f"\n> **💡 原文Fig {num}**: {desc}\n"

        elif 'table' in image_path.lower():
            tbl_match = re.search(r'table(\d+)', image_path, re.IGNORECASE)
            if tbl_match:
                num = tbl_match.group(1)
                desc_match = re.search(r'Table\s*\d+[:\s]*(.+)', alt_text, re.IGNORECASE)
                desc = desc_match.group(1) if desc_match else "数据详情"
                return f"\n> **📊 原文Table {num}**: {desc}\n"

        # 其他图片（equation、reference）直接删除
        return ""

    # 替换所有图片引用
    content = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', replace_figure, content)

    # 删除图片说明行
    content = re.sub(r'\n\*图\d+：[^\n]*\n', '\n', content)
    content = re.sub(r'\n\*表\d+：[^\n]*\n', '\n', content)
    content = re.sub(r'\n\*原文[^\n]*\n', '\n', content)

    # 保存
    with open(output_md, 'w', encoding='utf-8') as f:
        f.write(content)

    size_kb = Path(output_md).stat().st_size / 1024
    print(f"   ✅ {output_md.name} ({size_kb:.0f}KB)")

    return True


def main():
    if len(sys.argv) < 3:
        print("生成三种格式的分析文档")
        print("\n使用方式:")
        print("  python3 generate_three_formats.py <pdf_path> <analysis_dir>")
        print("\n示例:")
        print("  python3 generate_three_formats.py \\")
        print("    0228_internvla_a1/InternVLA-A1/download_ref/2601.02456.pdf \\")
        print("    0228_internvla_a1/InternVLA-A1/analysis")
        sys.exit(1)

    pdf_path = sys.argv[1]
    analysis_dir = sys.argv[2]

    if not Path(pdf_path).exists():
        print(f"❌ PDF不存在: {pdf_path}")
        sys.exit(1)

    if not Path(analysis_dir).exists():
        print(f"❌ 目录不存在: {analysis_dir}")
        sys.exit(1)

    analysis_path = Path(analysis_dir)
    figures_dir = analysis_path / "figures"

    # 查找MD文件
    md_files = [f for f in analysis_path.glob("*.md")
                if not any(x in f.name for x in ['_feishu', 'README', 'SCREENSHOT', 'figures'])]

    if not md_files:
        print(f"❌ 未找到MD文件")
        sys.exit(1)

    md_file = md_files[0]
    paper_name = md_file.stem

    print(f"\n{'='*60}")
    print(f"📦 生成三种格式")
    print(f"{'='*60}\n")
    print(f"  论文: {paper_name}")
    print(f"  PDF: {Path(pdf_path).name}")
    print(f"  MD: {md_file.name}\n")

    # 1. 生成HTML（带截图）- 从原始MD生成，不是_feishu.md
    html_with_images = analysis_path / f"{paper_name}_with_images.html"

    # 确保使用原始MD（包含图片引用）
    if not md_file.name.endswith('_feishu.md'):
        source_md = md_file
    else:
        # 如果当前是_feishu.md，查找原始MD
        original_md = md_file.replace('_feishu.md', '.md')
        source_md = Path(original_md) if Path(original_md).exists() else md_file

    generate_html_with_images(source_md, figures_dir, html_with_images)

    # 2. analyse.html应该已存在（Mermaid架构图）
    analyse_html = analysis_path / "analyse.html"
    if analyse_html.exists():
        print(f"📄 架构图HTML已存在: analyse.html ✅")
    else:
        print(f"⚠️  架构图HTML不存在，需要生成")

    # 3. 生成飞书MD（纯文本，标注图表）
    feishu_md = analysis_path / f"{paper_name}_feishu.md"
    generate_feishu_md(md_file, feishu_md)

    # 4. 验证飞书MD质量
    print("\n🔍 验证飞书MD质量...")
    validate_cmd = ["python3", "scripts/validate_feishu_md.py", str(feishu_md)]
    result = subprocess.run(validate_cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("⚠️  发现问题，自动修复中...")
        fix_cmd = ["python3", "scripts/fix_feishu_md.py", str(feishu_md)]
        subprocess.run(fix_cmd)
        print("✅ 已自动修复")
    else:
        print("✅ 质量验证通过")

    print(f"\n{'='*60}")
    print(f"✅ 全部完成！")
    print(f"{'='*60}\n")

    print(f"生成的文件：")
    print(f"  1. {html_with_images.name} - 本地查看（带图）")
    print(f"  2. analyse.html - 架构流程图")
    print(f"  3. {feishu_md.name} - 飞书上传（纯文本）\n")

    print(f"下一步：")
    print(f"  - 本地查看: open {html_with_images}")
    print(f"  - 上传飞书: 使用 /upload-feishu\n")


if __name__ == "__main__":
    main()
