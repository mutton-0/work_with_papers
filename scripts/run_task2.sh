#!/bin/bash

# Task 2: Encoder架构追踪执行脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "========================================"
echo "  Task 2: Encoder架构追踪"
echo "========================================"
echo ""

cd "$PROJECT_DIR/task_2_encoder"

# 步骤1: 检查依赖
echo "[1/3] 检查依赖..."
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    exit 1
fi

# 步骤2: 更新Encoder信息
if [ -f "scripts/update_encoders.sh" ]; then
    echo "[2/3] 更新Encoder架构信息..."
    bash scripts/update_encoders.sh
else
    echo "[2/3] 请手动更新Encoder信息"
    echo "提示: 查看 $PROJECT_DIR/task_2_encoder/README.md"
fi

# 步骤3: 更新状态
echo "[3/3] 更新任务状态..."
date "+%Y-%m-%d %H:%M:%S" > last_update.txt

echo ""
echo "========================================"
echo "  Task 2 执行完成!"
echo "========================================"
echo "查看结果:"
echo "  - Encoders: $PROJECT_DIR/task_2_encoder/encoders/"
echo "  - 对比表: $PROJECT_DIR/task_2_encoder/encoder_comparison.md"
echo "  - README: $PROJECT_DIR/task_2_encoder/README.md"
