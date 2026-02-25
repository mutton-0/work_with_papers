#!/bin/bash

# 交互式任务选择脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "========================================"
echo "  VLA/Encoder 追踪系统 - 任务选择"
echo "========================================"
echo ""
echo "请选择要执行的任务:"
echo ""
echo "  1) Task 1: VLA模型追踪"
echo "  2) Task 2: Encoder架构追踪"
echo "  3) Task 3: 训练流程追踪"
echo "  4) 执行所有任务"
echo "  5) 退出"
echo ""
read -p "请输入选项 (1-5): " choice

case $choice in
    1)
        echo ""
        echo "执行 Task 1: VLA模型追踪..."
        bash "$SCRIPT_DIR/run_task1.sh"
        ;;
    2)
        echo ""
        echo "执行 Task 2: Encoder架构追踪..."
        bash "$SCRIPT_DIR/run_task2.sh"
        ;;
    3)
        echo ""
        echo "执行 Task 3: 训练流程追踪..."
        bash "$SCRIPT_DIR/run_task3.sh"
        ;;
    4)
        echo ""
        echo "执行所有任务..."
        if [ -f "$SCRIPT_DIR/run_all.sh" ]; then
            bash "$SCRIPT_DIR/run_all.sh"
        else
            echo "并行执行所有任务..."
            bash "$SCRIPT_DIR/run_task1.sh" &
            PID1=$!
            bash "$SCRIPT_DIR/run_task2.sh" &
            PID2=$!
            bash "$SCRIPT_DIR/run_task3.sh" &
            PID3=$!

            wait $PID1
            wait $PID2
            wait $PID3

            echo ""
            echo "所有任务执行完成!"
        fi
        ;;
    5)
        echo "退出."
        exit 0
        ;;
    *)
        echo "无效选项: $choice"
        exit 1
        ;;
esac

echo ""
echo "========================================"
echo "任务执行完成!"
echo "========================================"
