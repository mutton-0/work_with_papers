#!/bin/bash
# Task Comp: 技术关键词对比分析
# 使用方法: bash scripts/run_task_comp.sh -keywords "{keyword1,keyword2,keyword3}" -dir <output_dir>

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

# 显示帮助
show_help() {
    cat << EOF
技术关键词对比分析

用法: bash scripts/run_task_comp.sh -keywords "{keyword1,keyword2,keyword3}" -dir <output_dir>

参数:
  -keywords        技术关键词列表，用逗号分隔，用花括号括起来
  -dir             输出目录名称

示例:
  bash scripts/run_task_comp.sh \\
    -keywords "{Triplane,pixel-shuffle,flex}" \\
    -dir token_deal_compress

  bash scripts/run_task_comp.sh \\
    -keywords "{LoRA,QLoRA,Adapter,Prefix-tuning}" \\
    -dir finetuning_methods

关键词要求:
  - 数量: 2-8个
  - 格式: 用逗号分隔
  - 可以包含空格、连字符、下划线
  - 建议使用技术术语或模型名称

输出结构:
  <output_dir>/
  ├── search_results/       # 搜索结果
  ├── methods/              # 方法描述
  └── comparison.md         # 对比分析

EOF
}

# 解析参数
parse_args() {
    OUTPUT_DIR=""
    KEYWORDS=()

    while [[ $# -gt 0 ]]; do
        case $1 in
            -keywords)
                shift
                local keywords_str="$1"
                # 移除花括号（如果有）
                keywords_str="${keywords_str#\{}"
                keywords_str="${keywords_str%\}}"
                # 分割关键词（支持逗号分隔）
                IFS=',' read -ra KEYS <<< "$keywords_str"
                for key in "${KEYS[@]}"; do
                    # 去除前后空格
                    key=$(echo "$key" | xargs)
                    if [ -n "$key" ]; then
                        KEYWORDS+=("$key")
                    fi
                done
                shift
                ;;
            -dir)
                OUTPUT_DIR="$2"
                shift 2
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
    if [ -z "$OUTPUT_DIR" ]; then
        print_error "缺少 -dir 参数"
        show_help
        exit 1
    fi

    if [ ${#KEYWORDS[@]} -eq 0 ]; then
        print_error "缺少 -keywords 参数或关键词为空"
        show_help
        exit 1
    fi

    if [ ${#KEYWORDS[@]} -lt 2 ]; then
        print_error "至少需要 2 个关键词进行对比"
        exit 1
    fi

    if [ ${#KEYWORDS[@]} -gt 8 ]; then
        print_error "关键词数量不能超过 8 个"
        exit 1
    fi
}

# 创建目录结构
create_directory_structure() {
    local output_dir="$1"

    print_info "创建目录结构..."

    # 检查目录是否已存在
    if [ -d "$output_dir" ]; then
        print_warning "目录已存在: $output_dir"
        # 添加时间戳后缀
        local timestamp=$(date '+%Y%m%d_%H%M%S')
        output_dir="${output_dir}_${timestamp}"
        print_info "使用新目录名: $output_dir"
        OUTPUT_DIR="$output_dir"
    fi

    mkdir -p "$output_dir/search_results"
    mkdir -p "$output_dir/methods"
    mkdir -p "$output_dir/.claude"

    print_success "目录创建完成: $output_dir"
}

# 生成 SKILL.md
generate_skill_md() {
    local output_dir="$1"
    shift
    local keywords=("$@")

    local keywords_list=$(printf ", %s" "${keywords[@]}")
    keywords_list=${keywords_list:2}

    cat > "$output_dir/.claude/SKILL.md" << EOF
# 技术关键词对比分析 - 执行指导

## 任务说明

对以下关键词进行深度对比分析：
- **关键词列表**: $keywords_list
- **输出目录**: $output_dir
- **创建时间**: $(date '+%Y-%m-%d %H:%M:%S')

## 执行步骤

### 1. 联网搜索（为每个关键词）

对每个关键词执行以下搜索：

**搜索策略**：
EOF

    for keyword in "${keywords[@]}"; do
        cat >> "$output_dir/.claude/SKILL.md" << EOF

#### ${keyword}
- \`${keyword} paper arxiv 2024 2025 2026\`
- \`${keyword} vision transformer architecture\`
- \`${keyword} VLA embodied AI\`
- \`${keyword} encoder implementation\`
- \`${keyword} neural network technique\`
- \`${keyword} GitHub repository\`
EOF
    done

    cat >> "$output_dir/.claude/SKILL.md" << EOF

**保存搜索结果**：
- 每个关键词的搜索结果保存到 \`search_results/{keyword}_search.md\`
- 包含：论文链接、博客链接、代码仓库、官方文档

### 2. 知识库搜索（本地）

在现有知识库中搜索关键词：

**使用 Grep 工具搜索**：
EOF

    for keyword in "${keywords[@]}"; do
        cat >> "$output_dir/.claude/SKILL.md" << EOF

#### ${keyword}
\`\`\`bash
# 在 task_1_vla 中搜索
Grep pattern="${keyword}" path="task_1_vla" output_mode="files_with_matches"

# 在 task_2_encoder 中搜索
Grep pattern="${keyword}" path="task_2_encoder" output_mode="files_with_matches"

# 在 task_3_train_process 中搜索
Grep pattern="${keyword}" path="task_3_train_process" output_mode="files_with_matches"
\`\`\`
EOF
    done

    cat >> "$output_dir/.claude/SKILL.md" << EOF

### 3. 生成方法描述（为每个关键词）

为每个关键词生成 \`methods/{keyword}_method.md\`

**文档结构**：
1. 技术概述
2. 技术原理
3. 技术演进
4. 实际应用
5. 实现细节
6. 优势与局限
7. 相关资源
8. 知识库关联

**撰写要求**：
- ✅ 全部中文撰写（核心术语保留英文）
- ✅ 技术参数准确
- ✅ 引用来源明确
- ✅ 包含实际案例
- ✅ 不使用 emoji 表情符号
- ✅ 公式用 \\\$ 包裹且内部无空格

### 4. 生成对比分析文档

生成 \`comparison.md\` - 横向对比分析

**对比维度**（12个部分）：
1. 技术概览对比
2. 核心原理对比
3. 架构设计对比
4. 性能表现对比
5. 实现难度对比
6. 应用场景对比
7. 优势劣势分析
8. 技术演进趋势
9. 选型决策建议
10. 实践建议
11. 相关论文和资源
12. 知识库关联分析

**对比要求**：
- ✅ 使用表格进行结构化对比
- ✅ 客观公正，不偏袒任何技术
- ✅ 基于实际数据和论文
- ✅ 提供明确的选型建议
- ✅ 充分整合知识库资源

## 质量标准

### 搜索质量
- 优先搜索学术论文（arXiv、顶会）
- 验证信息来源的可靠性
- 优先最新技术信息（2024-2026）
- 交叉验证多个来源

### 方法描述质量
- 技术定义准确清晰
- 提供具体的算法/架构描述
- 包含数学原理（如适用）
- 列举代表性论文和应用
- 分析优势和局限性

### 对比分析质量
- 对比维度一致
- 使用相同的评测标准
- 避免主观臆断
- 基于实际数据和论文
- 提供可操作的建议

## 知识库整合

### 充分利用已有资源

**task_1_vla**:
- 检查各关键词在 VLA 模型中的应用
- 引用相关 VLA 论文的分析
- 链接到具体的分析文档

**task_2_encoder**:
- 检查各关键词在 Encoder 中的使用
- 引用相关 Encoder 论文的分析
- 对比不同 Encoder 的实现方式

**task_3_train_process**:
- 检查各关键词在训练中的应用
- 引用训练优化的相关技术
- 提供训练配置建议

**docs/references.yaml**:
- 查找相关的参考资源
- 链接到官方文档和仓库
- 推荐进一步学习的资料

### 创建交叉引用

在对比文档的第 12 章"知识库关联分析"中：
- 列出使用该技术的 VLA 模型
- 列出使用该技术的 Encoder
- 列出相关的训练方法
- 提供双向链接

## 检查清单

完成后应该有：
- [ ] \`search_results/{keyword}_search.md\` 所有关键词都有
- [ ] \`methods/{keyword}_method.md\` 所有关键词都有
- [ ] \`comparison.md\` 内容完整，12个部分都有
- [ ] \`README.md\` 提供清晰的导航
- [ ] 所有内容使用中文撰写
- [ ] 所有链接有效
- [ ] 充分引用知识库资源

## 关键词列表

EOF

    for i in "${!keywords[@]}"; do
        local index=$((i + 1))
        echo "$index. ${keywords[$i]}" >> "$output_dir/.claude/SKILL.md"
    done

    cat >> "$output_dir/.claude/SKILL.md" << EOF

---
生成时间: $(date '+%Y-%m-%d %H:%M:%S')
EOF

    print_success "SKILL.md 生成完成"
}

# 主函数
main() {
    if [ $# -eq 0 ]; then
        show_help
        exit 0
    fi

    # 解析参数
    parse_args "$@"

    local total=${#KEYWORDS[@]}

    print_header ""
    print_header "=========================================="
    print_header "  技术关键词对比分析"
    print_header "=========================================="
    echo ""
    print_info "输出目录: $OUTPUT_DIR"
    print_info "关键词数量: $total"
    echo ""
    print_info "关键词列表:"
    for i in "${!KEYWORDS[@]}"; do
        local index=$((i + 1))
        echo "  $index. ${KEYWORDS[$i]}"
    done
    echo ""

    # 切换到项目目录
    cd "$PROJECT_DIR"

    # 创建目录结构
    create_directory_structure "$OUTPUT_DIR"

    # 生成 SKILL.md
    generate_skill_md "$OUTPUT_DIR" "${KEYWORDS[@]}"

    # 生成 README.md（初步版本）
    print_info "生成 README.md..."
    cat > "$OUTPUT_DIR/README.md" << EOF
# 技术关键词对比分析

> 生成时间: $(date '+%Y-%m-%d %H:%M:%S')
> 对比关键词: $(printf ", %s" "${KEYWORDS[@]}" | cut -c3-)
> 关键词数量: $total

## 快速导航

### 方法描述
EOF

    for keyword in "${KEYWORDS[@]}"; do
        echo "- [$keyword 方法描述](methods/${keyword}_method.md)" >> "$OUTPUT_DIR/README.md"
    done

    cat >> "$OUTPUT_DIR/README.md" << EOF

### 对比分析
- [横向对比分析](comparison.md) ⭐

### 搜索结果
EOF

    for keyword in "${KEYWORDS[@]}"; do
        echo "- [$keyword 搜索结果](search_results/${keyword}_search.md)" >> "$OUTPUT_DIR/README.md"
    done

    cat >> "$OUTPUT_DIR/README.md" << EOF

## 任务状态

- [x] 目录结构创建完成
- [ ] 联网搜索完成
- [ ] 知识库搜索完成
- [ ] 方法描述生成完成（${total}个MD文件）
- [ ] 对比分析文档生成完成（comparison.md）
- [ ] 交互式可视化生成完成（comparison.html）⭐

## 下一步操作

让 Claude 执行以下步骤：

### 1. 联网搜索每个关键词

为每个关键词执行联网搜索，搜索策略：
- 学术论文（arXiv、顶会）
- GitHub 代码仓库
- 技术博客和教程
- 官方文档

保存搜索结果到 \`search_results/{keyword}_search.md\`

### 2. 本地知识库搜索

使用 Grep 工具在以下目录搜索关键词：
- task_1_vla/
- task_2_encoder/
- task_3_train_process/
- docs/references.yaml

记录相关的分析文档和资源

### 3. 生成方法描述

为每个关键词生成详细的方法描述文档：
\`methods/{keyword}_method.md\`

**包含 8 个部分**：
1. 技术概述
2. 技术原理
3. 技术演进
4. 实际应用
5. 实现细节
6. 优势与局限
7. 相关资源
8. 知识库关联

### 4. 生成对比分析文档和 HTML

生成横向对比分析：
- \`comparison.md\` - 详细文字分析（12章节）
- \`comparison.html\` - 交互式可视化（8个图表）⭐

**comparison.md 包含 12 个部分**：
1. 技术概览对比
2. 核心原理对比
3. 架构设计对比
4. 性能表现对比
5. 实现难度对比
6. 应用场景对比
7. 优势劣势分析
8. 技术演进趋势
9. 选型决策建议
10. 实践建议
11. 相关论文和资源
12. 知识库关联分析

## 质量要求

- ✅ 全部中文撰写（核心术语保留英文）
- ✅ 客观公正，不偏袒任何技术
- ✅ 所有结论基于实际数据或论文
- ✅ 使用表格和列表组织对比信息
- ✅ 提供明确的选型建议
- ✅ 充分利用知识库资源
- ✅ 不使用 emoji 表情符号
- ✅ 公式用 \$ 包裹且内部无空格
- ✅ HTML 包含 8 个可视化元素（流程图+图表）
- ✅ HTML 所有标签和说明使用中文

## 关键词列表

EOF

    for i in "${!KEYWORDS[@]}"; do
        local index=$((i + 1))
        echo "$index. ${KEYWORDS[$i]}" >> "$OUTPUT_DIR/README.md"
    done

    print_success "README.md 生成完成"

    # 输出提示信息
    print_header ""
    print_header "=========================================="
    print_header "  准备工作完成"
    print_header "=========================================="
    echo ""
    print_success "目录结构和引导文档已创建"
    echo ""
    print_info "下一步操作："
    echo "  1. 让 Claude 执行联网搜索（WebSearch）"
    echo "  2. 让 Claude 执行知识库搜索（Grep）"
    echo "  3. 让 Claude 生成方法描述文档"
    echo "  4. 让 Claude 生成对比分析文档"
    echo ""
    print_info "输出目录: $OUTPUT_DIR"
    echo ""

    # 输出标记，方便 Claude 识别
    echo "TASK_COMP_MODE=true"
    echo "KEYWORDS=${KEYWORDS[*]}"
    echo "OUTPUT_DIR=$OUTPUT_DIR"
    echo "TOTAL_KEYWORDS=$total"
}

main "$@"
