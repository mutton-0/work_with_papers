#!/usr/bin/env python3
"""
md_to_docx.py
将Markdown转换为DOCX（Word文档），图片自动嵌入

使用：
    python3 md_to_docx.py <markdown_file> [output_docx]

依赖：
    pip install python-docx markdown
"""

import sys
import re
from pathlib import Path

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    import markdown
    from bs4 import BeautifulSoup
except ImportError:
    print("❌ 缺少必要的库")
    print("请运行：pip install python-docx markdown beautifulsoup4")
    sys.exit(1)


def add_markdown_to_docx(md_content, md_file_path, doc):
    """将Markdown内容添加到DOCX文档"""
    md_dir = Path(md_file_path).parent

    # 解析Markdown
    html = markdown.markdown(
        md_content,
        extensions=['extra', 'tables', 'fenced_code']
    )
    soup = BeautifulSoup(html, 'html.parser')

    for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'img', 'pre', 'table']):
        if element.name in ['h1', 'h2', 'h3', 'h4']:
            # 标题
            level = int(element.name[1])
            p = doc.add_heading(element.get_text(), level=level)

        elif element.name == 'p':
            # 段落
            text = element.get_text()
            if text.strip():
                p = doc.add_paragraph(text)

        elif element.name == 'img':
            # 图片
            img_src = element.get('src')
            img_alt = element.get('alt', '')

            # 处理本地图片
            if not img_src.startswith(('http://', 'https://', 'data:')):
                img_path = (md_dir / img_src).resolve()

                if img_path.exists():
                    # 检查文件大小
                    size_mb = img_path.stat().st_size / (1024 * 1024)

                    if size_mb > 10:
                        print(f"  ⚠️  图片过大({size_mb:.1f}MB)，跳过: {img_src}")
                        continue

                    # 添加图片说明
                    if img_alt:
                        doc.add_paragraph(img_alt, style='Caption')

                    # 插入图片（限制宽度）
                    try:
                        doc.add_picture(str(img_path), width=Inches(5.5))
                        print(f"  ✓ 嵌入图片: {img_src} ({size_mb:.2f}MB)")
                    except Exception as e:
                        print(f"  ❌ 插入失败: {img_src} - {e}")
                else:
                    print(f"  ⚠️  图片不存在: {img_src}")

        elif element.name == 'pre':
            # 代码块
            code_text = element.get_text()
            p = doc.add_paragraph(code_text)
            p.style = 'No Spacing'
            # 设置等宽字体
            for run in p.runs:
                run.font.name = 'Courier New'
                run.font.size = Pt(9)

        elif element.name == 'table':
            # 表格
            rows = element.find_all('tr')
            if rows:
                cols = len(rows[0].find_all(['th', 'td']))
                table = doc.add_table(rows=len(rows), cols=cols)
                table.style = 'Light Grid Accent 1'

                for i, row in enumerate(rows):
                    cells = row.find_all(['th', 'td'])
                    for j, cell in enumerate(cells):
                        table.rows[i].cells[j].text = cell.get_text()


def convert_markdown_to_docx(md_file_path, output_path=None):
    """转换Markdown为DOCX"""
    md_path = Path(md_file_path)

    if not md_path.exists():
        print(f"❌ 文件不存在: {md_file_path}")
        return False

    # 读取Markdown
    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # 创建文档
    doc = Document()

    # 设置样式
    style = doc.styles['Normal']
    style.font.name = 'Arial'
    style.font.size = Pt(11)

    print(f"\n{'='*60}")
    print(f"📄 转换: {md_file_path}")
    print(f"{'='*60}\n")

    # 转换内容
    add_markdown_to_docx(md_content, md_path, doc)

    # 保存
    if output_path is None:
        output_path = md_path.with_suffix('.docx')

    doc.save(str(output_path))

    # 统计
    size_mb = Path(output_path).stat().st_size / (1024 * 1024)

    print(f"\n{'='*60}")
    print(f"✅ 转换完成！")
    print(f"{'='*60}")
    print(f"  输出: {output_path}")
    print(f"  大小: {size_mb:.2f} MB")
    print(f"\n📤 上传到飞书:")
    print(f"  1. 飞书中点击「+」→「导入」")
    print(f"  2. 选择文件: {output_path}")
    print(f"  3. 等待上传")
    print(f"  4. 完成！")
    print(f"{'='*60}\n")

    return True


def main():
    if len(sys.argv) < 2:
        print("Markdown → DOCX 转换工具")
        print("\n使用方式:")
        print("  python3 md_to_docx.py <markdown_file> [output_docx]")
        print("\n示例:")
        print("  python3 md_to_docx.py paper.md")
        print("  python3 md_to_docx.py paper.md paper_feishu.docx")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    success = convert_markdown_to_docx(input_file, output_file)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
