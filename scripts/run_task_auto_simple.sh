#!/bin/bash
# Task Auto Simple: 简化参数格式的论文批量处理
# 使用方法: bash scripts/run_task_auto_simple.sh -link {url1,url2,url3} -dir <task_dir>

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# 打印函数
print_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_header() { echo -e "${CYAN}$1${NC}"; }

# 从 PDF URL 提取文件名并清理
extract_folder_name_from_url() {
    local url="$1"
    local folder_name=""

    # 如果是 arXiv 链接
    if [[ "$url" == *"arxiv.org"* ]]; then
        # 提取 arXiv ID (兼容 macOS)
        local arxiv_id=$(echo "$url" | sed -E 's/.*([0-9]{4}\.[0-9]{4,5}).*/\1/' | head -1)
        if [ -n "$arxiv_id" ] && [[ "$arxiv_id" =~ ^[0-9]{4}\.[0-9]{4,5}$ ]]; then
            folder_name="arxiv-${arxiv_id}"
        fi
    fi

    # 如果不是 arXiv 或提取失败，尝试从 URL 路径提取文件名
    if [ -z "$folder_name" ]; then
        # 提取最后一部分路径
        folder_name=$(basename "$url" .pdf)
        # 清理文件名：去除特殊字符，转小写
        folder_name=$(echo "$folder_name" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9._-]/-/g' | sed 's/--*/-/g' | sed 's/^-//;s/-$//')
    fi

    # 限制长度为 50 字符，从前面截断
    if [ ${#folder_name} -gt 50 ]; then
        folder_name="${folder_name:0:50}"
    fi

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

    # 提取文件夹名称
    local folder_name=$(extract_folder_name_from_url "$pdf_url")
    print_info "文件夹名称: $folder_name"

    # 提取下载 URL 和文件名
    local pdf_download_url=""
    local pdf_filename=""

    if [[ "$pdf_url" == *"arxiv.org/abs/"* ]]; then
        local arxiv_id=$(echo "$pdf_url" | sed -E 's|.*arxiv.org/abs/([0-9.]+).*|\1|')
        pdf_download_url="https://arxiv.org/pdf/${arxiv_id}.pdf"
        pdf_filename="${arxiv_id}.pdf"
    elif [[ "$pdf_url" == *"arxiv.org/pdf/"* ]]; then
        pdf_download_url="$pdf_url"
        local arxiv_id=$(echo "$pdf_url" | sed -E 's/.*([0-9]{4}\.[0-9]{4,5}).*/\1/')
        pdf_filename="${arxiv_id}.pdf"
    elif [[ "$pdf_url" == *".pdf" ]]; then
        pdf_download_url="$pdf_url"
        pdf_filename=$(basename "$pdf_url")
    else
        print_error "不支持的 URL 格式: $pdf_url"
        return 1
    fi

    # 创建目录
    local target_dir="$task_dir/$folder_name"

    # 检查重复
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

    print_success "目录创建完成: $target_dir"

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

    # 生成 SKILL.md
    cat > "$target_dir/.claude/SKILL.md" << EOF
# $folder_name - 执行指导

## 任务说明

1. 已下载论文到 \`download_ref/$pdf_filename\`
2. 使用 Claude 分析论文，生成 \`analysis/after_read_paper.md\`
3. 绘制架构图，生成 \`analysis/analyse.html\`

## 论文信息

- PDF URL: $pdf_url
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

    print_success "论文 [$index/$total] 处理完成: $folder_name"
    echo "$target_dir"
}

# 显示帮助
show_help() {
    cat << EOF
简化参数格式的论文批量处理

用法: bash scripts/run_task_auto_simple.sh -link {url1,url2,url3} -dir <task_dir> [-comp|-only-comp|-comp-deep-only] [-upload]

参数:
  -link            PDF 链接列表，用逗号分隔，可以用花括号括起来
  -dir             目标任务目录（task_1_vla/task_2_encoder/task_3_train_process）
  -comp            可选。先逐个深度分析，再生成横向对比（compare.md + compare.html）
  -only-comp       可选。只下载文献，快速对比，不逐个分析（compare.md + compare.html）
  -comp-deep-only  可选。只下载文献，深度对比，不逐个分析（deep_comp.md + deep_comp.html）⭐
  -upload          可选。自动上传生成的 md/html 文件到飞书云文档⭐

示例:
  bash scripts/run_task_auto_simple.sh \\
    -link https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324 \\
    -dir task_1_vla

  bash scripts/run_task_auto_simple.sh \\
    -link {https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324} \\
    -dir task_1_vla

  # 带比较分析
  bash scripts/run_task_auto_simple.sh \\
    -link {https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324} \\
    -dir task_1_vla \\
    -comp

文件夹命名规则:
  - arXiv 链接 → arxiv-<arxiv-id>
  - 其他链接 → 从 URL 提取文件名
  - 自动限制长度为 50 字符
  - 重复时自动添加序号后缀

EOF
}

# 解析参数
parse_args() {
    TASK_DIR=""
    PDF_URLS=()
    ENABLE_COMPARE=false
    ONLY_COMPARE=false
    COMP_DEEP_ONLY=false
    ENABLE_UPLOAD=false

    while [[ $# -gt 0 ]]; do
        case $1 in
            -link)
                shift
                local links="$1"
                # 移除花括号（如果有）
                links="${links#\{}"
                links="${links%\}}"
                # 分割链接（支持逗号和空格分隔）
                IFS=',' read -ra URLS <<< "$links"
                for url in "${URLS[@]}"; do
                    # 去除前后空格
                    url=$(echo "$url" | xargs)
                    if [ -n "$url" ]; then
                        PDF_URLS+=("$url")
                    fi
                done
                shift
                ;;
            -dir)
                TASK_DIR="$2"
                shift 2
                ;;
            -comp)
                ENABLE_COMPARE=true
                shift
                ;;
            -only-comp)
                ONLY_COMPARE=true
                shift
                ;;
            -comp-deep-only)
                COMP_DEEP_ONLY=true
                shift
                ;;
            -upload)
                ENABLE_UPLOAD=true
                shift
                ;;
            -h|--help)
                show_help
                exit 0
                ;;
            *)
                print_error "未知参数: $1"
                show_help
                exit 1
                ;;
        esac
    done

    # 验证参数
    if [ -z "$TASK_DIR" ]; then
        print_error "缺少 -dir 参数"
        show_help
        exit 1
    fi

    if [ ${#PDF_URLS[@]} -eq 0 ]; then
        print_error "缺少 -link 参数或链接为空"
        show_help
        exit 1
    fi
}

# 主函数
main() {
    if [ $# -eq 0 ]; then
        show_help
        exit 0
    fi

    # 解析参数
    parse_args "$@"

    local total=${#PDF_URLS[@]}

    print_header ""
    print_header "=========================================="
    print_header "  简化参数格式批量处理"
    print_header "=========================================="
    echo ""
    print_info "任务目录: $TASK_DIR"
    print_info "论文数量: $total"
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

        if target_dir=$(process_single_pdf "$pdf_url" "$TASK_DIR" "$index" "$total"); then
            success_count=$((success_count + 1))
            success_dirs+=("$target_dir")
        else
            failed_count=$((failed_count + 1))
        fi

        # 延迟避免请求过快
        if [ $index -lt $total ]; then
            sleep 1
        fi
    done

    # 汇总结果
    print_header ""
    print_header "=========================================="
    print_header "  处理完成"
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

    # 如果启用深度对比模式
    if [ "$COMP_DEEP_ONLY" = true ] && [ $success_count -gt 1 ]; then
        echo ""
        print_header "=========================================="
        print_header "  深度对比分析模式 (COMP-DEEP-ONLY)"
        print_header "=========================================="
        echo ""
        print_info "已启用 -comp-deep-only 参数，将生成详细深度对比（不逐个分析）"
        print_info "已下载的论文目录："
        for dir in "${success_dirs[@]}"; do
            echo "  - $dir"
        done
        echo ""
        print_info "输出文件："
        echo "  - $TASK_DIR/deep_comp.md (深度对比文档) ⭐"
        echo "  - $TASK_DIR/deep_comp.html (深度对比流程图) ⭐"
        echo ""
        print_info "提示：让 Claude 完整阅读所有 PDF 并生成详细深度对比分析"

        # 输出标记，方便 Claude 识别
        echo ""
        echo "COMP_DEEP_ONLY_MODE=true"
        echo "COMPARE_DIRS=${success_dirs[*]}"
        echo "COMPARE_OUTPUT_DIR=$TASK_DIR"

    # 如果启用仅比较模式（快速）
    elif [ "$ONLY_COMPARE" = true ] && [ $success_count -gt 1 ]; then
        echo ""
        print_header "=========================================="
        print_header "  快速对比分析模式 (ONLY-COMP)"
        print_header "=========================================="
        echo ""
        print_info "已启用 -only-comp 参数，将直接生成快速对比（不逐个深度分析）"
        print_info "已下载的论文目录："
        for dir in "${success_dirs[@]}"; do
            echo "  - $dir"
        done
        echo ""
        print_info "输出文件："
        echo "  - $TASK_DIR/compare.md (快速对比文档)"
        echo "  - $TASK_DIR/compare.html (对比流程图)"
        echo ""
        print_info "提示：让 Claude 快速读取 PDF 并生成对比分析"

        # 输出标记，方便 Claude 识别
        echo ""
        echo "ONLY_COMPARE_MODE=true"
        echo "COMPARE_DIRS=${success_dirs[*]}"
        echo "COMPARE_OUTPUT_DIR=$TASK_DIR"

    # 如果启用完整比较分析（先逐个分析再比较）
    elif [ "$ENABLE_COMPARE" = true ] && [ $success_count -gt 1 ]; then
        echo ""
        print_header "=========================================="
        print_header "  横向比较分析模式 (COMP)"
        print_header "=========================================="
        echo ""
        print_info "已启用 -comp 参数，需要生成横向比较分析"
        print_info "成功分析的论文目录："
        for dir in "${success_dirs[@]}"; do
            echo "  - $dir"
        done
        echo ""
        print_info "输出文件："
        echo "  - $TASK_DIR/compare.md (横向对比文档)"
        echo "  - $TASK_DIR/compare.html (对比流程图，可选)"
        echo ""
        print_info "提示：让 Claude 读取以上目录中的 after_read_paper.md 并生成比较分析"

        # 输出标记，方便 Claude 识别
        echo ""
        echo "COMPARE_MODE=true"
        echo "COMPARE_DIRS=${success_dirs[*]}"
        echo "COMPARE_OUTPUT_DIR=$TASK_DIR"
    elif [ "$ENABLE_COMPARE" = true ] || [ "$ONLY_COMPARE" = true ] || [ "$COMP_DEEP_ONLY" = true ]; then
        print_warning "比较分析需要至少 2 篇论文，当前仅有 $success_count 篇"
    fi

    # 如果启用飞书上传
    if [ "$ENABLE_UPLOAD" = true ] && [ $success_count -gt 0 ]; then
        echo ""
        print_header "=========================================="
        print_header "  飞书云文档上传"
        print_header "=========================================="
        echo ""
        print_info "已启用 -upload 参数，将扫描并上传生成的文件"
        print_info "扫描目录: $TASK_DIR"
        echo ""

        # 检查 Python 脚本是否存在
        if [ -f "$SCRIPT_DIR/feishu_uploader.py" ]; then
            print_info "正在扫描文件并添加到上传队列..."
            python3 "$SCRIPT_DIR/feishu_uploader.py" scan "$TASK_DIR"

            echo ""
            print_success "文件已添加到上传队列"
            print_info "队列文件: .feishu_upload_queue.json"
            echo ""
            print_info "下一步操作："
            echo "  1. 查看队列: python3 scripts/feishu_uploader.py show"
            echo "  2. 通知 Claude Code 处理上传队列"
            echo "  3. Claude 将使用飞书 MCP 工具逐个上传文件"
            echo ""

            # 输出标记，方便 Claude 识别
            echo "UPLOAD_MODE=true"
            echo "UPLOAD_QUEUE_FILE=.feishu_upload_queue.json"
        else
            print_error "找不到上传脚本: $SCRIPT_DIR/feishu_uploader.py"
            print_info "请确保 scripts/feishu_uploader.py 文件存在"
        fi
    fi
}

main "$@"
