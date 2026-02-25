#!/bin/bash
# 前沿VLA/Encoder追踪系统 - 主执行脚本
# 使用方法: ./run.sh [command]
# 或在 Claude Code 中: 让 Claude 执行 "run task1" 等命令

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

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

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 显示帮助信息
show_help() {
    cat << EOF
前沿VLA/Encoder追踪系统 - 主执行脚本

用法: ./run.sh [命令]

可用命令:
  task1, t1, vla        运行 Task 1: VLA模型追踪
  task2, t2, encoder    运行 Task 2: Encoder架构追踪
  task3, t3, train      运行 Task 3: 训练流程追踪
  all, a                运行所有任务
  status, s             查看任务状态
  interactive, i        交互式选择任务
  help, h, -h, --help   显示此帮助信息

示例:
  ./run.sh task1        # 运行 VLA 追踪
  ./run.sh all          # 运行所有任务
  ./run.sh status       # 查看状态

在 Claude Code 中使用:
  "run task1"           # 让 Claude 运行 Task 1
  "run all tasks"       # 让 Claude 运行所有任务
  "check status"        # 让 Claude 检查状态
EOF
}

# 执行 Task 1
run_task1() {
    print_info "执行 Task 1: VLA模型追踪..."
    bash scripts/run_task1.sh
    print_success "Task 1 完成!"
}

# 执行 Task 2
run_task2() {
    print_info "执行 Task 2: Encoder架构追踪..."
    bash scripts/run_task2.sh
    print_success "Task 2 完成!"
}

# 执行 Task 3
run_task3() {
    print_info "执行 Task 3: 训练流程追踪..."
    bash scripts/run_task3.sh
    print_success "Task 3 完成!"
}

# 执行所有任务
run_all() {
    print_info "执行所有任务..."
    bash scripts/run_all.sh
    print_success "所有任务完成!"
}

# 查看状态
check_status() {
    if [ -f "scripts/check_status.py" ]; then
        python3 scripts/check_status.py
    else
        print_warning "scripts/check_status.py 不存在"
        print_info "显示基本状态信息..."
        echo ""
        echo "=== 任务状态 ==="
        for task_dir in task_1_vla task_2_encoder task_3_train_process; do
            if [ -f "$task_dir/last_update.txt" ]; then
                last_update=$(cat "$task_dir/last_update.txt")
                print_info "$task_dir: 最后更新 $last_update"
            else
                print_warning "$task_dir: 未运行"
            fi
        done
    fi
}

# 交互式运行
run_interactive() {
    if [ -f "scripts/interactive_run.sh" ]; then
        bash scripts/interactive_run.sh
    else
        print_error "scripts/interactive_run.sh 不存在"
        exit 1
    fi
}

# 主逻辑
main() {
    if [ $# -eq 0 ]; then
        show_help
        exit 0
    fi

    case "$1" in
        task1|t1|vla)
            run_task1
            ;;
        task2|t2|encoder)
            run_task2
            ;;
        task3|t3|train)
            run_task3
            ;;
        all|a)
            run_all
            ;;
        status|s)
            check_status
            ;;
        interactive|i)
            run_interactive
            ;;
        help|h|-h|--help)
            show_help
            ;;
        *)
            print_error "未知命令: $1"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

main "$@"
