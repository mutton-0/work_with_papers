#!/usr/bin/env python3
"""
飞书文档上传辅助脚本
功能：记录需要上传的文件，生成上传队列，供 Claude Code 处理
"""

import os
import json
import sys
from pathlib import Path
from datetime import datetime

# 上传队列文件
UPLOAD_QUEUE_FILE = ".feishu_upload_queue.json"
UPLOAD_LOG_FILE = ".feishu_upload_log.json"

def add_to_upload_queue(file_path, project_root="work_with_paper"):
    """
    将文件添加到上传队列

    Args:
        file_path: 要上传的文件路径（相对于项目根目录）
        project_root: 项目根目录名称
    """
    # 转换为绝对路径
    abs_path = Path(file_path).resolve()

    if not abs_path.exists():
        print(f"❌ 错误: 文件不存在: {file_path}")
        return False

    # 检查文件类型
    if abs_path.suffix not in ['.md', '.html']:
        print(f"❌ 错误: 仅支持 .md 和 .html 文件，当前: {abs_path.suffix}")
        return False

    # 读取现有队列
    queue = []
    if os.path.exists(UPLOAD_QUEUE_FILE):
        with open(UPLOAD_QUEUE_FILE, 'r', encoding='utf-8') as f:
            queue = json.load(f)

    # 构建文档路径（模拟飞书中的路径结构）
    # 例如: task_1_vla/No1_InternVL3-78B/analysis/InternVL3-78B.md
    # -> work_with_paper/task_1_vla/No1_InternVL3-78B/analysis/InternVL3-78B

    relative_path = abs_path.relative_to(Path.cwd())
    doc_path = f"{project_root}/{relative_path.parent}"
    doc_name = abs_path.stem  # 文件名（不含扩展名）

    # 创建上传任务
    task = {
        "id": len(queue) + 1,
        "file_path": str(relative_path),
        "doc_path": doc_path,
        "doc_name": doc_name,
        "file_type": abs_path.suffix[1:],  # 去掉前面的点
        "status": "pending",
        "added_at": datetime.now().isoformat(),
        "uploaded_at": None,
        "feishu_url": None
    }

    # 检查是否已在队列中
    for item in queue:
        if item["file_path"] == str(relative_path) and item["status"] == "pending":
            print(f"⚠️  文件已在上传队列中: {relative_path}")
            return True

    # 添加到队列
    queue.append(task)

    # 保存队列
    with open(UPLOAD_QUEUE_FILE, 'w', encoding='utf-8') as f:
        json.dump(queue, f, indent=2, ensure_ascii=False)

    print(f"✅ 已添加到上传队列: {relative_path}")
    print(f"   飞书路径: {doc_path}/{doc_name}")
    return True

def scan_and_queue_files(directory, patterns=['*.md', '*.html']):
    """
    扫描目录中的文件并添加到上传队列

    Args:
        directory: 要扫描的目录
        patterns: 文件模式列表
    """
    dir_path = Path(directory)

    if not dir_path.exists():
        print(f"❌ 错误: 目录不存在: {directory}")
        return False

    files_added = 0

    for pattern in patterns:
        for file_path in dir_path.rglob(pattern):
            # 跳过某些目录
            if any(part.startswith('.') for part in file_path.parts):
                continue
            if 'download_ref' in file_path.parts:
                continue

            # 只处理 analysis 目录下的文件
            if 'analysis' in file_path.parts:
                if add_to_upload_queue(file_path):
                    files_added += 1

    print(f"\n📊 扫描完成: 共添加 {files_added} 个文件到上传队列")
    return True

def show_queue():
    """显示上传队列"""
    if not os.path.exists(UPLOAD_QUEUE_FILE):
        print("📭 上传队列为空")
        return

    with open(UPLOAD_QUEUE_FILE, 'r', encoding='utf-8') as f:
        queue = json.load(f)

    if not queue:
        print("📭 上传队列为空")
        return

    print(f"\n📋 上传队列 (共 {len(queue)} 个任务)\n")
    print(f"{'ID':<4} {'状态':<10} {'文件路径':<50} {'飞书路径'}")
    print("-" * 120)

    for task in queue:
        status_icon = {
            "pending": "⏳",
            "uploading": "🔄",
            "completed": "✅",
            "failed": "❌"
        }.get(task["status"], "❓")

        print(f"{task['id']:<4} {status_icon} {task['status']:<8} {task['file_path']:<50} {task['doc_path']}/{task['doc_name']}")

    # 统计信息
    pending = sum(1 for t in queue if t["status"] == "pending")
    completed = sum(1 for t in queue if t["status"] == "completed")
    failed = sum(1 for t in queue if t["status"] == "failed")

    print(f"\n📊 统计: 待上传 {pending} | 已完成 {completed} | 失败 {failed}")

def clear_queue():
    """清空上传队列"""
    if os.path.exists(UPLOAD_QUEUE_FILE):
        os.remove(UPLOAD_QUEUE_FILE)
        print("🗑️  上传队列已清空")
    else:
        print("📭 上传队列本来就是空的")

def main():
    if len(sys.argv) < 2:
        print("使用方式:")
        print("  添加单个文件:   python feishu_uploader.py add <文件路径>")
        print("  扫描目录:       python feishu_uploader.py scan <目录路径>")
        print("  查看队列:       python feishu_uploader.py show")
        print("  清空队列:       python feishu_uploader.py clear")
        print("\n示例:")
        print("  python feishu_uploader.py add task_1_vla/No1_InternVL3-78B/analysis/InternVL3-78B.md")
        print("  python feishu_uploader.py scan task_1_vla")
        sys.exit(1)

    command = sys.argv[1]

    if command == "add":
        if len(sys.argv) < 3:
            print("❌ 错误: 请指定文件路径")
            sys.exit(1)
        add_to_upload_queue(sys.argv[2])

    elif command == "scan":
        if len(sys.argv) < 3:
            print("❌ 错误: 请指定目录路径")
            sys.exit(1)
        scan_and_queue_files(sys.argv[2])

    elif command == "show":
        show_queue()

    elif command == "clear":
        clear_queue()

    else:
        print(f"❌ 错误: 未知命令 '{command}'")
        sys.exit(1)

if __name__ == "__main__":
    main()
