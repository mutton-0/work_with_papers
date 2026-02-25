#!/bin/bash
# Task Auto Batch: 批量自动分析论文
# 使用方法: bash scripts/run_task_auto_batch.sh <task_dir> <pdf_url1> [pdf_url2] [pdf_url3] ...

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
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

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_header() {
    echo -e "${CYAN}$1${NC}"
}

# 从 arXiv 标题提取关键词作为文件夹名称
extract_folder_name() {
    local arxiv_id="$1"
    local title=""

    print_info "正在提取论文标题..."

    # 使用 arXiv API 获取论文标题
    title=$(curl -s "https://export.arxiv.org/api/query?id_list=${arxiv_id}" | \
            grep -oP '(?<=<title>).*?(?=</title>)' | \
            tail -1 | \
            sed 's/^[[:space:]]*//;s/[[:space:]]*$//')

    if [ -z "$title" ]; then
        print_warning "无法获取标题，使用 arXiv ID"
        echo "${arxiv_id}"
        return
    fi

    print_info "论文标题: $title"

    # 提取关键词（取前3-5个重要单词）
    # 去除常见停用词，保留有意义的单词
    folder_name=$(echo "$title" | \
                 tr '[:upper:]' '[:lower:]' | \
                 sed 's/[^a-z0-9 ]//g' | \
                 awk '{
                     for(i=1; i<=NF && i<=5; i++) {
                         word = $i
                         # 跳过常见停用词
                         if (word !~ /^(a|an|the|for|and|or|but|in|on|at|to|of|with|from|by)$/ && length(word) > 2) {
                             if (count < 4) {
                                 if (count > 0) printf "-"
                                 printf "%s", word
                                 count++
                             }
                         }
                     }
                 }')

    # 如果提取失败，使用 arXiv ID
    if [ -z "$folder_name" ]; then
        folder_name="${arxiv_id}"
    fi

    # 限制长度
    folder_name=$(echo "$folder_name" | cut -c 1-50)

    print_success "文件夹名称: $folder_name"
    echo "$folder_name"
}

# 处理单个 PDF
process_single_pdf() {
    local pdf_url="$1"
    local task_dir="$2"
    local index="$3"
    local total="$4"

    print_header ""
    print_header "=========================================="
    print_header "  处理论文 [$index/$total]"
    print_header "=========================================="
    echo ""
    print_info "PDF URL: $pdf_url"

    # 提取 arXiv ID 和文件夹名称
    local arxiv_id=""
    local folder_name=""
    local pdf_download_url=""
    local pdf_filename=""

    if [[ "$pdf_url" == *"arxiv.org/abs/"* ]]; then
        # 提取 arXiv ID
        arxiv_id=$(echo "$pdf_url" | grep -oP '(?<=arxiv.org/abs/)[0-9.]+')
        pdf_download_url="https://arxiv.org/pdf/${arxiv_id}.pdf"
        pdf_filename="${arxiv_id}.pdf"

        print_info "检测到 arXiv 链接"
        print_info "arXiv ID: $arxiv_id"

        # 自动提取文件夹名称
        folder_name=$(extract_folder_name "$arxiv_id")

    elif [[ "$pdf_url" == *"arxiv.org/pdf/"* ]]; then
        # 直接 PDF 链接
        arxiv_id=$(echo "$pdf_url" | grep -oP '(?<=arxiv.org/pdf/)[0-9.]+')
        pdf_download_url="$pdf_url"
        pdf_filename="${arxiv_id}.pdf"

        print_info "检测到 arXiv PDF 链接"
        print_info "arXiv ID: $arxiv_id"

        # 自动提取文件夹名称
        folder_name=$(extract_folder_name "$arxiv_id")

    elif [[ "$pdf_url" == *".pdf" ]]; then
        # 通用 PDF URL
        pdf_download_url="$pdf_url"
        pdf_filename=$(basename "$pdf_url")
        folder_name="paper-$(date +%s)"

        print_warning "非 arXiv 链接，使用时间戳作为文件夹名称"

    else
        print_error "不支持的 URL 格式: $pdf_url"
        return 1
    fi

    # 创建目录结构
    local target_dir="$task_dir/$folder_name"
    print_info "目标目录: $target_dir"

    if [ -d "$target_dir" ]; then
        print_warning "目录已存在，添加序号后缀"
        local counter=2
        while [ -d "${target_dir}-${counter}" ]; do
            counter=$((counter + 1))
        done
        target_dir="${target_dir}-${counter}"
        folder_name="${folder_name}-${counter}"
    fi

    mkdir -p "$target_dir/download_ref"
    mkdir -p "$target_dir/analysis"
    mkdir -p "$target_dir/.claude"

    print_success "目录创建完成"

    # 下载 PDF
    print_info "下载 PDF..."
    cd "$target_dir/download_ref"

    if curl -L -f -o "$pdf_filename" "$pdf_download_url" 2>/dev/null; then
        print_success "PDF 下载完成: $pdf_filename"
    else
        print_error "PDF 下载失败"
        cd "$PROJECT_DIR"
        return 1
    fi

    cd "$PROJECT_DIR"

    # 提取论文详细信息
    local title=""
    if command -v pdftotext &> /dev/null; then
        title=$(pdftotext -f 1 -l 1 "$target_dir/download_ref/$pdf_filename" - 2>/dev/null | head -5 | grep -v "^$" | head -1 || echo "")
        if [ -n "$title" ]; then
            print_info "论文完整标题: $title"
        fi
    fi

    # 生成分析指导文件
    cat > "$target_dir/.claude/SKILL.md" << EOF
# $folder_name - 执行指导

## 任务说明

1. 已下载论文到 \`download_ref/$pdf_filename\`
2. 使用 Claude 分析论文，生成 \`analysis/after_read_paper.md\`
3. 绘制架构图，生成 \`analysis/analyse.html\`

## 论文信息

- PDF URL: $pdf_url
- arXiv ID: ${arxiv_id:-N/A}
- 文件名: $pdf_filename
- 下载时间: $(date '+%Y-%m-%d %H:%M:%S')

## 执行步骤

### 1. 分析论文

请 Claude 深度阅读 \`download_ref/$pdf_filename\` 并生成阅读笔记：

**分析重点：**
- 核心贡献和创新点
- 模型架构（encoder、decoder、维度参数）
- 多模态融合机制（如适用）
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
- [x] \`download_ref/$pdf_filename\` 存在
- [ ] \`analysis/after_read_paper.md\` 内容完整
- [ ] \`analysis/analyse.html\` 可在浏览器打开
EOF

    print_success "分析指导已生成"
    print_success "论文 [$index/$total] 处理完成: $folder_name"

    # 返回目录信息
    echo "$target_dir"
}

# 主函数
main() {
    if [ $# -lt 2 ]; then
        print_error "参数不足"
        echo ""
        echo "使用方法: bash scripts/run_task_auto_batch.sh <task_dir> <pdf_url1> [pdf_url2] [pdf_url3] ..."
        echo ""
        echo "参数说明:"
        echo "  task_dir    : 目标任务目录（task_1_vla/task_2_encoder/task_3_train_process）"
        echo "  pdf_url1... : 一个或多个 PDF 链接（arXiv 或直接 PDF URL）"
        echo ""
        echo "示例:"
        echo "  bash scripts/run_task_auto_batch.sh task_1_vla \\"
        echo "    https://arxiv.org/abs/2312.14238 \\"
        echo "    https://arxiv.org/abs/2401.12345"
        exit 1
    fi

    TASK_DIR="$1"
    shift  # 移除第一个参数，剩下的都是 PDF URLs

    PDF_URLS=("$@")
    TOTAL=${#PDF_URLS[@]}

    print_header ""
    print_header "=========================================="
    print_header "  批量论文分析"
    print_header "=========================================="
    echo ""
    print_info "任务目录: $TASK_DIR"
    print_info "论文数量: $TOTAL"
    echo ""

    # 切换到项目目录
    cd "$PROJECT_DIR"

    # 验证任务目录
    if [ ! -d "$TASK_DIR" ]; then
        print_error "任务目录不存在: $TASK_DIR"
        exit 1
    fi

    # 处理所有 PDF
    local success_count=0
    local failed_count=0
    local success_dirs=()

    for i in "${!PDF_URLS[@]}"; do
        local index=$((i + 1))
        local pdf_url="${PDF_URLS[$i]}"

        if target_dir=$(process_single_pdf "$pdf_url" "$TASK_DIR" "$index" "$TOTAL"); then
            success_count=$((success_count + 1))
            success_dirs+=("$target_dir")
        else
            failed_count=$((failed_count + 1))
        fi

        # 添加延迟避免请求过快
        if [ $index -lt $TOTAL ]; then
            sleep 1
        fi
    done

    # 汇总结果
    print_header ""
    print_header "=========================================="
    print_header "  批量处理完成"
    print_header "=========================================="
    echo ""
    print_success "成功: $success_count 篇"

    if [ $failed_count -gt 0 ]; then
        print_error "失败: $failed_count 篇"
    fi

    echo ""
    print_info "成功处理的论文："
    for dir in "${success_dirs[@]}"; do
        echo "  - $dir"
    done

    echo ""
    print_info "下一步操作："
    echo "  1. 查看下载的 PDF"
    echo "  2. 让 Claude 批量分析所有论文"
    echo "  3. 生成阅读笔记和架构图"
}

main "$@"
