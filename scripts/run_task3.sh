#!/bin/bash

# Task 3: 训练流程追踪执行脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "========================================"
echo "  Task 3: 训练流程追踪"
echo "========================================"
echo ""

cd "$PROJECT_DIR/task_3_train_process"

# 步骤1: 检查依赖
echo "[1/3] 检查依赖..."
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    exit 1
fi

# 步骤2: 更新训练技术信息
if [ -f "scripts/update_training.sh" ]; then
    echo "[2/3] 更新训练流程信息..."
    bash scripts/update_training.sh
else
    echo "[2/3] 请手动更新训练流程信息"
    echo "提示: 查看 $PROJECT_DIR/task_3_train_process/README.md"
fi

# 步骤3: 更新状态
echo "[3/3] 更新任务状态..."
date "+%Y-%m-%d %H:%M:%S" > last_update.txt

echo ""
echo "========================================"
echo "  Task 3 执行完成!"
echo "========================================"
echo "查看结果:"
echo "  - Papers: $PROJECT_DIR/task_3_train_process/papers/"
echo "  - 最佳实践: $PROJECT_DIR/task_3_train_process/best_practices.md"
echo "  - README: $PROJECT_DIR/task_3_train_process/README.md"
