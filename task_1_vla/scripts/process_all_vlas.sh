#!/bin/bash
# 批量处理所有VLA的论文下载和分析
#
# 使用方法:
#   bash scripts/process_all_vlas.sh

set -e  # 遇到错误立即退出

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK_DIR="$(dirname "$SCRIPT_DIR")"

echo "======================================"
echo "批量处理 Top 5 VLA"
echo "======================================"
echo

cd "$TASK_DIR"

# 检查 status.json 是否存在
if [ ! -f "status.json" ]; then
    echo "错误: status.json 不存在"
    echo "请先运行: python scripts/fetch_leaderboard.py"
    exit 1
fi

# 获取所有VLA目录
VLA_DIRS=($(ls -d No*_*/ 2>/dev/null || true))

if [ ${#VLA_DIRS[@]} -eq 0 ]; then
    echo "错误: 没有找到VLA目录"
    echo "请先运行: python scripts/fetch_leaderboard.py"
    exit 1
fi

echo "找到 ${#VLA_DIRS[@]} 个VLA目录"
echo

# 遍历处理每个VLA
PROCESSED=0
FAILED=0

for vla_dir in "${VLA_DIRS[@]}"; do
    vla_name="${vla_dir%/}"  # 移除末尾的 /

    echo "======================================"
    echo "处理: $vla_name"
    echo "======================================"

    cd "$vla_dir"

    # 检查 .claude/SKILL.md 是否存在
    if [ ! -f ".claude/SKILL.md" ]; then
        echo "警告: .claude/SKILL.md 不存在，跳过"
        cd ..
        continue
    fi

    # 显示执行指导
    echo
    echo "执行指导 (.claude/SKILL.md):"
    echo "----------------------------------------"
    cat .claude/SKILL.md
    echo "----------------------------------------"
    echo

    # 提示用户手动操作
    # 注意: 实际的论文下载和分析需要AI助手执行
    # 这里只是一个框架脚本

    echo "请按照上述指导执行以下操作:"
    echo "  1. 搜索并下载论文到 download_ref/"
    echo "  2. 使用 read skill 生成 analysis/after_read_paper.md"
    echo "  3. 使用 draw skill 生成 analysis/analyse.html"
    echo

    # 检查是否已完成
    if [ -f "analysis/after_read_paper.md" ] && [ -f "analysis/analyse.html" ]; then
        echo "✓ 已完成"
        ((PROCESSED++))
    else
        echo "⚠ 待处理"
        echo
        echo "自动化建议:"
        echo "  cd $TASK_DIR/$vla_dir"
        echo "  # 然后让Claude Code执行 .claude/SKILL.md 的指导"
        ((FAILED++))
    fi

    cd "$TASK_DIR"
    echo
done

# 总结
echo "======================================"
echo "处理完成"
echo "======================================"
echo "已完成: $PROCESSED"
echo "待处理: $FAILED"
echo "总计: ${#VLA_DIRS[@]}"
echo

if [ $FAILED -gt 0 ]; then
    echo "提示: 对于待处理的VLA，请使用Claude Code执行对应的 .claude/SKILL.md"
fi
