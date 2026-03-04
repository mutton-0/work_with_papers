#!/usr/bin/env python3
"""
fix_feishu_md.py
修复飞书MD中的公式和表格问题

问题：
1. 公式中的 < > 被当作HTML标签
2. 表格可能缺少空行

解决：
1. < → \\lt
2. > → \\gt
3. 确保表格前后有空行
"""

import re
import sys


def fix_formulas(content):
    """修复公式中的特殊字符（只处理数学公式，不处理引用块）"""

    # 修复行内公式 $...$（非贪婪匹配）
    def fix_inline(match):
        formula = match.group(1)
        # 只替换下标中的 < 和 >
        formula = re.sub(r'_\{([^}]*)<([^}]*)\}', r'_{\1\\lt \2}', formula)
        formula = re.sub(r'_\{([^}]*)>([^}]*)\}', r'_{\1\\gt \2}', formula)
        return f"${formula}$"

    # 先处理独立公式 $$...$$（避免被行内公式匹配）
    def fix_block(match):
        formula = match.group(1)
        formula = re.sub(r'_\{([^}]*)<([^}]*)\}', r'_{\1\\lt \2}', formula)
        formula = re.sub(r'_\{([^}]*)>([^}]*)\}', r'_{\1\\gt \2}', formula)
        return f"$${formula}$$"

    # 先处理独立公式（双$）
    content = re.sub(r'\$\$([^$]+)\$\$', fix_block, content, flags=re.DOTALL)

    # 再处理行内公式（单$）
    content = re.sub(r'(?<!\$)\$(?!\$)([^$]+)\$(?!\$)', fix_inline, content)

    return content


def fix_tables(content):
    """确保表格前后有空行"""
    lines = content.split('\n')
    fixed_lines = []

    i = 0
    while i < len(lines):
        line = lines[i]

        # 检测表格开始（| xxx | xxx |）
        if line.strip().startswith('|') and '|' in line[1:]:
            # 确保表格前有空行
            if fixed_lines and fixed_lines[-1].strip():
                fixed_lines.append('')

            # 添加表格内容
            while i < len(lines) and lines[i].strip().startswith('|'):
                fixed_lines.append(lines[i])
                i += 1

            # 确保表格后有空行
            if i < len(lines) and lines[i].strip():
                fixed_lines.append('')

            continue

        fixed_lines.append(line)
        i += 1

    return '\n'.join(fixed_lines)


def main():
    if len(sys.argv) < 2:
        print("使用方式: python3 fix_feishu_md.py <input_md> [output_md]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else input_file

    # 读取
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    print(f"修复 {input_file}...")

    # 修复公式
    original_formulas = len(re.findall(r'\$[^$]+\$', content))
    content = fix_formulas(content)
    print(f"  ✅ 修复 {original_formulas} 个公式")

    # 修复表格
    tables = len(re.findall(r'^\|[^|]+\|', content, re.MULTILINE))
    content = fix_tables(content)
    print(f"  ✅ 优化 {tables} 个表格")

    # 保存
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"✅ 已保存到 {output_file}")
    print(f"   总行数: {len(content.splitlines())}")


if __name__ == "__main__":
    main()
