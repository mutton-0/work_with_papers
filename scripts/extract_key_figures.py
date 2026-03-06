#!/usr/bin/env python3
"""
extract_key_figures.py
智能提取论文的关键Figure（只提取架构图和主要图表）

策略：
- 识别包含"framework/architecture/overview"等关键词的Figure
- 精确截取图片+图注
- 避免重复，选择最佳质量的版本
- 按页码和大小优先级选择

使用：
    python3 extract_key_figures.py <pdf_path> <output_dir>
"""

import sys
import re
from pathlib import Path
from collections import defaultdict

try:
    import fitz
except ImportError:
    print("❌ 缺少PyMuPDF库")
    print("请运行：pip install PyMuPDF")
    sys.exit(1)


# 关键词权重
KEYWORD_WEIGHTS = {
    # 架构相关（高权重）
    'framework': 10,
    'architecture': 10,
    'overview': 10,  # 提升权重：总览图非常重要
    'structure': 8,
    'pipeline': 7,
    'diagram': 7,
    'workflow': 7,
    'flowchart': 7,
    'model': 5,
    'system': 5,
    'method': 5,

    # 中文架构相关
    '框架': 10,
    '架构': 10,
    '总览': 10,
    '结构': 8,
    '流程': 7,
    '模型': 5,
    '方法': 5,

    # 训练/推理相关（高权重）- 训练过程图非常重要
    'training': 10,
    'pretrain': 8,
    'pretraining': 8,
    'fine-tuning': 7,
    'inference': 9,
    'prediction': 7,
    'learning': 6,
    'optimization': 6,
    '训练': 10,
    '预训练': 8,
    '微调': 7,
    '推理': 9,
    '预测': 7,

    # 模型关键组件（高权重）- 编码器/解码器等核心模块
    'encoder': 10,
    'decoder': 10,
    'predictor': 10,
    'probe': 10,
    'mask': 9,
    'masking': 9,
    'attention': 7,
    'transformer': 7,
    'token': 6,
    '编码器': 10,
    '解码器': 10,
    '预测器': 10,
    '探针': 10,
    '掩码': 9,

    # 流程图相关（高权重）- 包含箭头等流程元素
    'arrow': 8,
    'flow': 7,
    'process': 7,
    'step': 6,
    'stage': 7,
    'multistage': 8,
    '箭头': 8,
    '阶段': 7,

    # 领域关键词（高权重）- 用户指出的重要线索
    'sim-to-real': 10,
    'real-to-sim': 10,
    'reality gap': 10,
    'transfer': 6,
    'adaptation': 6,
    'simulation': 5,

    # 实验相关（中权重）
    'performance': 4,
    'results': 4,
    'comparison': 4,
    'ablation': 4,
    'benchmark': 4,
    'evaluation': 4,

    # 其他（低权重）
    'example': 2,
    'visualization': 2,
    'illustration': 2,
}


def calculate_caption_score(caption, paper_title_keywords=None):
    """
    计算图注的重要性分数

    Args:
        caption: 图注文本
        paper_title_keywords: 论文标题中的关键词列表（可选）

    Returns:
        分数（越高越重要）
    """
    caption_lower = caption.lower()
    score = 0

    # 检测标准关键词
    for keyword, weight in KEYWORD_WEIGHTS.items():
        if keyword in caption_lower:
            score += weight

    # 检测论文标题关键词（新增）
    if paper_title_keywords:
        for keyword in paper_title_keywords:
            if keyword.lower() in caption_lower:
                score += 8  # 包含论文标题关键词 = 重要

    # 检测是否在前几个 Figure（通常前3个Figure包含架构图）
    # 这个在外部通过 figure_num 判断

    # 图注长度也增加分数（详细的图注通常更重要）
    score += min(len(caption) / 10, 10)

    return score


def find_figures_in_page(page, page_num):
    """在页面中查找Figure"""
    text_dict = page.get_text("dict")
    blocks = text_dict["blocks"]

    figures = []

    for i, block in enumerate(blocks):
        if block['type'] != 0:
            continue

        # 提取文本
        text = ""
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                text += span.get("text", "") + " "

        text = text.strip()

        # 查找Figure标注
        # 匹配：Figure 1:, Figure 2., Figure 1 (空格), Fig. 1:, 图1：等
        pattern = r'(Figure|Fig\.?|图)\s*(\d+)[:\.\s]+(.+?)(?=\n|$)'

        for match in re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE):
            figure_num = match.group(2)
            caption_text = match.group(3).strip()

            # 跳过过短的caption（可能是误匹配）
            if len(caption_text) < 5:
                continue

            # 计算重要性分数
            score = calculate_caption_score(caption_text)

            # 获取文本块位置
            text_bbox = fitz.Rect(block["bbox"])

            # 查找上方的图片
            image_bbox = find_image_above_smart(page, text_bbox, blocks)

            if image_bbox:
                combined_bbox = fitz.Rect(
                    min(image_bbox.x0, text_bbox.x0),
                    image_bbox.y0,
                    max(image_bbox.x1, text_bbox.x1),
                    text_bbox.y1 + 20  # 包含图注下方一点空间
                )

                figures.append({
                    'number': figure_num,
                    'bbox': combined_bbox,
                    'caption': caption_text[:150],
                    'score': score,
                    'page': page_num + 1,
                    'size': (combined_bbox.x1 - combined_bbox.x0) * (combined_bbox.y1 - combined_bbox.y0)
                })

    return figures


def find_image_above_smart(page, text_bbox, all_blocks):
    """智能查找文本上方的图片区域"""
    search_y0 = max(0, text_bbox.y0 - 500)
    search_y1 = text_bbox.y0 - 5

    # 收集图片块
    image_blocks = []
    for block in all_blocks:
        if block['type'] == 1:  # 图片类型
            block_bbox = fitz.Rect(block['bbox'])
            if block_bbox.y1 > search_y0 and block_bbox.y0 < search_y1:
                image_blocks.append(block_bbox)

    if image_blocks:
        # 合并所有图片块
        x0 = min(r.x0 for r in image_blocks)
        y0 = min(r.y0 for r in image_blocks)
        x1 = max(r.x1 for r in image_blocks)
        y1 = max(r.y1 for r in image_blocks)
        return fitz.Rect(x0, y0, x1, y1)

    # 没找到图片块，返回None（不要估算）
    return None


def extract_figure(page, bbox, output_path, dpi=200):
    """提取Figure区域"""
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, clip=bbox)
    pix.save(output_path)


def extract_key_figures(pdf_path, output_dir, dpi=200, min_score=15):
    """
    提取关键Figure

    Args:
        pdf_path: PDF路径
        output_dir: 输出目录
        dpi: 分辨率
        min_score: 最低分数阈值（筛选重要Figure）
    """
    doc = fitz.open(pdf_path)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    print(f"\n📄 智能提取关键Figure: {Path(pdf_path).name}")
    print(f"   总页数: {len(doc)}")
    print(f"   最低分数: {min_score}\n")

    # 收集所有Figure
    all_figures = []
    for page_num in range(len(doc)):
        page = doc[page_num]
        figures = find_figures_in_page(page, page_num)
        all_figures.extend(figures)

    # 按Figure编号分组，选择最佳版本
    figures_by_num = defaultdict(list)
    for fig in all_figures:
        figures_by_num[fig['number']].append(fig)

    # 对每个Figure编号，选择最佳版本
    best_figures = {}
    for fig_num, candidates in figures_by_num.items():
        # 排序策略：
        # 1. 优先选择分数高的
        # 2. 分数相同时选择图片大的
        # 3. 再相同时选择页码靠前的
        best = max(candidates, key=lambda f: (f['score'], f['size'], -f['page']))

        # 只保留分数达标的
        if best['score'] >= min_score:
            best_figures[fig_num] = best

    print(f"📊 筛选结果:")
    print(f"   - 找到 {len(all_figures)} 个Figure候选")
    print(f"   - 去重后 {len(figures_by_num)} 个唯一编号")
    print(f"   - 筛选出 {len(best_figures)} 个关键Figure\n")

    # 提取选中的Figure
    extracted = []
    for fig_num in sorted(best_figures.keys(), key=lambda x: float(x)):
        fig = best_figures[fig_num]
        page = doc[fig['page'] - 1]

        output_file = output_path / f"figure{fig_num}.png"

        extract_figure(page, fig['bbox'], output_file, dpi)

        size_mb = output_file.stat().st_size / (1024 * 1024)

        print(f"✅ Figure {fig_num} (第{fig['page']}页, 分数:{fig['score']:.1f})")
        print(f"   图注: {fig['caption'][:80]}...")
        print(f"   文件: {output_file.name} ({size_mb:.2f}MB)\n")

        extracted.append(fig)

    doc.close()

    # 生成索引
    index_file = output_path / "figures_index.md"
    with open(index_file, 'w', encoding='utf-8') as f:
        f.write("# 提取的关键Figure\n\n")
        for fig in sorted(extracted, key=lambda x: float(x['number'])):
            f.write(f"## Figure {fig['number']}\n\n")
            f.write(f"- **页码**: {fig['page']}\n")
            f.write(f"- **重要性**: {fig['score']:.1f}\n")
            f.write(f"- **文件**: figure{fig['number']}.png\n")
            f.write(f"- **图注**: {fig['caption']}\n\n")
            f.write(f"![Figure {fig['number']}](figure{fig['number']}.png)\n\n")
            f.write("---\n\n")

    print(f"{'='*60}")
    print(f"✅ 完成！提取 {len(extracted)} 个关键Figure")
    print(f"   输出目录: {output_dir}")
    print(f"   索引文件: {index_file}")
    print(f"{'='*60}\n")

    return extracted


def main():
    if len(sys.argv) < 3:
        print("智能关键Figure提取")
        print("\n使用方式:")
        print("  python3 extract_key_figures.py <pdf> <output_dir> [dpi] [min_score]")
        print("\n示例:")
        print("  # 默认设置")
        print("  python3 extract_key_figures.py paper.pdf figures/")
        print("\n  # 只提取架构图（高分数阈值）")
        print("  python3 extract_key_figures.py paper.pdf figures/ 200 20")
        print("\n  # 提取所有Figure（低分数阈值）")
        print("  python3 extract_key_figures.py paper.pdf figures/ 200 5")
        print("\n参数:")
        print("  dpi: 分辨率，默认200")
        print("  min_score: 最低分数，默认15（只提取重要Figure）")
        sys.exit(1)

    pdf_path = sys.argv[1]
    output_dir = sys.argv[2]
    dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    min_score = float(sys.argv[4]) if len(sys.argv) > 4 else 15

    if not Path(pdf_path).exists():
        print(f"❌ PDF文件不存在: {pdf_path}")
        sys.exit(1)

    extract_key_figures(pdf_path, output_dir, dpi, min_score)


if __name__ == "__main__":
    main()
