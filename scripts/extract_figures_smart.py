#!/usr/bin/env python3
"""
extract_figures_smart.py
智能提取论文中的Figure（包含图片和图注）

功能：
- 自动识别"Figure X"标注
- 精确截取图片+图注区域
- 图注通常包含：framework, architecture, structure, overview等关键词

使用：
    python3 extract_figures_smart.py <pdf_path> <output_dir>
"""

import sys
import re
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    print("❌ 缺少PyMuPDF库")
    print("请运行：pip install PyMuPDF")
    sys.exit(1)


def find_figure_regions(page):
    """
    在页面中查找Figure区域

    Returns:
        List of (figure_num, bbox, caption_text)
    """
    # 提取文本块
    blocks = page.get_text("dict")["blocks"]

    figures = []

    for i, block in enumerate(blocks):
        if block['type'] != 0:  # 不是文本块
            continue

        # 提取文本
        text = ""
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                text += span.get("text", "") + " "

        text = text.strip()

        # 查找"Figure X"标注
        # 匹配：Figure 1, Figure 2.3, Fig. 1, 图1, 图 1 等
        figure_pattern = r'(?:Figure|Fig\.?|图)\s*(\d+(?:\.\d+)?)[:\.]?\s*(.*?)(?=Figure|Fig\.|图|\n\n|$)'

        match = re.search(figure_pattern, text, re.IGNORECASE)
        if match:
            figure_num = match.group(1)
            caption = match.group(2).strip()

            # 检查是否包含关键词（架构图相关）
            keywords = ['framework', 'architecture', 'structure', 'overview',
                       'pipeline', 'diagram', 'model', 'system',
                       '框架', '架构', '结构', '流程', '模型']

            has_keyword = any(kw.lower() in caption.lower() for kw in keywords)

            if has_keyword or len(caption) > 20:  # 有关键词或图注较长
                # 获取这个文本块的位置
                bbox = fitz.Rect(block["bbox"])

                # 寻找上方的图片区域
                # 在当前文本块上方查找图片或大空白区域
                image_bbox = find_image_above(page, bbox, blocks)

                if image_bbox:
                    # 合并图片区域和图注区域
                    combined_bbox = fitz.Rect(
                        min(image_bbox.x0, bbox.x0),
                        image_bbox.y0,
                        max(image_bbox.x1, bbox.x1),
                        bbox.y1
                    )

                    figures.append({
                        'number': figure_num,
                        'bbox': combined_bbox,
                        'caption': caption[:100],  # 截取前100字符
                        'has_keyword': has_keyword
                    })

                    print(f"  ✓ 发现 Figure {figure_num}: {caption[:50]}...")

    return figures


def find_image_above(page, text_bbox, all_blocks):
    """
    在文本块上方查找图片区域

    策略：
    1. 查找上方的图片块
    2. 或查找上方的大空白区域（可能是矢量图）
    """
    page_height = page.rect.height

    # 在文本块上方一定范围内搜索
    search_y0 = max(0, text_bbox.y0 - 400)  # 上方400点范围内
    search_y1 = text_bbox.y0

    candidate_regions = []

    for block in all_blocks:
        block_bbox = fitz.Rect(block['bbox'])

        # 检查是否在搜索区域内
        if block_bbox.y1 > search_y0 and block_bbox.y0 < search_y1:
            if block['type'] == 1:  # 图片块
                candidate_regions.append(block_bbox)
            elif block['type'] == 0:  # 文本块（可能是图的一部分）
                # 如果文本很少或很特殊，可能是图的标注
                pass

    if candidate_regions:
        # 合并所有候选区域
        x0 = min(r.x0 for r in candidate_regions)
        y0 = min(r.y0 for r in candidate_regions)
        x1 = max(r.x1 for r in candidate_regions)
        y1 = max(r.y1 for r in candidate_regions)
        return fitz.Rect(x0, y0, x1, y1)

    # 如果没找到图片块，尝试使用启发式方法
    # 假设图片在文本上方100-350点的位置
    estimated_y0 = max(0, text_bbox.y0 - 300)
    estimated_y1 = text_bbox.y0 - 10

    if estimated_y1 > estimated_y0:
        # 使用页面宽度的中心区域
        page_width = page.rect.width
        margin = page_width * 0.1  # 10%边距

        return fitz.Rect(
            margin,
            estimated_y0,
            page_width - margin,
            estimated_y1
        )

    return None


def extract_figure_region(page, bbox, output_path, dpi=200):
    """提取指定区域的图片"""
    # 扩展边界（添加一些边距）
    margin = 5
    bbox = fitz.Rect(
        max(0, bbox.x0 - margin),
        max(0, bbox.y0 - margin),
        min(page.rect.width, bbox.x1 + margin),
        min(page.rect.height, bbox.y1 + margin)
    )

    # 渲染这个区域
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, clip=bbox)

    pix.save(output_path)
    return output_path


def extract_figures_from_pdf(pdf_path, output_dir, dpi=200):
    """从PDF中提取所有Figure"""
    doc = fitz.open(pdf_path)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    all_figures = []

    print(f"\n📄 分析PDF: {pdf_path}")
    print(f"   总页数: {len(doc)}")
    print()

    # 遍历每一页
    for page_num in range(len(doc)):
        page = doc[page_num]
        print(f"📖 处理第 {page_num + 1} 页...")

        figures = find_figure_regions(page)

        for fig in figures:
            output_file = output_path / f"figure{fig['number']}.png"

            # 提取这个区域
            extract_figure_region(page, fig['bbox'], output_file, dpi)

            size_mb = output_file.stat().st_size / (1024 * 1024)
            print(f"     ✅ 保存: {output_file.name} ({size_mb:.2f}MB)")

            all_figures.append({
                'number': fig['number'],
                'caption': fig['caption'],
                'file': output_file.name,
                'page': page_num + 1
            })

    doc.close()

    # 生成索引文件
    index_file = output_path / "figures_index.txt"
    with open(index_file, 'w', encoding='utf-8') as f:
        f.write("论文Figure索引\n")
        f.write("="*60 + "\n\n")
        for fig in all_figures:
            f.write(f"Figure {fig['number']} (第{fig['page']}页)\n")
            f.write(f"  文件: {fig['file']}\n")
            f.write(f"  图注: {fig['caption']}\n")
            f.write("\n")

    print(f"\n{'='*60}")
    print(f"✅ 完成！共提取 {len(all_figures)} 个Figure")
    print(f"   输出目录: {output_dir}")
    print(f"   索引文件: {index_file}")
    print(f"{'='*60}\n")

    return all_figures


def main():
    if len(sys.argv) < 3:
        print("智能Figure提取工具")
        print("\n使用方式:")
        print("  python3 extract_figures_smart.py <pdf_path> <output_dir> [dpi]")
        print("\n示例:")
        print("  python3 extract_figures_smart.py paper.pdf figures/ 200")
        print("\n特点:")
        print("  - 自动识别'Figure X'标注")
        print("  - 精确截取图片+图注")
        print("  - 智能识别架构图关键词")
        sys.exit(1)

    pdf_path = sys.argv[1]
    output_dir = sys.argv[2]
    dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 200

    if not Path(pdf_path).exists():
        print(f"❌ PDF文件不存在: {pdf_path}")
        sys.exit(1)

    extract_figures_from_pdf(pdf_path, output_dir, dpi)


if __name__ == "__main__":
    main()
