#!/bin/bash
# prepare_feishu_md.sh
# 准备飞书导入的MD文件（只包含Figure和Table截图，保留LaTeX公式）

set -e

if [ $# -lt 1 ]; then
    echo "使用方式: bash prepare_feishu_md.sh <analysis_dir>"
    echo ""
    echo "示例:"
    echo "  bash prepare_feishu_md.sh 0228_internvla_a1/InternVLA-A1/analysis"
    echo ""
    echo "生成目录结构:"
    echo "  <paper_name>_feishu/"
    echo "    ├── <paper_name>.md     # MD文件（LaTeX公式保留）"
    echo "    └── images/"
    echo "         ├── figure1.png    # 只包含Figure和Table"
    echo "         ├── figure2.png"
    echo "         ├── table1.png"
    echo "         └── ..."
    exit 1
fi

ANALYSIS_DIR="$1"

if [ ! -d "$ANALYSIS_DIR" ]; then
    echo "❌ 目录不存在: $ANALYSIS_DIR"
    exit 1
fi

# 获取论文名称
MD_FILE=$(find "$ANALYSIS_DIR" -maxdepth 1 -name "*.md" \
    ! -name "*_feishu*.md" \
    ! -name "README*.md" \
    ! -name "SCREENSHOT*.md" \
    ! -name "extract_*.md" \
    ! -name "figures_index.md" | head -1)

if [ -z "$MD_FILE" ] || [ ! -f "$MD_FILE" ]; then
    echo "❌ 未找到MD文件"
    exit 1
fi

PAPER_NAME=$(basename "$MD_FILE" .md)
BASE_DIR=$(dirname "$ANALYSIS_DIR")
OUTPUT_DIR="${BASE_DIR}/${PAPER_NAME}_feishu"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📦 准备飞书导入文件"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  输入: $ANALYSIS_DIR"
echo "  论文: $PAPER_NAME"
echo "  输出: $OUTPUT_DIR"
echo ""

# 清理并创建输出目录
rm -rf "$OUTPUT_DIR"
mkdir -p "$OUTPUT_DIR/images"

# 1. 复制MD文件
echo "📄 复制MD文件..."
cp "$MD_FILE" "$OUTPUT_DIR/${PAPER_NAME}.md"

# 2. 只复制Figure和Table（不要equation和reference）
if [ -d "$ANALYSIS_DIR/figures" ]; then
    echo "🖼️  复制Figure和Table..."

    # 复制figure*.png
    for fig in "$ANALYSIS_DIR/figures"/figure*.png; do
        if [ -f "$fig" ]; then
            cp "$fig" "$OUTPUT_DIR/images/"
            echo "   ✓ $(basename "$fig")"
        fi
    done

    # 复制table*.png
    for tbl in "$ANALYSIS_DIR/figures"/table*.png; do
        if [ -f "$tbl" ]; then
            cp "$tbl" "$OUTPUT_DIR/images/"
            echo "   ✓ $(basename "$tbl")"
        fi
    done

    IMG_COUNT=$(ls "$OUTPUT_DIR/images"/*.png 2>/dev/null | wc -l | xargs)
    echo "   共 $IMG_COUNT 张图片"
else
    echo "⚠️  未找到figures目录"
fi

# 3. 更新MD中的图片引用：简化为空alt text格式（飞书兼容）
echo ""
echo "🔧 更新图片引用..."

# 将 ![Figure X: ...](figures/figureX.png) 转换为 ![](images/figureX.png)
# 同时保留图片说明在下一行（斜体）
python3 << 'EOFPYTHON'
import re
import sys

md_file = sys.argv[1]

with open(md_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 替换Figure引用
# ![Figure X: 描述](figures/figureX.png) → ![](images/figureX.png)\n*图X：描述*
def replace_figure(match):
    alt_text = match.group(1)  # "Figure 1: 描述"
    image_path = match.group(2)  # "figures/figure1.png"

    # 提取Figure编号和描述
    fig_match = re.search(r'Figure\s*(\d+)[:\s]*(.+)', alt_text, re.IGNORECASE)
    if fig_match:
        fig_num = fig_match.group(1)
        description = fig_match.group(2).strip()
        # 转换路径
        new_path = image_path.replace('figures/figure', 'images/figure')
        # 简化为空alt text + 下一行说明
        return f"![](images/figure{fig_num}.png)\n\n*图{fig_num}：{description}*"
    else:
        # 普通替换
        return f"![]({image_path.replace('figures/', 'images/')})"

# 替换Table引用
def replace_table(match):
    alt_text = match.group(1)
    image_path = match.group(2)

    table_match = re.search(r'Table\s*(\d+)[:\s]*(.+)', alt_text, re.IGNORECASE)
    if table_match:
        table_num = table_match.group(1)
        description = table_match.group(2).strip()
        return f"![](images/table{table_num}.png)\n\n*表{table_num}：{description}*"
    else:
        return f"![]({image_path.replace('figures/', 'images/')})"

# 执行替换
content = re.sub(r'!\[([^\]]*Figure[^\]]*)\]\(([^)]+)\)', replace_figure, content)
content = re.sub(r'!\[([^\]]*Table[^\]]*)\]\(([^)]+)\)', replace_table, content)

# 保存
with open(md_file, 'w', encoding='utf-8') as f:
    f.write(content)

print("   ✅ 图片引用已简化为空alt text格式")
print("   ✅ 图片说明移至下一行（斜体）")
EOFPYTHON

python3 -c "import sys; sys.argv = ['', '$OUTPUT_DIR/${PAPER_NAME}.md']" << 'EOFPYTHON' 2>/dev/null || {
    # 如果Python脚本失败，使用简单的sed替换
    sed -i '' 's|figures/figure|images/figure|g' "$OUTPUT_DIR/${PAPER_NAME}.md"
    sed -i '' 's|figures/table|images/table|g' "$OUTPUT_DIR/${PAPER_NAME}.md"
    echo "   ✅ 使用简单替换"
}
EOFPYTHON

# 4. 删除无效的图片引用（equation和reference）
echo ""
echo "🧹 清理无效引用..."
sed -i '' '/!\[.*equation.*\]/d' "$OUTPUT_DIR/${PAPER_NAME}.md"
sed -i '' '/!\[.*reference.*\]/d' "$OUTPUT_DIR/${PAPER_NAME}.md"
sed -i '' '/\*原文公式/d' "$OUTPUT_DIR/${PAPER_NAME}.md"
sed -i '' '/\*参考文献\[/d' "$OUTPUT_DIR/${PAPER_NAME}.md"
echo "   ✅ 已删除equation和reference的图片引用"
echo "   ✅ LaTeX公式保留（飞书会自动解析）"

# 5. 统计
MD_SIZE=$(du -h "$OUTPUT_DIR/${PAPER_NAME}.md" | cut -f1)
TOTAL_SIZE=$(du -h -d 0 "$OUTPUT_DIR" | cut -f1)

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ 准备完成！"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  输出目录: $OUTPUT_DIR"
echo "  MD文件: ${PAPER_NAME}.md ($MD_SIZE)"
echo "  图片: $IMG_COUNT 张（只包含Figure和Table）"
echo "  总大小: $TOTAL_SIZE"
echo ""
echo "📤 飞书导入步骤："
echo "  1. 打开飞书"
echo "  2. 点击「+」→「导入」→「本地文档」"
echo "  3. 选择整个文件夹: $OUTPUT_DIR"
echo "     或选择: ${OUTPUT_DIR}/${PAPER_NAME}.md"
echo "  4. 飞书会自动解析Markdown语法"
echo "  5. 图片会正常显示"
echo "  6. 公式会自动渲染 ✨"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
