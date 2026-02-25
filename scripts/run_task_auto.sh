#!/bin/bash
# Task Auto: 自动分析论文
# 使用方法: bash scripts/run_task_auto.sh <pdf_url> <model_name> <task_dir>

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查参数
if [ $# -lt 3 ]; then
    print_error "参数不足"
    echo ""
    echo "使用方法: bash scripts/run_task_auto.sh <pdf_url> <model_name> <task_dir>"
    echo ""
    echo "参数说明:"
    echo "  pdf_url     : PDF 链接（arXiv 或直接 PDF URL）"
    echo "  model_name  : 论文主题/模型名称（用于创建目录）"
    echo "  task_dir    : 目标任务目录（task_1_vla/task_2_encoder/task_3_train_process）"
    echo ""
    echo "示例:"
    echo "  bash scripts/run_task_auto.sh https://arxiv.org/abs/2312.14238 InternVL3-78B task_1_vla"
    exit 1
fi

PDF_URL="$1"
MODEL_NAME="$2"
TASK_DIR="$3"

echo "========================================"
echo "  自动论文分析"
echo "========================================"
echo ""
print_info "PDF URL: $PDF_URL"
print_info "模型名称: $MODEL_NAME"
print_info "任务目录: $TASK_DIR"
echo ""

# 切换到项目目录
cd "$PROJECT_DIR"

# 验证任务目录
if [ ! -d "$TASK_DIR" ]; then
    print_error "任务目录不存在: $TASK_DIR"
    exit 1
fi

# 创建模型目录结构
TARGET_DIR="$TASK_DIR/$MODEL_NAME"
print_info "[1/4] 创建目录结构..."

mkdir -p "$TARGET_DIR/download_ref"
mkdir -p "$TARGET_DIR/analysis"

print_success "目录创建完成: $TARGET_DIR"

# 下载 PDF
print_info "[2/4] 下载 PDF..."

cd "$TARGET_DIR/download_ref"

# 处理 arXiv URL
if [[ "$PDF_URL" == *"arxiv.org/abs/"* ]]; then
    # 提取 arXiv ID
    ARXIV_ID=$(echo "$PDF_URL" | grep -oP '(?<=arxiv.org/abs/)[0-9.]+')
    PDF_DOWNLOAD_URL="https://arxiv.org/pdf/${ARXIV_ID}.pdf"
    PDF_FILENAME="${ARXIV_ID}.pdf"
    print_info "检测到 arXiv 链接，转换为: $PDF_DOWNLOAD_URL"
elif [[ "$PDF_URL" == *".pdf" ]]; then
    PDF_DOWNLOAD_URL="$PDF_URL"
    PDF_FILENAME="paper.pdf"
else
    print_error "不支持的 URL 格式: $PDF_URL"
    exit 1
fi

# 下载文件
if curl -L -f -o "$PDF_FILENAME" "$PDF_DOWNLOAD_URL" 2>/dev/null; then
    print_success "PDF 下载完成: $PDF_FILENAME"
else
    print_error "PDF 下载失败"
    exit 1
fi

cd "$PROJECT_DIR"

# 提取论文标题（如果有 pdftotext）
print_info "[3/4] 提取论文信息..."
if command -v pdftotext &> /dev/null; then
    TITLE=$(pdftotext -f 1 -l 1 "$TARGET_DIR/download_ref/$PDF_FILENAME" - 2>/dev/null | head -5 | grep -v "^$" | head -1 || echo "")
    if [ -n "$TITLE" ]; then
        print_info "论文标题: $TITLE"
    fi
else
    print_info "提示: 安装 pdftotext 可自动提取论文标题"
fi

# 生成分析指导文件
print_info "[4/4] 生成分析指导..."

cat > "$TARGET_DIR/.claude/SKILL.md" << EOF
# $MODEL_NAME - 执行指导

## 任务说明

1. 已下载论文到 \`download_ref/$PDF_FILENAME\`
2. 使用 Claude 分析论文，生成 \`analysis/after_read_paper.md\`
3. 绘制架构图，生成 \`analysis/analyse.html\`

## 执行步骤

### 1. 分析论文

请 Claude 深度阅读 \`download_ref/$PDF_FILENAME\` 并生成阅读笔记：

**分析重点：**
- 核心贡献和创新点
- 模型架构（encoder、decoder、维度参数）
- 多模态融合机制
- 训练数据和策略
- 性能指标和基准测试结果

**输出格式：**
- 使用有序列表组织内容
- 技术参数必须准确
- 保持学术严谨性
- 不使用 emoji 表情符号

**输出路径：** \`analysis/after_read_paper.md\`

### 2. 绘制流程图

根据论文内容绘制详细的模型架构流程图：

**图表要素：**
- 输入模块（标注维度）
- 编码器结构（标注层数）
- 融合机制
- 解码器结构
- 输出模块
- 数据流向（使用箭头）

**输出格式：** 使用 Mermaid 语法生成可交互的 HTML 文件

**输出路径：** \`analysis/analyse.html\`

## 检查清单

完成后应该有：
- [x] \`download_ref/$PDF_FILENAME\` 存在
- [ ] \`analysis/after_read_paper.md\` 内容完整
- [ ] \`analysis/analyse.html\` 可在浏览器打开

## 论文信息

- PDF URL: $PDF_URL
- 下载时间: $(date '+%Y-%m-%d %H:%M:%S')
EOF

mkdir -p "$TARGET_DIR/.claude"
mv "$PROJECT_DIR/$TARGET_DIR/.claude/SKILL.md" "$TARGET_DIR/.claude/SKILL.md" 2>/dev/null || true

print_success "分析指导已生成: $TARGET_DIR/.claude/SKILL.md"

# 完成
echo ""
echo "========================================"
echo "  准备工作完成！"
echo "========================================"
echo ""
echo "下一步操作："
echo "  1. 查看 PDF: $TARGET_DIR/download_ref/$PDF_FILENAME"
echo "  2. 查看指导: $TARGET_DIR/.claude/SKILL.md"
echo "  3. 让 Claude 执行: cd $TARGET_DIR && 请 Claude 按照 .claude/SKILL.md 执行分析"
echo ""
print_info "建议: 直接让 Claude 读取 PDF 并生成分析报告"
