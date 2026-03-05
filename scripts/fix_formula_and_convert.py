#!/usr/bin/env python3
"""
修复公式格式并转换为 HTML

主要修复：
1. 把单行的 $$...$$ 替换为 $...$ （MathJax 会自动居中显示）
2. 保护公式不被 Markdown 库解析为斜体
"""

import re
import sys
from pathlib import Path

def fix_formulas_in_markdown(md_content):
    """修复公式格式
    
    1. 把单行的 $$...$$ 替换为 $...$
    2. 多行的 $$...$$ 保持不变（用 \n\n 包围）
    """
    
    # 统计
    stats = {
        'single_line_block': 0,
        'multi_line_block': 0,
        'inline': 0
    }
    
    # 1. 处理块级公式 $$...$$
    def replace_block_formula(match):
        formula = match.group(1)
        
        # 检查是否是多行公式
        if '\n' in formula.strip():
            stats['multi_line_block'] += 1
            # 多行公式保持 $$...$$
            return match.group(0)
        else:
            stats['single_line_block'] += 1
            # 单行公式改为 $...$，但在前后加换行使其独立成段
            return f"\n\n${formula}$\n\n"
    
    md_content = re.sub(r'\$\$(.*?)\$\$', replace_block_formula, md_content, flags=re.DOTALL)
    
    # 统计行内公式
    stats['inline'] = len(re.findall(r'(?<!\$)\$(?!\$)[^\$\n]+?\$(?!\$)', md_content))
    
    return md_content, stats


def main():
    if len(sys.argv) < 2:
        print("用法: python3 fix_formula_and_convert.py <input.md> [output.md]")
        sys.exit(1)
    
    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2]) if len(sys.argv) > 2 else input_file.with_stem(f"{input_file.stem}_fixed")
    
    # 读取
    print(f"📄 读取: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # 修复
    print("🔧 修复公式格式...")
    fixed_content, stats = fix_formulas_in_markdown(md_content)
    
    # 统计
    print(f"\n📊 修复统计：")
    print(f"   - 单行块级公式 $$...$$ → $...$: {stats['single_line_block']} 个")
    print(f"   - 多行块级公式（保持 $$...$$）: {stats['multi_line_block']} 个")
    print(f"   - 行内公式（保持 $...$）: {stats['inline']} 个")
    
    # 保存
    print(f"\n💾 保存到: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(fixed_content)
    
    print("✅ 完成！")
    print(f"\n下一步: python3 scripts/md_to_feishu_html_v2.py \"{output_file}\"")


if __name__ == "__main__":
    main()
