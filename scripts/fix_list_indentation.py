#!/usr/bin/env python3
"""
修复 Markdown 列表的缩进问题

问题：
- 有序列表（1.）下的无序子列表（-）缩进不足（只有 3 个空格）
- Markdown 标准要求子列表至少 4 个空格缩进
- 导致 HTML 渲染时子列表被识别为父列表的一级项，编号混乱

修复策略：
- 将有序列表下的 3 空格缩进子列表改为 4 空格缩进

用法：
    python3 scripts/fix_list_indentation.py <markdown_file>
"""

import re
import sys
from pathlib import Path


def fix_list_indentation(md_content):
    """修复列表缩进问题

    将有序列表下的 3 空格无序子列表改为 4 空格
    """
    lines = md_content.split('\n')
    fixed_lines = []
    in_ordered_list = False

    for i, line in enumerate(lines):
        # 检测有序列表项（1. 2. 3. 等）
        if re.match(r'^\d+\.\s+', line):
            in_ordered_list = True
            fixed_lines.append(line)
            continue

        # 检测空行（可能结束列表，但也可能在列表中间）
        if line.strip() == '':
            fixed_lines.append(line)
            # 不立即设置 in_ordered_list = False，因为空行可能在列表中间
            continue

        # 检测无缩进的新段落或标题（结束列表）
        if not line.startswith(' ') and line.strip():
            in_ordered_list = False
            fixed_lines.append(line)
            continue

        # 如果在有序列表上下文中，且是 3 空格开头的子项
        if in_ordered_list and line.startswith('   -') and not line.startswith('    '):
            # 修复：3 空格 → 4 空格
            fixed_line = '    ' + line[3:]
            fixed_lines.append(fixed_line)
            print(f"行 {i+1}: 修复缩进 (3→4空格)")
            print(f"  原始: {repr(line[:50])}")
            print(f"  修正: {repr(fixed_line[:50])}")
        else:
            fixed_lines.append(line)

    return '\n'.join(fixed_lines)


def main():
    if len(sys.argv) < 2:
        print("用法: python3 fix_list_indentation.py <markdown_file>")
        print("\n修复 Markdown 列表的缩进问题")
        print("将有序列表下的 3 空格子列表改为 4 空格")
        sys.exit(1)

    md_file = Path(sys.argv[1])

    if not md_file.exists():
        print(f"❌ 文件不存在: {md_file}")
        sys.exit(1)

    print(f"📄 处理文件: {md_file}")
    print("="*60)

    # 读取原文件
    with open(md_file, 'r', encoding='utf-8') as f:
        original_content = f.read()

    # 备份原文件
    backup_file = md_file.with_suffix(md_file.suffix + '.backup_indent')
    with open(backup_file, 'w', encoding='utf-8') as f:
        f.write(original_content)
    print(f"✅ 已备份到: {backup_file}")

    # 修复缩进
    print("\n🔧 修复列表缩进...\n")
    fixed_content = fix_list_indentation(original_content)

    # 保存修复后的文件
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(fixed_content)

    print(f"\n✅ 修复完成: {md_file}")
    print(f"💡 如需恢复，使用备份文件: {backup_file}")

    # 统计修改
    changes = sum(1 for i, (a, b) in enumerate(zip(original_content.split('\n'), fixed_content.split('\n'))) if a != b)
    print(f"📊 共修改 {changes} 行")


if __name__ == '__main__':
    main()
