#!/usr/bin/env python3
"""
检查所有任务的执行状态

使用方法:
    python scripts/check_status.py
"""

import json
from pathlib import Path
from datetime import datetime

WORK_DIR = Path(__file__).parent.parent
TASKS = ['task_1_vla', 'task_2_encoder', 'task_3_train_process']


def load_status(task_dir):
    """加载任务的status.json"""
    status_file = WORK_DIR / task_dir / 'status.json'
    if status_file.exists():
        with open(status_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def check_task_completion(task_dir):
    """检查任务完成情况"""
    task_path = WORK_DIR / task_dir

    # 检查关键文件是否存在
    checks = {}

    if task_dir == 'task_1_vla':
        # 检查VLA目录和分析文件
        vla_dirs = list(task_path.glob('No*_*/'))
        checks['vla_dirs'] = len(vla_dirs)
        checks['completed'] = 0
        for vla_dir in vla_dirs:
            if (vla_dir / 'analysis' / 'after_read_paper.md').exists() and \
               (vla_dir / 'analysis' / 'analyse.html').exists():
                checks['completed'] += 1

    elif task_dir == 'task_2_encoder':
        # 检查encoder目录
        encoder_dirs = list((task_path / 'encoders').glob('*/*')) if (task_path / 'encoders').exists() else []
        checks['encoder_dirs'] = len(encoder_dirs)
        checks['has_comparison'] = (task_path / 'encoder_comparison.md').exists()

    elif task_dir == 'task_3_train_process':
        # 检查技术文档和最佳实践
        checks['has_best_practices'] = (task_path / 'best_practices.md').exists()
        checks['technique_docs'] = len(list((task_path / 'techniques').glob('*.md'))) if (task_path / 'techniques').exists() else 0

    return checks


def format_time(iso_time):
    """格式化ISO时间"""
    try:
        dt = datetime.fromisoformat(iso_time)
        return dt.strftime('%Y-%m-%d %H:%M')
    except:
        return iso_time


def main():
    print("=" * 60)
    print("任务执行状态")
    print("=" * 60)
    print()

    for task_name in TASKS:
        # 任务标题
        task_display = {
            'task_1_vla': 'Task 1: VLA模型追踪',
            'task_2_encoder': 'Task 2: Encoder架构追踪',
            'task_3_train_process': 'Task 3: 训练流程追踪'
        }[task_name]

        print(f"[{task_display}]")
        print("-" * 60)

        # 加载状态
        status = load_status(task_name)
        if status:
            last_update = status.get('last_update') or status.get('last_check', '未知')
            print(f"  最后更新: {format_time(last_update)}")
        else:
            print(f"  状态: 未初始化 (status.json不存在)")

        # 检查完成情况
        checks = check_task_completion(task_name)

        if task_name == 'task_1_vla':
            total = checks['vla_dirs']
            completed = checks['completed']
            if total > 0:
                status_icon = "✓" if completed == total else "⚠"
                print(f"  {status_icon} VLA处理: {completed}/{total}")
            else:
                print(f"  ⚠ 待初始化: 请运行 python task_1_vla/scripts/fetch_leaderboard.py")

        elif task_name == 'task_2_encoder':
            total = checks['encoder_dirs']
            has_comparison = checks['has_comparison']
            print(f"  Encoder数量: {total}")
            print(f"  对比表: {'✓' if has_comparison else '✗'}")

        elif task_name == 'task_3_train_process':
            has_bp = checks['has_best_practices']
            tech_count = checks['technique_docs']
            print(f"  最佳实践: {'✓' if has_bp else '✗'}")
            print(f"  技术文档: {tech_count}篇")

        print()

    print("=" * 60)
    print("建议:")
    print("  - 运行 bash scripts/run_all.sh 执行完整更新")
    print("  - 查看各任务的 README.md 了解详细信息")
    print("  - 检查 logs/ 目录查看执行日志")
    print("=" * 60)


if __name__ == '__main__':
    main()
