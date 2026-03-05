#!/usr/bin/env python3
"""
针对性修复单个 Mermaid 块
原则：只修复指定的图，不改动其他正常的图
"""

import sys
import re
import os

# 危险命令的替换规则
LATEX_REPLACEMENTS = {
    r'\\mathcal\{([^}]+)\}': r'\1',      # \mathcal{D} → D
    r'\\mathbb\{([^}]+)\}': r'\1',        # \mathbb{I} → I
    r'\\mathbf\{([^}]+)\}': r'\1',        # \mathbf{q} → q
    r'\\hat\{([^}]+)\}': r'\1̂',          # \hat{p} → p̂ (用Unicode)
    r'\\tilde\{([^}]+)\}': r'\1̃',        # \tilde{x} → x̃
    r'\\bar\{([^}]+)\}': r'\1̄',          # \bar{x} → x̄
    r'\\text\{([^}]+)\}': r'\1',
    r'\\oplus': '+',                       # ⊕ → +
    r'\\ominus': '-',                      # ⊖ → -
    r'\\otimes': '×',
    r'\\odot': '·',
    r'\\bigcup': '∪',
    r'\\bigcap': '∩',
    r'\\circ': '∘',
    r'\\cdot': '·',
}

def fix_latex_in_text(text):
    """替换危险的 LaTeX 命令"""
    # 先应用预定义的替换
    for pattern, replacement in LATEX_REPLACEMENTS.items():
        text = re.sub(pattern, replacement, text)

    # 移除公式中所有剩余的花括号（下标上标）
    # $V_{sim}$ → $V_sim$
    # $a^{B}$ → $a^B$
    text = re.sub(r'\$([^$]*)\{([^}]+)\}([^$]*)\$', r'$\1\2\3$', text)
    # 递归处理嵌套花括号（最多3层）
    for _ in range(3):
        text = re.sub(r'\$([^$]*)\{([^}]+)\}([^$]*)\$', r'$\1\2\3$', text)

    return text

def fix_specific_block(html_content, block_index):
    """只修复指定索引的 Mermaid 块（支持两种格式）"""

    # 格式1: <div class="diagram-title">
    pattern1 = r'(<div class="diagram-title">[^<]+</div>\s*<div class="mermaid">\s*)(.*?)(\s*</div>)'
    blocks1 = list(re.finditer(pattern1, html_content, re.DOTALL))

    # 格式2: <h2>
    pattern2 = r'(<h2>[^<]+</h2>\s*<div class="mermaid">\s*)(.*?)(\s*</div>)'
    blocks2 = list(re.finditer(pattern2, html_content, re.DOTALL))

    # 使用找到的格式
    blocks = blocks1 if blocks1 else blocks2

    if block_index < 1 or block_index > len(blocks):
        print(f"❌ 块索引 {block_index} 超出范围 (1-{len(blocks)})")
        return html_content, False

    # 获取要修复的块
    target_block = blocks[block_index - 1]
    original_code = target_block.group(2)

    # 修复这个块的代码
    fixed_code = fix_latex_in_text(original_code)

    if fixed_code == original_code:
        return html_content, False

    # 只替换这个块
    new_block = target_block.group(1) + fixed_code + target_block.group(3)
    html_content = html_content.replace(target_block.group(0), new_block)

    return html_content, True

def main(html_file, block_index):
    """
    修复指定的 Mermaid 块

    Args:
        html_file: HTML 文件路径
        block_index: 要修复的块索引（从1开始）
    """
    if not os.path.exists(html_file):
        print(f"❌ 文件不存在: {html_file}")
        return 1

    print(f"针对性修复: {html_file}")
    print(f"只修复图 {block_index}\n")
    print("=" * 60)

    # 备份
    backup_file = html_file + f'.backup_before_fix_{block_index}'
    with open(html_file, 'r') as f:
        content = f.read()
    with open(backup_file, 'w') as f:
        f.write(content)
    print(f"✅ 已备份到: {backup_file}")

    # 执行修复
    fixed_content, modified = fix_specific_block(content, block_index)

    if modified:
        # 保存
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(fixed_content)

        print(f"✅ 图 {block_index} 已修复")
        print("\n下一步: 验证修复结果")
        print(f"  python3 scripts/validate_single_mermaid.py {html_file} {block_index}")
        return 0
    else:
        print(f"⏭️  图 {block_index} 无需修复")
        return 0

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("用法: python3 fix_single_mermaid.py <html_file> <block_index>")
        print("示例: python3 fix_single_mermaid.py analyse.html 2")
        sys.exit(1)

    html_file = sys.argv[1]
    block_index = int(sys.argv[2])

    sys.exit(main(html_file, block_index))
