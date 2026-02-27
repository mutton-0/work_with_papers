#!/usr/bin/env python3
"""
修复 Mermaid 图表中的 Unicode 箭头语法错误

问题：在 Mermaid 语法中使用了 Unicode 箭头符号 `→`，导致语法错误
解决：将 `-.→` 替换为 `-.->` (虚线箭头)
      将 `-->→` 或其他箭头组合替换为正确的 ASCII 箭头
"""

import os
import re
from pathlib import Path

def fix_mermaid_arrows(filepath):
    """修复单个文件中的 Mermaid 箭头语法"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        original_content = content

        # 修复模式 1: -.→ 替换为 -.->
        content = content.replace('-.→', '.->')

        # 修复模式 2: -->→ 替换为 -->
        content = content.replace('-->→', '-->')

        # 修复模式 3: → 单独作为箭头 (在 Mermaid 图表中)
        # 这个需要更谨慎，只在特定上下文中替换
        # 例如: Node1 → Node2 应该替换为 Node1 --> Node2
        # 但文本中的 → 不应该替换

        # 检测是否在 mermaid 块中
        in_mermaid = False
        lines = content.split('\n')
        fixed_lines = []

        for line in lines:
            # 检测 mermaid 块开始/结束
            if '<div class="mermaid">' in line or 'class="mermaid"' in line:
                in_mermaid = True
            elif '</div>' in line and in_mermaid:
                in_mermaid = False

            # 如果在 mermaid 块中，修复箭头
            if in_mermaid:
                # 替换各种箭头模式
                # Pattern: A → B 应该变成 A --> B
                line = re.sub(r'(\w+)\s*→\s*(\w+)', r'\1 --> \2', line)
                # Pattern: A -.→ B (已经在上面处理了)
                # Pattern: A -->→ B (已经在上面处理了)

            fixed_lines.append(line)

        content = '\n'.join(fixed_lines)

        # 如果内容有变化，写回文件
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False

    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return False

def main():
    """扫描并修复所有 HTML 文件"""
    root_dir = Path('.')
    fixed_count = 0
    total_checked = 0

    print("🔍 正在扫描 HTML 文件...")

    for filepath in root_dir.rglob('*.html'):
        if 'node_modules' in str(filepath) or '.git' in str(filepath):
            continue

        total_checked += 1

        # 检查文件是否包含问题
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            if '-.→' in content or ('→' in content and 'graph ' in content):
                print(f"🔧 修复: {filepath}")
                if fix_mermaid_arrows(filepath):
                    fixed_count += 1
                else:
                    print(f"   ⚠️  文件未改变（可能已修复或无需修复）")
        except:
            pass

    print(f"\n✅ 扫描完成！")
    print(f"   总共检查: {total_checked} 个文件")
    print(f"   已修复: {fixed_count} 个文件")

if __name__ == '__main__':
    main()
