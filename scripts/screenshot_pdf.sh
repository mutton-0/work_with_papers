#!/bin/bash
# screenshot_pdf.sh
# 超简单的PDF截图工具

if [ $# -lt 3 ]; then
    echo "使用方式: bash screenshot_pdf.sh <pdf> <page> <output_file> [crop]"
    echo ""
    echo "参数:"
    echo "  pdf: PDF文件路径"
    echo "  page: 页码（从1开始）"
    echo "  output_file: 输出文件名（如 figure2.png）"
    echo "  crop: 可选，裁剪区域"
    echo "    - full: 整页（默认）"
    echo "    - top: 上半部分"
    echo "    - bottom: 下半部分"
    echo "    - middle: 中间部分"
    echo "    - X,Y,W,H: 自定义坐标（百分比）"
    echo ""
    echo "示例:"
    echo "  # 截取第5页整页"
    echo "  bash screenshot_pdf.sh paper.pdf 5 figure2.png"
    echo ""
    echo "  # 截取第5页上半部分（Figure通常在页面上方）"
    echo "  bash screenshot_pdf.sh paper.pdf 5 figure2.png top"
    echo ""
    echo "  # 截取第18页下半部分（Reference在下方）"
    echo "  bash screenshot_pdf.sh paper.pdf 18 reference8.png bottom"
    echo ""
    echo "  # 自定义区域（x=10%, y=20%, width=80%, height=50%）"
    echo "  bash screenshot_pdf.sh paper.pdf 5 figure2.png 10,20,80,50"
    exit 1
fi

PDF="$1"
PAGE="$2"
OUTPUT="$3"
CROP="${4:-full}"

if [ ! -f "$PDF" ]; then
    echo "❌ PDF不存在: $PDF"
    exit 1
fi

# 使用Python脚本进行转换
python3 << EOFPYTHON
import sys
import fitz

pdf_path = "$PDF"
page_num = int("$PAGE") - 1
output_file = "$OUTPUT"
crop_mode = "$CROP"

doc = fitz.open(pdf_path)

if page_num < 0 or page_num >= len(doc):
    print(f"❌ 页码超出范围: {page_num + 1} (总共{len(doc)}页)")
    sys.exit(1)

page = doc[page_num]
rect = page.rect

# 根据裁剪模式调整
if crop_mode == "top":
    clip_rect = fitz.Rect(0, 0, rect.width, rect.height * 0.6)
elif crop_mode == "bottom":
    clip_rect = fitz.Rect(0, rect.height * 0.4, rect.width, rect.height)
elif crop_mode == "middle":
    clip_rect = fitz.Rect(0, rect.height * 0.2, rect.width, rect.height * 0.8)
elif "," in crop_mode:
    # 自定义坐标（百分比）
    parts = crop_mode.split(",")
    if len(parts) == 4:
        x, y, w, h = [float(p) / 100 for p in parts]
        clip_rect = fitz.Rect(
            rect.width * x,
            rect.height * y,
            rect.width * (x + w),
            rect.height * (y + h)
        )
    else:
        clip_rect = rect
else:
    clip_rect = rect

# 渲染
zoom = 200 / 72
mat = fitz.Matrix(zoom, zoom)
pix = page.get_pixmap(matrix=mat, clip=clip_rect)
pix.save(output_file)

size_mb = len(pix.tobytes()) / (1024 * 1024)
print(f"✅ 已保存: {output_file} ({size_mb:.2f}MB)")
print(f"   页码: {page_num + 1}")
print(f"   裁剪: {crop_mode}")

doc.close()
EOFPYTHON
