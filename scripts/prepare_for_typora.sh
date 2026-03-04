#!/bin/bash
# prepare_for_typora.sh
# 准备文档用于Typora转换并上传到飞书

set -e

if [ $# -lt 1 ]; then
    echo "使用方式: bash prepare_for_typora.sh <markdown_file>"
    echo "示例: bash prepare_for_typora.sh task_1_vla/Paper/analysis/Paper.md"
    exit 1
fi

MD_FILE="$1"
MD_DIR=$(dirname "$MD_FILE")
MD_NAME=$(basename "$MD_FILE" .md)

echo "📄 准备文档用于Typora..."
echo "文件: $MD_FILE"

# 1. 检查Typora是否安装
if ! command -v open -a Typora &> /dev/null; then
    echo "⚠️  未检测到Typora，请先安装："
    echo "   https://typora.io/"
    exit 1
fi

# 2. 打开Markdown文件
echo "✅ 正在用Typora打开文件..."
open -a Typora "$MD_FILE"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📋 接下来请按照以下步骤操作："
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1️⃣  在Typora中点击 文件 → 导出 → HTML"
echo ""
echo "2️⃣  导出的HTML文件会包含所有图片（嵌入）"
echo ""
echo "3️⃣  用浏览器（Chrome/Edge）打开导出的HTML文件"
echo ""
echo "4️⃣  按 Ctrl+A (全选) → Ctrl+C (复制)"
echo ""
echo "5️⃣  打开飞书文档，按 Ctrl+V (粘贴)"
echo ""
echo "6️⃣  完成！图片和格式都会正常显示 ✨"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "💡 提示："
echo "   - Typora导出HTML时会自动嵌入图片"
echo "   - 飞书支持直接粘贴HTML内容"
echo "   - 这是目前最可靠的方案"
echo ""
