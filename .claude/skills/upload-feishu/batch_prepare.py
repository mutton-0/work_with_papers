#!/usr/bin/env python3
"""
batch_prepare.py
批量准备上传文件：提取Figure + 转换HTML + 打开浏览器

使用：
    python3 batch_prepare.py [--limit N]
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
        return []

    with open(queue_file, 'r', encoding='utf-8') as f:
        queue = json.load(f)

    pending = [t for t in queue if t.get('status') == 'pending']
    return pending


def find_pdf(md_file_path):
    """查找对应的PDF"""
    md_path = Path(md_file_path)
    paper_dir = md_path.parent.parent
    pdf_dir = paper_dir / "download_ref"

    if pdf_dir.exists():
        pdfs = list(pdf_dir.glob("*.pdf"))
        if pdfs:
            return str(pdfs[0])
    return None


def process_file(task, open_browser=True):
    """处理单个文件"""
    file_path = task['file_path']
    doc_name = task['doc_name']

    if not os.path.exists(file_path):
        return None

    print(f"  📄 {doc_name}")

    # 提取Figure
    pdf_path = find_pdf(file_path)
    figure_count = 0

    if pdf_path:
        figures_dir = str(Path(file_path).parent / "figures")
        Path(figures_dir).mkdir(parents=True, exist_ok=True)

        cmd = ["python3", "scripts/extract_key_figures.py", pdf_path, figures_dir, "200", "15"]
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            figures = list(Path(figures_dir).glob("figure*.png"))
            figure_count = len(figures)
            print(f"     ✅ 提取{figure_count}个Figure")

    # 转换HTML
    html_path = Path(file_path).parent / f"{Path(file_path).stem}_feishu.html"
    cmd = ["python3", "scripts/md_to_feishu_html.py", file_path, str(html_path)]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        size_mb = html_path.stat().st_size / (1024 * 1024)
        print(f"     ✅ HTML已生成 ({size_mb:.2f}MB)")

        # 不自动打开浏览器，避免打开太多窗口
        # if open_browser:
        #     subprocess.run(['open', str(html_path)], check=False)

        return {
            'task': task,
            'html_path': str(html_path),
            'figure_count': figure_count,
            'ready': True
        }

    return None


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, help='最多处理N个文件')
    args = parser.parse_args()

    print(f"\n{'━'*60}")
    print(f"📦 批量准备上传文件")
    print(f"{'━'*60}\n")

    pending = load_queue()

    if not pending:
        print("📭 上传队列为空")
        return

    if args.limit:
        pending = pending[:args.limit]

    print(f"找到 {len(pending)} 个待上传文件\n")

    prepared = []

    for i, task in enumerate(pending):
        print(f"[{i+1}/{len(pending)}]", end=" ")
        result = process_file(task, open_browser=False)

        if result:
            prepared.append(result)
        else:
            print(f"     ⚠️  处理失败")

        print()

    # 保存准备结果
    results_file = ".upload_prepared.json"
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump({
            'prepared_at': datetime.now().isoformat(),
            'count': len(prepared),
            'docs': prepared
        }, f, indent=2, ensure_ascii=False)

    print(f"{'━'*60}")
    print(f"✅ 准备完成！共 {len(prepared)} 个文档")
    print(f"{'━'*60}\n")

    # 打开第一个HTML作为示例
    if prepared:
        first_html = prepared[0]['html_path']
        subprocess.run(['open', first_html], check=False)
        print(f"✅ 已打开第一个HTML作为示例")
        print(f"   {first_html}\n")

    print(f"所有HTML文件已生成，准备就绪。")
    print(f"结果已保存到：{results_file}")
    print(f"\n下一步请运行 Claude Code 来收集飞书链接并发送通知。\n")


if __name__ == "__main__":
    main()
