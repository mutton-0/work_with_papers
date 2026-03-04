#!/usr/bin/env python3
"""
record_links.py
记录飞书文档链接并发送通知

使用：
    python3 record_links.py
"""

import os
import json
from datetime import datetime


def main():
    # 读取处理结果
    if not os.path.exists('.upload_results.json'):
        print("❌ 未找到上传结果文件")
        print("请先运行：python3 .claude/skills/upload-feishu/upload_workflow.py")
        return

    with open('.upload_results.json', 'r', encoding='utf-8') as f:
        results = json.load(f)

    docs = results['docs']

    if not docs:
        print("📭 没有需要记录的文档")
        return

    print(f"\n{'='*60}")
    print(f"📝 记录飞书文档链接")
    print(f"{'='*60}\n")

    uploaded_docs = []

    for i, doc in enumerate(docs):
        print(f"[{i+1}/{len(docs)}] {doc['doc_name']}")
        print(f"   路径: {doc['doc_path']}/{doc['doc_name']}")

        url = input(f"   请输入飞书链接（或输入'skip'跳过）: ").strip()

        if url and url.lower() != 'skip':
            # 更新上传日志
            log_file = ".feishu_upload_log.json"
            logs = []

            if os.path.exists(log_file):
                with open(log_file, 'r', encoding='utf-8') as f:
                    try:
                        logs = json.load(f)
                    except:
                        logs = []

            log_entry = {
                "id": len(logs) + 1,
                "file_path": doc['task']['file_path'],
                "doc_name": doc['doc_name'],
                "doc_path": doc['doc_path'],
                "feishu_url": url,
                "uploaded_at": datetime.now().isoformat(),
                "status": "completed"
            }

            logs.append(log_entry)

            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=2, ensure_ascii=False)

            uploaded_docs.append({
                'doc_name': doc['doc_name'],
                'feishu_url': url
            })

            print(f"   ✅ 已记录\n")
        else:
            print(f"   ⏭️  跳过\n")

    # 汇总
    print(f"{'='*60}")
    print(f"✅ 完成！共记录 {len(uploaded_docs)} 个文档")
    print(f"{'='*60}\n")

    # 准备发送飞书通知
    if uploaded_docs:
        print("准备发送飞书通知...")
        print("请使用Claude Code调用飞书MCP发送通知")
        print("")
        print("文档列表：")
        for doc in uploaded_docs:
            print(f"  - {doc['doc_name']}: {doc['feishu_url']}")

        # 保存通知数据
        with open('.notification_data.json', 'w', encoding='utf-8') as f:
            json.dump({
                'uploaded_at': datetime.now().isoformat(),
                'docs': uploaded_docs
            }, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
