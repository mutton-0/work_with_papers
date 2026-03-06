#!/usr/bin/env python3
"""
验证 HTML 中的公式是否被误解析为 <em> 标签

常见问题：
- Markdown 将公式中的 _ 误解析为斜体标记
- 例如：$\bar{E}_{\phi}$ → $\bar{E}<em>{\phi}</em>$

用法：
    python3 scripts/validate_formula_in_html.py <html_file>

返回值：
    0 - 无问题
    1 - 发现公式被误解析
"""

import sys
import re
from pathlib import Path


def validate_formula_parsing(html_path):
    """检查 HTML 中是否有公式被误解析"""

    if not Path(html_path).exists():
        print(f"❌ 文件不存在: {html_path}")
        return False

    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 检测公式中的 <em> 标签
    # 正常情况：<em>用于文字斜体，不会出现在 $ 符号附近
    # 异常情况：$...<em>...$ 说明公式被误解析

    # 方法 1: 查找 $ 和 <em> 的距离
    problems = []

    # 查找所有 <em ...> 标签（包括属性）
    em_tags = list(re.finditer(r'<em\s+[^>]*>', content))

    if em_tags:
        print(f"\n⚠️ 发现 {len(em_tags)} 个 <em> 标签（可能是公式误解析）")
        print("\n问题示例（前 5 个）：")

        for i, match in enumerate(em_tags[:5]):
            pos = match.start()
            # 显示前后文（40字符）
            start = max(0, pos - 40)
            end = min(len(content), pos + 80)
            context = content[start:end]

            # 检查是否在 $ $ 之间
            before = content[max(0, pos-100):pos]
            after = content[pos:min(len(content), pos+100)]

            in_formula = '$' in before and '$' in after

            print(f"\n{i+1}. 位置 {pos}:")
            print(f"   {'在公式内 ⚠️' if in_formula else '在正文中 ✅'}")
            print(f"   上下文: ...{context}...")

            if in_formula:
                problems.append(match.group(0))

    # 方法 2: 直接查找 $...<em>...$ 模式
    formula_with_em = re.findall(r'\$[^$]*<em[^>]*>[^$]*\$', content)

    if formula_with_em:
        print(f"\n❌ 确认发现公式误解析：{len(formula_with_em)} 个公式包含 <em> 标签")
        print("\n示例：")
        for i, formula in enumerate(formula_with_em[:3]):
            print(f"{i+1}. {formula[:100]}...")

    # 总结
    print("\n" + "="*60)
    if problems:
        print(f"❌ 验证失败：发现 {len(problems)} 处公式被误解析")
        print("\n解决方法：")
        print("  1. 确认是否使用了 md_to_feishu_html_v3.py")
        print("  2. 删除当前 HTML 文件")
        print("  3. 重新生成：")
        print(f"     python3 scripts/md_to_feishu_html_v3.py <name>.md {Path(html_path).name}")
        return False
    else:
        print("✅ 验证通过：公式无误解析")
        return True


def main():
    if len(sys.argv) < 2:
        print("用法: python3 validate_formula_in_html.py <html_file>")
        print("\n检查 HTML 中的公式是否被误解析为 <em> 标签")
        sys.exit(1)

    html_file = sys.argv[1]
    success = validate_formula_parsing(html_file)

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
