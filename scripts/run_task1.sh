#!/bin/bash

# Task 1: VLA模型追踪执行脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "========================================"
echo "  Task 1: VLA模型追踪"
echo "========================================"
echo ""

cd "$PROJECT_DIR/task_1_vla"

# 步骤1: 检查依赖
echo "[1/4] 检查Python依赖..."
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    exit 1
fi

# 步骤2: 获取排行榜(如果脚本存在)
if [ -f "scripts/fetch_leaderboard.py" ]; then
    echo "[2/4] 获取HuggingFace排行榜..."
    python3 scripts/fetch_leaderboard.py || echo "警告: 排行榜获取失败，继续执行..."
else
    echo "[2/4] 跳过排行榜获取(脚本不存在)"
fi

# 步骤3: 处理所有VLA
if [ -f "scripts/process_all_vlas.sh" ]; then
    echo "[3/4] 处理所有VLA模型..."
    bash scripts/process_all_vlas.sh
else
    echo "[3/4] 手动处理VLA模型..."
    echo "提示: 请使用Claude Code处理各个VLA子目录"
fi

# 步骤4: 更新状态
echo "[4/4] 更新任务状态..."
date "+%Y-%m-%d %H:%M:%S" > last_update.txt

echo ""
echo "========================================"
echo "  Task 1 执行完成!"
echo "========================================"
echo "查看结果:"
echo "  - No1: $PROJECT_DIR/task_1_vla/No1_InternVL3-78B/analysis/"
echo "  - No2: $PROJECT_DIR/task_1_vla/No2_Qwen2-VL-72B/analysis/"
echo "  - README: $PROJECT_DIR/task_1_vla/README.md"
