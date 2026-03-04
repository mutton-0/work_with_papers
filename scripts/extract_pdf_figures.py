#!/usr/bin/env python3
"""
PDF 图表提取工具

功能：从 PDF 中提取指定页面的图表，保存为高质量 PNG 图片

使用方法：
    python scripts/extract_pdf_figures.py <pdf_path> <output_dir> [options]

示例：
    # 提取特定页面的图表
    python scripts/extract_pdf_figures.py \
        0228_internvla_a1/InternVLA-A1/download_ref/2601.02456.pdf \
        0228_internvla_a1/InternVLA-A1/analysis/figures \
        --pages 1,3,4,5,6,7,8

    # 提取所有页面
    python scripts/extract_pdf_figures.py \
        paper.pdf output_dir --all

依赖：
    pip install PyMuPDF Pillow
"""

import argparse
import os
import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
    from PIL import Image
except ImportError:
    print("错误：缺少必要的库")
    print("请运行：pip install PyMuPDF Pillow")
    sys.exit(1)


def extract_images_from_page(pdf_path, page_num, output_dir, dpi=150):
    """
    从 PDF 的指定页面提取所有图片

    Args:
        pdf_path: PDF 文件路径
        page_num: 页码（从 0 开始）
        output_dir: 输出目录
        dpi: 图片分辨率（默认 150 DPI）

    Returns:
        提取的图片文件列表
    """
    doc = fitz.open(pdf_path)
    page = doc[page_num]

    # 获取页面上的所有图片
    image_list = page.get_images(full=True)

    extracted_files = []

    if not image_list:
        print(f"  ⚠️  页面 {page_num + 1} 没有找到嵌入的图片，将渲染整页")
        # 如果没有嵌入图片，渲染整个页面
        pix = page.get_pixmap(dpi=dpi)
        output_path = os.path.join(output_dir, f"page_{page_num + 1}.png")
        pix.save(output_path)
        extracted_files.append(output_path)
        print(f"  ✓ 保存整页: {output_path}")
    else:
        # 提取每个嵌入的图片
        for img_index, img_info in enumerate(image_list):
            xref = img_info[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]

            # 保存图片
            output_path = os.path.join(
                output_dir,
                f"page_{page_num + 1}_img_{img_index + 1}.{image_ext}"
            )

            with open(output_path, "wb") as img_file:
                img_file.write(image_bytes)

            # 如果不是 PNG，转换为 PNG
            if image_ext != "png":
                img = Image.open(output_path)
                png_path = output_path.rsplit(".", 1)[0] + ".png"
                img.save(png_path, "PNG")
                os.remove(output_path)
                output_path = png_path

            extracted_files.append(output_path)
            print(f"  ✓ 提取图片 {img_index + 1}: {output_path}")

    doc.close()
    return extracted_files


def render_page_as_image(pdf_path, page_num, output_dir, dpi=150):
    """
    将 PDF 页面渲染为高质量图片

    Args:
        pdf_path: PDF 文件路径
        page_num: 页码（从 0 开始）
        output_dir: 输出目录
        dpi: 图片分辨率（默认 150 DPI）

    Returns:
        生成的图片文件路径
    """
    doc = fitz.open(pdf_path)
    page = doc[page_num]

    # 渲染页面为图片
    zoom = dpi / 72  # PDF 默认 72 DPI
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)

    output_path = os.path.join(output_dir, f"page_{page_num + 1}.png")
    pix.save(output_path)

    doc.close()
    return output_path


def extract_page_region(pdf_path, page_num, output_path, bbox, dpi=150):
    """
    从 PDF 页面提取指定区域

    Args:
        pdf_path: PDF 文件路径
        page_num: 页码（从 0 开始）
        output_path: 输出文件路径
        bbox: 边界框 (x0, y0, x1, y1)，单位为 PDF 坐标
        dpi: 图片分辨率
    """
    doc = fitz.open(pdf_path)
    page = doc[page_num]

    # 创建裁剪区域
    clip_rect = fitz.Rect(bbox)

    # 渲染裁剪区域
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, clip=clip_rect)

    pix.save(output_path)
    doc.close()


def main():
    parser = argparse.ArgumentParser(
        description="从 PDF 中提取图表",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 提取指定页面
  %(prog)s paper.pdf output/ --pages 1,3,4,5

  # 提取所有页面
  %(prog)s paper.pdf output/ --all

  # 指定分辨率
  %(prog)s paper.pdf output/ --pages 1-5 --dpi 300

  # 渲染整页（不提取嵌入图片）
  %(prog)s paper.pdf output/ --pages 1,3 --render-full
        """
    )

    parser.add_argument("pdf_path", help="PDF 文件路径")
    parser.add_argument("output_dir", help="输出目录")
    parser.add_argument(
        "--pages",
        help="要提取的页码，支持逗号分隔（1,3,5）或范围（1-5）"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="提取所有页面"
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=150,
        help="图片分辨率（默认 150 DPI）"
    )
    parser.add_argument(
        "--render-full",
        action="store_true",
        help="渲染整页而不是提取嵌入图片"
    )

    args = parser.parse_args()

    # 验证 PDF 文件
    if not os.path.exists(args.pdf_path):
        print(f"错误：PDF 文件不存在: {args.pdf_path}")
        sys.exit(1)

    # 创建输出目录
    os.makedirs(args.output_dir, exist_ok=True)

    # 解析页码
    page_numbers = []

    if args.all:
        doc = fitz.open(args.pdf_path)
        page_numbers = list(range(len(doc)))
        doc.close()
        print(f"提取所有页面（共 {len(page_numbers)} 页）")
    elif args.pages:
        for part in args.pages.split(","):
            part = part.strip()
            if "-" in part:
                start, end = map(int, part.split("-"))
                page_numbers.extend(range(start - 1, end))  # 用户输入从 1 开始
            else:
                page_numbers.append(int(part) - 1)  # 用户输入从 1 开始
        print(f"提取页面: {', '.join(str(p + 1) for p in page_numbers)}")
    else:
        print("错误：请指定 --pages 或 --all")
        sys.exit(1)

    # 提取图片
    all_extracted = []

    for page_num in page_numbers:
        print(f"\n处理页面 {page_num + 1}...")

        if args.render_full:
            # 渲染整页
            output_path = render_page_as_image(
                args.pdf_path,
                page_num,
                args.output_dir,
                args.dpi
            )
            all_extracted.append(output_path)
            print(f"  ✓ 渲染整页: {output_path}")
        else:
            # 提取嵌入图片
            extracted = extract_images_from_page(
                args.pdf_path,
                page_num,
                args.output_dir,
                args.dpi
            )
            all_extracted.extend(extracted)

    # 汇总
    print(f"\n{'='*60}")
    print(f"完成！共提取 {len(all_extracted)} 个文件")
    print(f"输出目录: {args.output_dir}")
    print(f"{'='*60}")

    # 生成文件列表
    list_file = os.path.join(args.output_dir, "extracted_files.txt")
    with open(list_file, "w") as f:
        for file_path in all_extracted:
            f.write(f"{os.path.basename(file_path)}\n")

    print(f"\n文件列表已保存到: {list_file}")


if __name__ == "__main__":
    main()
