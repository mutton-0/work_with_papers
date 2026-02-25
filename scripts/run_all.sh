#!/bin/bash
# 执行所有任务的主脚本
# 使用方法: bash scripts/run_all.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK_DIR="$(dirname "$SCRIPT_DIR")"
LOG_DIR="$WORK_DIR/logs"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_FILE="$LOG_DIR/run_all_${TIMESTAMP}.log"

# 创建日志目录
mkdir -p "$LOG_DIR"

# 日志函数
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "======================================"
log "开始执行完整工作流"
log "======================================"

cd "$WORK_DIR"

# Task 1: VLA模型追踪
log ""
log "[Task 1] VLA模型追踪"
log "--------------------------------------"
cd "$WORK_DIR/task_1_vla"

if [ -f "scripts/fetch_leaderboard.py" ]; then
    log "执行: 获取VLA排行榜..."
    python3 scripts/fetch_leaderboard.py 2>&1 | tee -a "$LOG_FILE" || log "警告: fetch_leaderboard.py 执行失败"
else
    log "跳过: scripts/fetch_leaderboard.py 不存在"
fi

if [ -f "scripts/process_all_vlas.sh" ]; then
    log "执行: 处理VLA数据..."
    bash scripts/process_all_vlas.sh 2>&1 | tee -a "$LOG_FILE" || log "警告: process_all_vlas.sh 执行失败"
else
    log "跳过: scripts/process_all_vlas.sh 不存在"
fi

# Task 2: Encoder追踪
log ""
log "[Task 2] Encoder架构追踪"
log "--------------------------------------"
cd "$WORK_DIR/task_2_encoder"

if [ -f "scripts/track_updates.py" ]; then
    log "执行: 追踪Encoder更新..."
    python3 scripts/track_updates.py 2>&1 | tee -a "$LOG_FILE" || log "警告: track_updates.py 执行失败"
else
    log "提示: scripts/track_updates.py 待实现"
fi

# Task 3: 训练流程追踪
log ""
log "[Task 3] 训练流程追踪"
log "--------------------------------------"
cd "$WORK_DIR/task_3_train_process"

if [ -f "scripts/update_training.py" ]; then
    log "执行: 更新训练技术..."
    python3 scripts/update_training.py 2>&1 | tee -a "$LOG_FILE" || log "警告: update_training.py 执行失败"
else
    log "提示: scripts/update_training.py 待实现"
fi

# 生成进展报告
log ""
log "生成进展报告"
log "--------------------------------------"
cd "$WORK_DIR"

if [ -f "scripts/generate_report.py" ]; then
    log "执行: 生成报告..."
    python3 scripts/generate_report.py --output progress_report.md 2>&1 | tee -a "$LOG_FILE" || log "警告: generate_report.py 执行失败"
else
    log "提示: scripts/generate_report.py 待实现"
fi

# 完成
log ""
log "======================================"
log "工作流执行完成"
log "======================================"
log "日志保存在: $LOG_FILE"
log ""
log "下一步:"
log "  1. 查看日志: cat $LOG_FILE"
log "  2. 检查状态: python3 scripts/check_status.py"
log "  3. 查看报告: cat progress_report.md"
