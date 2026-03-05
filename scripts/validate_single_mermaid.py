#!/usr/bin/env python3
"""
验证单个 Mermaid 块
检测会导致渲染炸弹的 LaTeX 命令
"""

import sys
import re

# Mermaid 不支持的 LaTeX 命令（会导致渲染炸弹）
DANGEROUS_PATTERNS = {
    r'\\mathcal\{': '\\mathcal (花体)',
    r'\\mathbb\{': '\\mathbb (黑板体)',
    r'\\mathbf\{': '\\mathbf (粗体)',
    r'\\hat\{': '\\hat (帽子)',
    r'\\tilde\{': '\\tilde (波浪)',
    r'\\bar\{': '\\bar (横线)',
    r'\\text\{': '\\text',
    r'\\oplus': '\\oplus (⊕)',
    r'\\ominus': '\\ominus (⊖)',
    r'\\otimes': '\\otimes (⊗)',
    r'\\bigcup': '\\bigcup (⋃)',
    r'\\bigcap': '\\bigcap (⋂)',
    # Unicode数学符号 + 下标/上标
    r'[∪∩⊕⊖⊗∘·]_': 'Unicode符号+下标',
    r'[∪∩⊕⊖⊗∘·]\^': 'Unicode符号+上标',
    # 双箭头（新增）
    r'-->>' : '双箭头 -->> (应为 -->)',
    r'==>>': '双箭头 ==>> (应为 ==>)',
}

def validate_mermaid_block(mermaid_code):
    """验证单个 Mermaid 块，返回问题列表"""
    issues = []

    lines = mermaid_code.split('\n')

    for line_num, line in enumerate(lines, 1):
        # 检查缺少括号的节点（严重错误）
        # 正确: A --> B[文字] 或 A --> B{文字}
        # 错误: A --> B文字（后面直接跟中文或英文单词）
        if '-->' in line:
            # 查找 --> 后面是否直接跟了文字（没有括号）
            # 匹配：--> E人类判断 或 --> G门控
            match = re.search(r'-->\s*([A-Z])(?:\d*)?([\u4e00-\u9fa5])', line)
            if match:
                node_id = match.group(1)
                chinese_char = match.group(2)
                issues.append({
                    'line': line_num,
                    'command': f'节点缺少括号（严重）',
                    'text': line.strip()[:70]
                })
        # 跳过非节点定义行
        if '[' not in line or ']' not in line:
            continue

        # 提取节点定义
        node_matches = re.findall(r'[A-Z]\d*\[([^\]]+)\]', line)

        for node_text in node_matches:
            # 检查危险的 LaTeX 命令
            for pattern, name in DANGEROUS_PATTERNS.items():
                if re.search(pattern, node_text):
                    issues.append({
                        'line': line_num,
                        'command': name,
                        'text': line.strip()[:70]
                    })
                    break  # 找到一个就够了

            # 额外检查：节点中的 $ 公式是否包含花括号
            formulas = re.findall(r'\$([^$]+)\$', node_text)
            for formula in formulas:
                if '{' in formula or '}' in formula:
                    issues.append({
                        'line': line_num,
                        'command': '公式中包含花括号 {}',
                        'text': line.strip()[:70]
                    })
                    break

    return issues

def main(html_file, block_index=None):
    """
    验证 HTML 文件中的 Mermaid 块

    Args:
        html_file: HTML 文件路径
        block_index: 只检查特定的块（从1开始），None表示检查所有
    """
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取所有 Mermaid 块（支持三种格式）
    # 格式1: <div class="diagram-title">标题</div><div class="mermaid">
    pattern1 = r'<div class="diagram-title">([^<]+)</div>\s*<div class="mermaid">\s*(.*?)\s*</div>'
    blocks1 = list(re.finditer(pattern1, content, re.DOTALL))

    # 格式2: <h2>标题</h2><div class="mermaid">
    pattern2 = r'<h2>([^<]+)</h2>\s*<div class="mermaid">\s*(.*?)\s*</div>'
    blocks2 = list(re.finditer(pattern2, content, re.DOTALL))

    # 格式3: 直接 <div class="mermaid">（无标题）
    pattern3 = r'<div class="mermaid">\s*(.*?)\s*</div>'
    blocks3 = list(re.finditer(pattern3, content, re.DOTALL))

    # 使用找到的格式
    if blocks1:
        blocks = blocks1
    elif blocks2:
        blocks = blocks2
    elif blocks3:
        # 为无标题块创建默认标题
        blocks = []
        for i, match in enumerate(blocks3, 1):
            class FakeMatch:
                def __init__(self, title, code):
                    self._title = title
                    self._code = code
                def group(self, n):
                    return self._title if n == 1 else self._code
            blocks.append(FakeMatch(f"图 {i}", match.group(1)))
    else:
        blocks = []

    if not blocks:
        print("❌ 未找到 Mermaid 块")
        return 1

    # 如果指定了块索引，只检查那个块
    if block_index is not None:
        if block_index < 1 or block_index > len(blocks):
            print(f"❌ 块索引 {block_index} 超出范围 (1-{len(blocks)})")
            return 1
        blocks_to_check = [(block_index, blocks[block_index-1])]
    else:
        blocks_to_check = [(i+1, block) for i, block in enumerate(blocks)]

    # 检查
    all_issues = []

    for idx, block_match in blocks_to_check:
        title = block_match.group(1).strip()
        code = block_match.group(2)

        issues = validate_mermaid_block(code)

        if issues:
            print(f"❌ 图 {idx}: {title}")
            print(f"   发现 {len(issues)} 个危险命令:")
            for issue in issues[:5]:  # 最多显示5个
                print(f"   行{issue['line']}: {issue['command']}")
                print(f"      {issue['text']}")
            if len(issues) > 5:
                print(f"   ... 还有 {len(issues)-5} 处")
            print()
            all_issues.append(idx)
        else:
            print(f"✅ 图 {idx}: {title}")

    if all_issues:
        print(f"\n❌ 问题图表: {all_issues}")
        return 1
    else:
        print(f"\n✅ 所有检查的图表安全")
        return 0

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法:")
        print("  检查所有: python3 validate_single_mermaid.py <html_file>")
        print("  检查单个: python3 validate_single_mermaid.py <html_file> <block_index>")
        sys.exit(1)

    html_file = sys.argv[1]
    block_index = int(sys.argv[2]) if len(sys.argv) > 2 else None

    sys.exit(main(html_file, block_index))
