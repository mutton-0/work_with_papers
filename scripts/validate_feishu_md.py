#!/usr/bin/env python3
"""
validate_feishu_md.py
验证飞书MD文件质量，自动检测并修复问题

检查项目：
1. 公式中的特殊字符（< > &）
2. 表格格式（前后空行）
3. 图片引用（只保留figure和table）
4. 内容完整性（行数、章节数）

使用：
    python3 validate_feishu_md.py <md_file> [--fix]
"""

import re
import sys
from pathlib import Path


class FeishuMDValidator:
    def __init__(self, md_file):
        self.md_file = md_file
        self.issues = []
        self.warnings = []

        with open(md_file, 'r', encoding='utf-8') as f:
            self.content = f.read()

    def check_formulas(self):
        """检查公式中的特殊字符"""
        print("🔍 检查公式...")

        # 查找包含 < > 的公式（排除引用块）
        # 只在公式内部查找，不包括行首的 >
        inline_formulas = re.findall(r'\$([^$]+)\$', self.content)
        block_formulas = re.findall(r'\$\$([^$]+)\$\$', self.content, re.DOTALL)

        problem_formulas = []

        for formula in inline_formulas + block_formulas:
            # 检查下标中的 < >（如 _{<t} 或 _{>t}）
            if re.search(r'_\{[^}]*<[^}]*\}', formula) and '\\lt' not in formula:
                problem_formulas.append(('< 在下标中未转义', formula[:50]))
            if re.search(r'_\{[^}]*>[^}]*\}', formula) and '\\gt' not in formula:
                problem_formulas.append(('> 在下标中未转义', formula[:50]))

        if problem_formulas:
            self.issues.append(f"  ❌ 发现 {len(problem_formulas)} 个问题公式")
            for issue, formula in problem_formulas[:3]:
                self.issues.append(f"     - {issue}: {formula}...")
        else:
            print(f"  ✅ 公式检查通过（{len(inline_formulas + block_formulas)}个公式）")

        return len(problem_formulas)

    def check_tables(self):
        """检查表格格式"""
        print("🔍 检查表格...")

        lines = self.content.split('\n')
        table_issues = 0

        for i, line in enumerate(lines):
            if line.strip().startswith('|') and '|' in line[1:]:
                # 检查表格前是否有空行
                if i > 0 and lines[i-1].strip() and not lines[i-1].strip().startswith('|'):
                    table_issues += 1
                    self.warnings.append(f"  ⚠️  第{i+1}行：表格前缺少空行")

        if table_issues == 0:
            tables = len(re.findall(r'^\|', self.content, re.MULTILINE))
            print(f"  ✅ 表格检查通过（{tables}个表格行）")
        else:
            self.issues.append(f"  ❌ 发现 {table_issues} 个表格格式问题")

        return table_issues

    def check_images(self):
        """检查图片引用"""
        print("🔍 检查图片引用...")

        all_images = re.findall(r'!\[([^\]]*)\]\(([^)]+)\)', self.content)

        equation_imgs = [img for img in all_images if 'equation' in img[1].lower()]
        reference_imgs = [img for img in all_images if 'reference' in img[1].lower()]
        figure_imgs = [img for img in all_images if 'figure' in img[1].lower()]
        table_imgs = [img for img in all_images if 'table' in img[1].lower()]

        print(f"  📊 图片统计：")
        print(f"     - Figure: {len(figure_imgs)}")
        print(f"     - Table: {len(table_imgs)}")
        print(f"     - Equation: {len(equation_imgs)}")
        print(f"     - Reference: {len(reference_imgs)}")

        if equation_imgs or reference_imgs:
            self.issues.append(f"  ❌ 应删除equation ({len(equation_imgs)})和reference ({len(reference_imgs)})图片")
        else:
            print(f"  ✅ 图片类型正确（只有Figure和Table）")

        return len(equation_imgs) + len(reference_imgs)

    def check_completeness(self):
        """检查内容完整性"""
        print("🔍 检查内容完整性...")

        lines = self.content.splitlines()
        sections = re.findall(r'^## \d+\.', self.content, re.MULTILINE)

        print(f"  📊 内容统计：")
        print(f"     - 总行数: {len(lines)}")
        print(f"     - 主章节: {len(sections)}")

        if len(lines) < 300:
            self.warnings.append(f"  ⚠️  内容较短（{len(lines)}行），可能不完整")

        if len(sections) < 6:
            self.warnings.append(f"  ⚠️  章节较少（{len(sections)}个），可能缺失内容")

        return True

    def validate(self):
        """执行所有检查"""
        print(f"\n{'='*60}")
        print(f"📋 验证飞书MD文件")
        print(f"{'='*60}\n")
        print(f"  文件: {self.md_file}\n")

        # 执行检查
        formula_issues = self.check_formulas()
        table_issues = self.check_tables()
        image_issues = self.check_images()
        self.check_completeness()

        # 汇总
        print(f"\n{'='*60}")
        if self.issues:
            print(f"❌ 发现 {len(self.issues)} 个问题：")
            for issue in self.issues:
                print(issue)
        else:
            print(f"✅ 所有检查通过！")

        if self.warnings:
            print(f"\n⚠️  {len(self.warnings)} 个警告：")
            for warning in self.warnings:
                print(warning)

        print(f"{'='*60}\n")

        return len(self.issues) == 0

    def fix(self):
        """自动修复问题"""
        print(f"\n{'='*60}")
        print(f"🔧 自动修复")
        print(f"{'='*60}\n")

        # 修复公式
        print("1. 修复公式特殊字符...")
        original = self.content

        # 修复下标中的 < >
        self.content = re.sub(
            r'(\$[^$]*?)_\{([^}]*)<([^}]*)\}',
            r'\1_{\2\\lt \3}',
            self.content
        )
        self.content = re.sub(
            r'(\$[^$]*?)_\{([^}]*)>([^}]*)\}',
            r'\1_{\2\\gt \3}',
            self.content
        )

        if self.content != original:
            print("   ✅ 已修复公式")

        # 修复表格
        print("2. 优化表格格式...")
        lines = self.content.split('\n')
        fixed_lines = []

        i = 0
        while i < len(lines):
            line = lines[i]

            if line.strip().startswith('|') and '|' in line[1:]:
                # 确保表格前有空行
                if fixed_lines and fixed_lines[-1].strip():
                    fixed_lines.append('')

                # 添加表格
                while i < len(lines) and lines[i].strip().startswith('|'):
                    fixed_lines.append(lines[i])
                    i += 1

                # 确保表格后有空行
                if i < len(lines) and lines[i].strip():
                    fixed_lines.append('')

                continue

            fixed_lines.append(line)
            i += 1

        self.content = '\n'.join(fixed_lines)
        print("   ✅ 已优化表格")

        # 删除equation和reference图片
        print("3. 删除不需要的图片...")
        before_count = len(re.findall(r'!\[[^\]]*\]\([^)]+\)', self.content))

        self.content = re.sub(
            r'!\[([^\]]*equation[^\]]*)\]\([^)]+\)\n*',
            '',
            self.content,
            flags=re.IGNORECASE
        )
        self.content = re.sub(
            r'!\[([^\]]*reference[^\]]*)\]\([^)]+\)\n*',
            '',
            self.content,
            flags=re.IGNORECASE
        )

        after_count = len(re.findall(r'!\[[^\]]*\]\([^)]+\)', self.content))
        removed = before_count - after_count

        if removed > 0:
            print(f"   ✅ 已删除 {removed} 个图片引用")

        # 保存
        output_file = self.md_file.replace('.md', '_fixed.md')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(self.content)

        print(f"\n✅ 已保存修复后的文件：{output_file}")

        return output_file


def main():
    import argparse

    parser = argparse.ArgumentParser(description='验证和修复飞书MD文件')
    parser.add_argument('md_file', help='要检查的MD文件')
    parser.add_argument('--fix', action='store_true', help='自动修复问题')
    args = parser.parse_args()

    if not Path(args.md_file).exists():
        print(f"❌ 文件不存在: {args.md_file}")
        sys.exit(1)

    validator = FeishuMDValidator(args.md_file)

    if args.fix:
        validator.fix()
    else:
        valid = validator.validate()
        if not valid:
            print("💡 运行 --fix 选项自动修复问题")
            sys.exit(1)


if __name__ == "__main__":
    main()
