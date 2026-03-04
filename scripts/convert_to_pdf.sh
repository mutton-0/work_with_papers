#!/bin/bash
# convert_to_pdf.sh
# 将Markdown转换为PDF，适合上传到飞书作为只读文档

set -e

if [ $# -lt 1 ]; then
    echo "使用方式: bash convert_to_pdf.sh <markdown_file> [output_pdf]"
    echo ""
    echo "示例:"
    echo "  bash convert_to_pdf.sh paper.md"
    echo "  bash convert_to_pdf.sh paper.md output.pdf"
    echo ""
    echo "需要安装: pandoc + texlive 或 wkhtmltopdf"
    exit 1
fi

MD_FILE="$1"
OUTPUT_PDF="${2:-${MD_FILE%.md}.pdf}"

if [ ! -f "$MD_FILE" ]; then
    echo "❌ 文件不存在: $MD_FILE"
    exit 1
fi

echo "📄 转换Markdown为PDF..."
echo "输入: $MD_FILE"
echo "输出: $OUTPUT_PDF"
echo ""

# 检查可用的转换工具
if command -v pandoc &> /dev/null; then
    echo "✅ 使用 pandoc + pdflatex"

    # 方法1: pandoc + LaTeX (质量最高)
    pandoc "$MD_FILE" \
        -o "$OUTPUT_PDF" \
        --pdf-engine=xelatex \
        -V CJKmainfont="PingFang SC" \
        -V geometry:margin=1in \
        --highlight-style=tango \
        2>/dev/null || {

        echo "⚠️  LaTeX失败，尝试使用wkhtmltopdf..."

        # 方法2: pandoc + wkhtmltopdf (需要wkhtmltopdf)
        pandoc "$MD_FILE" -o temp.html
        wkhtmltopdf temp.html "$OUTPUT_PDF" 2>/dev/null || {
            echo "❌ wkhtmltopdf也失败了"
            rm -f temp.html
            exit 1
        }
        rm -f temp.html
    }

elif command -v wkhtmltopdf &> /dev/null; then
    echo "✅ 使用 wkhtmltopdf"

    # 先转HTML，再转PDF
    # 注意：需要手动处理图片路径
    echo "⚠️  请确保图片路径正确"
    wkhtmltopdf "$MD_FILE" "$OUTPUT_PDF"

elif command -v mdpdf &> /dev/null; then
    echo "✅ 使用 mdpdf"
    mdpdf "$MD_FILE" "$OUTPUT_PDF"

else
    echo "❌ 未找到PDF转换工具"
    echo ""
    echo "请安装以下工具之一："
    echo ""
    echo "1. Pandoc + LaTeX (推荐):"
    echo "   brew install pandoc"
    echo "   brew install basictex  # macOS"
    echo ""
    echo "2. wkhtmltopdf:"
    echo "   brew install wkhtmltopdf"
    echo ""
    echo "3. mdpdf (Node.js):"
    echo "   npm install -g mdpdf"
    echo ""
    exit 1
fi

if [ -f "$OUTPUT_PDF" ]; then
    SIZE=$(du -h "$OUTPUT_PDF" | cut -f1)
    echo ""
    echo "✅ 转换成功！"
    echo "   文件: $OUTPUT_PDF"
    echo "   大小: $SIZE"
    echo ""
    echo "📤 接下来可以："
    echo "   1. 直接上传PDF到飞书"
    echo "   2. 或在飞书中创建文档并插入PDF"
else
    echo "❌ 转换失败"
    exit 1
fi
