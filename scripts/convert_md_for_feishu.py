#!/usr/bin/env python3
"""
convert_md_for_feishu.py
转换MD为飞书兼容格式：空alt text + 图片说明在下一行

使用：
    python3 convert_md_for_feishu.py <input.md> <output.md>
"""

import re
import sys
from pathlib import Path


def convert_image_references(md_content):
    """
    转换图片引用为飞书兼容格式

    ![Figure 1: 描述](figures/figure1.png)
    →
    ![](images/figure1.png)

    *图1：描述*
    """

    # 替换Figure引用
    def replace_figure(match):
        alt_text = match.group(1)
        image_path = match.group(2)

        # 提取Figure编号
        fig_match = re.search(r'Figure\s*(\d+)[:\s]*(.+)', alt_text, re.IGNORECASE)
        if fig_match:
            fig_num = fig_match.group(1)
            description = fig_match.group(2).strip()

            # 转换路径
            new_path = re.sub(r'figures/figure(\d+)', r'images/figure\1', image_path)

            # 空alt text + 下一行说明
            return f"![]({new_path})\n\n*图{fig_num}：{description}*"

        # 默认替换
        return f"![]({image_path.replace('figures/', 'images/')})"

    # 替换Table引用
    def replace_table(match):
        alt_text = match.group(1)
        image_path = match.group(2)

        table_match = re.search(r'Table\s*(\d+)[:\s]*(.+)', alt_text, re.IGNORECASE)
        if table_match:
            table_num = table_match.group(1)
            description = table_match.group(2).strip()
            new_path = re.sub(r'figures/table(\d+)', r'images/table\1', image_path)
            return f"![]({new_path})\n\n*表{table_num}：{description}*"

        return f"![]({image_path.replace('figures/', 'images/')})"

    # 执行替换
    content = re.sub(r'!\[([^\]]*Figure[^\]]*)\]\(([^)]+)\)', replace_figure, md_content)
    content = re.sub(r'!\[([^\]]*Table[^\]]*)\]\(([^)]+)\)', replace_table, content)

    return content


def main():
    if len(sys.argv) < 3:
        print("使用方式: python3 convert_md_for_feishu.py <input.md> <output.md>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    if not Path(input_file).exists():
        print(f"❌ 文件不存在: {input_file}")
        sys.exit(1)

    # 读取
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 转换
    converted = convert_image_references(content)

    # 保存
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(converted)

    print(f"✅ 已转换: {output_file}")


if __name__ == "__main__":
    main()
