#!/usr/bin/env python3
"""
upload_workflow.py
飞书上传完整工作流程 - 一键完成

功能：
1. 读取上传队列
2. 自动提取PDF的Figure
3. 自动转换为HTML（图片嵌入）
4. 打开浏览器准备复制粘贴
5. 等待用户提供飞书链接
6. 记录上传日志
7. 发送飞书通知

使用：
    python3 upload_workflow.py
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime


def load_queue():
    """读取上传队列"""
    queue_file = ".feishu_upload_queue.json"

    if not os.path.exists(queue_file):
        print("📭 上传队列为空")
        return []

    with open(queue_file, 'r', encoding='utf-8') as f:
        queue = json.load(f)

    pending = [t for t in queue if t.get('status') == 'pending']
    return pending


def find_pdf_for_analysis(md_file_path):
    """根据MD文件路径查找对应的PDF"""
    md_path = Path(md_file_path)

    # MD文件通常在：task_dir/Paper/analysis/Paper.md
    # PDF通常在：task_dir/Paper/download_ref/*.pdf

    paper_dir = md_path.parent.parent
    pdf_dir = paper_dir / "download_ref"

    if pdf_dir.exists():
        pdfs = list(pdf_dir.glob("*.pdf"))
        if pdfs:
            return str(pdfs[0])

    return None


def extract_figures(pdf_path, output_dir):
    """提取Figure"""
    print(f"\n🖼️  提取关键Figure...")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 调用extract_key_figures.py
    cmd = [
        "python3",
        "scripts/extract_key_figures.py",
        pdf_path,
        output_dir,
        "200",
        "15"
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        # 统计提取的Figure数量
        figures = list(output_path.glob("figure*.png"))
        print(f"✅ 提取成功：{len(figures)} 个Figure")
        return True
    else:
        print(f"⚠️  提取失败或无Figure")
        return False


def convert_to_html(md_file_path):
    """转换为HTML"""
    print(f"\n📝 转换为HTML...")

    md_path = Path(md_file_path)
    html_path = md_path.parent / f"{md_path.stem}_feishu.html"

    # 调用md_to_feishu_html.py
    cmd = [
        "python3",
        "scripts/md_to_feishu_html.py",
        str(md_path),
        str(html_path)
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        print(f"✅ HTML已生成：{html_path.name}")
        print(f"   浏览器已自动打开")
        return str(html_path)
    else:
        print(f"❌ 转换失败")
        print(result.stderr)
        return None


def process_single_file(task):
    """处理单个上传任务"""
    file_path = task['file_path']
    doc_name = task['doc_name']

    print(f"\n{'='*60}")
    print(f"📄 处理: {doc_name}")
    print(f"{'='*60}")

    # 检查文件是否存在
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return None

    # 查找对应的PDF
    pdf_path = find_pdf_for_analysis(file_path)

    if pdf_path:
        # 提取Figure
        figures_dir = str(Path(file_path).parent / "figures")
        extract_figures(pdf_path, figures_dir)
    else:
        print("⚠️  未找到PDF文件，跳过Figure提取")

    # 转换为HTML
    html_path = convert_to_html(file_path)

    if not html_path:
        return None

    print(f"\n{'='*60}")
    print(f"📤 请复制粘贴到飞书")
    print(f"{'='*60}")
    print(f"")
    print(f"浏览器操作：")
    print(f"  1. 按 Cmd+A (全选)")
    print(f"  2. 按 Cmd+C (复制)")
    print(f"")
    print(f"飞书操作：")
    print(f"  3. 创建新文档：{task['doc_path']}/{doc_name}")
    print(f"  4. 按 Cmd+V (粘贴)")
    print(f"  5. 验证图片显示正常")
    print(f"")
    print(f"完成后，请输入飞书文档链接（或输入'skip'跳过）：")

    return {
        'task': task,
        'html_path': html_path,
        'figures_extracted': pdf_path is not None
    }


def update_upload_log(task, feishu_url):
    """更新上传日志"""
    log_file = ".feishu_upload_log.json"

    # 读取现有日志
    logs = []
    if os.path.exists(log_file):
        with open(log_file, 'r', encoding='utf-8') as f:
            try:
                logs = json.load(f)
            except:
                logs = []

    # 添加新记录
    log_entry = {
        "id": len(logs) + 1,
        "file_path": task['file_path'],
        "doc_name": task['doc_name'],
        "doc_path": task['doc_path'],
        "feishu_url": feishu_url,
        "uploaded_at": datetime.now().isoformat(),
        "status": "completed"
    }

    logs.append(log_entry)

    # 保存
    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(logs, f, indent=2, ensure_ascii=False)

    print(f"\n✅ 已记录到上传日志")


def main():
    print(f"\n{'━'*60}")
    print(f"📋 飞书上传工作流程")
    print(f"{'━'*60}\n")

    # 读取队列
    pending_tasks = load_queue()

    if not pending_tasks:
        print("没有待上传的文件")
        print("\n使用以下命令添加文件：")
        print("  python3 scripts/feishu_uploader.py add <file_path>")
        print("  python3 scripts/feishu_uploader.py scan <directory>")
        return

    print(f"找到 {len(pending_tasks)} 个待上传文件\n")

    uploaded_docs = []

    # 处理每个文件
    for i, task in enumerate(pending_tasks):
        print(f"\n{'━'*60}")
        print(f"处理 [{i+1}/{len(pending_tasks)}]")
        print(f"{'━'*60}")

        result = process_single_file(task)

        if result:
            uploaded_docs.append(result)
        else:
            print(f"⚠️  跳过此文件")

    # 汇总
    print(f"\n{'━'*60}")
    print(f"📊 处理完成")
    print(f"{'━'*60}")
    print(f"共处理 {len(uploaded_docs)} 个文档")
    print(f"")
    print(f"请逐个复制粘贴到飞书，完成后运行：")
    print(f"  python3 .claude/skills/upload-feishu/record_links.py")
    print(f"")
    print(f"记录文档链接后，将自动发送飞书通知。")
    print(f"{'━'*60}\n")

    # 保存处理结果（供后续记录链接使用）
    with open('.upload_results.json', 'w', encoding='utf-8') as f:
        json.dump({
            'processed_at': datetime.now().isoformat(),
            'docs': [
                {
                    'doc_name': r['task']['doc_name'],
                    'doc_path': r['task']['doc_path'],
                    'html_path': r['html_path'],
                    'task': r['task']
                }
                for r in uploaded_docs
            ]
        }, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
