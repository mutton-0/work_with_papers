#!/usr/bin/env python3
"""
extract_paper_elements.py
通用论文元素提取工具：自动提取Figure、Table、Equation、Reference

功能：
- 提取所有带标注的Figure（图1、图2...）
- 提取所有Table（表1、表2...）
- 提取关键公式（在Equation环境或编号公式）
- 提取重要参考文献（被正文引用的文献）

使用：
    python3 extract_paper_elements.py <pdf> <output_dir> [options]
"""

import sys
import re
from pathlib import Path
from collections import defaultdict

try:
    import fitz
except ImportError:
    print("❌ 缺少PyMuPDF库")
    print("请运行：pip install PyMuPDF")
    sys.exit(1)


class PaperElementExtractor:
    def __init__(self, pdf_path, output_dir, dpi=200):
        self.pdf_path = pdf_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.dpi = dpi
        self.doc = fitz.open(pdf_path)

    def extract_figures(self, min_score=15):
        """提取Figure（使用之前的智能逻辑）"""
        print("\n📊 提取Figure...")

        figures = []
        all_candidates = []

        for page_num in range(len(self.doc)):
            page = self.doc[page_num]
            text_dict = page.get_text("dict")

            for block in text_dict["blocks"]:
                if block['type'] != 0:
                    continue

                text = self._extract_block_text(block)

                # 匹配Figure标注
                pattern = r'(Figure|Fig\.?|图)\s*(\d+)[:\.](.+?)(?=\n|$)'
                for match in re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE):
                    fig_num = match.group(2)
                    caption = match.group(3).strip()

                    score = self._calculate_score(caption, ['framework', 'architecture', 'overview', 'structure', 'pipeline', 'model'])

                    text_bbox = fitz.Rect(block["bbox"])
                    image_bbox = self._find_image_above(page, text_bbox, text_dict["blocks"])

                    if image_bbox:
                        combined_bbox = fitz.Rect(
                            min(image_bbox.x0, text_bbox.x0),
                            image_bbox.y0,
                            max(image_bbox.x1, text_bbox.x1),
                            text_bbox.y1 + 20
                        )

                        all_candidates.append({
                            'type': 'figure',
                            'number': fig_num,
                            'bbox': combined_bbox,
                            'caption': caption[:150],
                            'score': score,
                            'page': page_num + 1,
                            'size': combined_bbox.width * combined_bbox.height
                        })

        # 去重，选择最佳版本
        by_num = defaultdict(list)
        for item in all_candidates:
            by_num[item['number']].append(item)

        for fig_num, candidates in by_num.items():
            best = max(candidates, key=lambda f: (f['score'], f['size'], -f['page']))
            if best['score'] >= min_score:
                figures.append(best)

        # 提取并保存
        for fig in sorted(figures, key=lambda x: float(x['number'])):
            output_file = self.output_dir / f"figure{fig['number']}.png"
            page = self.doc[fig['page'] - 1]
            self._extract_region(page, fig['bbox'], output_file)
            size_mb = output_file.stat().st_size / (1024 * 1024)
            print(f"  ✅ Figure {fig['number']}: {output_file.name} ({size_mb:.2f}MB)")

        return figures

    def extract_tables(self):
        """提取Table"""
        print("\n📋 提取Table...")

        tables = []
        all_candidates = []

        for page_num in range(len(self.doc)):
            page = self.doc[page_num]
            text_dict = page.get_text("dict")

            for block in text_dict["blocks"]:
                if block['type'] != 0:
                    continue

                text = self._extract_block_text(block)

                # 匹配Table标注
                pattern = r'(Table|表)\s*(\d+)[:\.](.+?)(?=\n|$)'
                for match in re.finditer(pattern, text, re.IGNORECASE):
                    table_num = match.group(2)
                    caption = match.group(3).strip()

                    text_bbox = fitz.Rect(block["bbox"])

                    # 查找上方的表格区域（通常表格在标题上方）
                    table_bbox = self._find_table_above(page, text_bbox, text_dict["blocks"])

                    if table_bbox:
                        combined_bbox = fitz.Rect(
                            min(table_bbox.x0, text_bbox.x0),
                            table_bbox.y0,
                            max(table_bbox.x1, text_bbox.x1),
                            text_bbox.y1 + 20
                        )

                        all_candidates.append({
                            'type': 'table',
                            'number': table_num,
                            'bbox': combined_bbox,
                            'caption': caption[:150],
                            'page': page_num + 1,
                            'size': combined_bbox.width * combined_bbox.height
                        })

        # 去重
        by_num = defaultdict(list)
        for item in all_candidates:
            by_num[item['number']].append(item)

        for table_num, candidates in by_num.items():
            best = max(candidates, key=lambda t: (t['size'], -t['page']))
            tables.append(best)

        # 提取并保存
        for table in sorted(tables, key=lambda x: float(x['number'])):
            output_file = self.output_dir / f"table{table['number']}.png"
            page = self.doc[table['page'] - 1]
            self._extract_region(page, table['bbox'], output_file)
            size_mb = output_file.stat().st_size / (1024 * 1024)
            print(f"  ✅ Table {table['number']}: {output_file.name} ({size_mb:.2f}MB)")

        return tables

    def extract_equations(self, pages=None):
        """
        提取编号公式

        Args:
            pages: 要搜索的页码列表（从1开始），如果为None则搜索所有页
        """
        print("\n🔢 提取关键公式...")

        equations = []
        pages_to_search = pages or range(1, len(self.doc) + 1)

        for page_num in pages_to_search:
            page = self.doc[page_num - 1]
            text = page.get_text()

            # 查找编号公式：(1), (2), Eq. 1等
            # 以及独立成行的数学表达式
            equation_patterns = [
                r'\((\d+)\)',  # (1), (2)
                r'Eq\.?\s*\((\d+)\)',  # Eq. (1)
                r'公式\s*\((\d+)\)',  # 公式(1)
            ]

            for pattern in equation_patterns:
                for match in re.finditer(pattern, text):
                    eq_num = match.group(1)

                    # 在页面中查找这个编号的位置
                    search_str = match.group(0)
                    instances = page.search_for(search_str)

                    if instances:
                        # 取第一个匹配
                        bbox = instances[0]

                        # 扩展区域以包含完整公式（上下左右扩展）
                        expanded_bbox = fitz.Rect(
                            max(0, bbox.x0 - 100),
                            max(0, bbox.y0 - 50),
                            min(page.rect.width, bbox.x1 + 100),
                            min(page.rect.height, bbox.y1 + 50)
                        )

                        equations.append({
                            'type': 'equation',
                            'number': eq_num,
                            'bbox': expanded_bbox,
                            'page': page_num
                        })

        # 去重
        seen = set()
        unique_equations = []
        for eq in equations:
            if eq['number'] not in seen:
                seen.add(eq['number'])
                unique_equations.append(eq)

        # 提取并保存
        for eq in sorted(unique_equations, key=lambda x: int(x['number'])):
            output_file = self.output_dir / f"equation{eq['number']}.png"
            page = self.doc[eq['page'] - 1]
            self._extract_region(page, eq['bbox'], output_file)
            size_kb = output_file.stat().st_size / 1024
            print(f"  ✅ Equation {eq['number']}: {output_file.name} ({size_kb:.0f}KB)")

        return unique_equations

    def extract_references(self, ref_numbers):
        """
        提取指定编号的参考文献

        Args:
            ref_numbers: 要提取的参考文献编号列表，如 [8, 15, 22, 24, 35, 38]
        """
        print(f"\n📚 提取参考文献 {ref_numbers}...")

        references = []

        # 通常参考文献在最后几页
        ref_start_page = max(0, len(self.doc) - 5)

        for page_num in range(ref_start_page, len(self.doc)):
            page = self.doc[page_num]
            text = page.get_text()

            for ref_num in ref_numbers:
                # 匹配 [8], [15] 或 8. 15. 等格式
                patterns = [
                    rf'\[{ref_num}\](.{{0,300}})',  # [8] Author et al.
                    rf'^{ref_num}\.\s+(.{{0,300}})',  # 8. Author et al.
                ]

                for pattern in patterns:
                    matches = re.finditer(pattern, text, re.MULTILINE)

                    for match in matches:
                        # 在页面中查找这个引用的位置
                        search_str = f"[{ref_num}]"
                        instances = page.search_for(search_str)

                        if instances:
                            bbox = instances[0]

                            # 扩展区域以包含完整的参考文献条目
                            # 参考文献通常是多行的
                            expanded_bbox = fitz.Rect(
                                max(0, bbox.x0 - 10),
                                bbox.y0,
                                min(page.rect.width, bbox.x0 + 500),
                                min(page.rect.height, bbox.y1 + 80)  # 包含3-4行
                            )

                            references.append({
                                'type': 'reference',
                                'number': ref_num,
                                'bbox': expanded_bbox,
                                'page': page_num + 1
                            })
                            break

                    if references and references[-1]['number'] == ref_num:
                        break

        # 去重
        seen = set()
        unique_refs = []
        for ref in references:
            if ref['number'] not in seen:
                seen.add(ref['number'])
                unique_refs.append(ref)

        # 提取并保存
        for ref in sorted(unique_refs, key=lambda x: x['number']):
            output_file = self.output_dir / f"reference{ref['number']}.png"
            page = self.doc[ref['page'] - 1]
            self._extract_region(page, ref['bbox'], output_file)
            size_kb = output_file.stat().st_size / 1024
            print(f"  ✅ Reference [{ref['number']}]: {output_file.name} ({size_kb:.0f}KB)")

        return unique_refs

    def _extract_block_text(self, block):
        """从block中提取文本"""
        text = ""
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                text += span.get("text", "") + " "
        return text.strip()

    def _calculate_score(self, text, keywords):
        """计算文本的重要性分数"""
        text_lower = text.lower()
        score = 0

        keyword_weights = {
            'framework': 10, 'architecture': 10, 'overview': 8,
            'structure': 8, 'pipeline': 7, 'model': 5,
            '框架': 10, '架构': 10, '结构': 8
        }

        for kw in keywords:
            weight = keyword_weights.get(kw, 3)
            if kw.lower() in text_lower:
                score += weight

        score += min(len(text) / 10, 10)
        return score

    def _find_image_above(self, page, text_bbox, all_blocks):
        """查找文本上方的图片"""
        search_y0 = max(0, text_bbox.y0 - 500)
        search_y1 = text_bbox.y0 - 5

        image_blocks = []
        for block in all_blocks:
            if block['type'] == 1:
                block_bbox = fitz.Rect(block['bbox'])
                if block_bbox.y1 > search_y0 and block_bbox.y0 < search_y1:
                    image_blocks.append(block_bbox)

        if image_blocks:
            x0 = min(r.x0 for r in image_blocks)
            y0 = min(r.y0 for r in image_blocks)
            x1 = max(r.x1 for r in image_blocks)
            y1 = max(r.y1 for r in image_blocks)
            return fitz.Rect(x0, y0, x1, y1)

        # 估算位置
        page_width = page.rect.width
        margin = page_width * 0.08
        return fitz.Rect(
            margin,
            max(0, text_bbox.y0 - 280),
            page_width - margin,
            text_bbox.y0 - 10
        )

    def _find_table_above(self, page, text_bbox, all_blocks):
        """查找文本上方的表格"""
        # 表格通常有很多小的文本块排列整齐
        search_y0 = max(0, text_bbox.y0 - 400)
        search_y1 = text_bbox.y0 - 5

        table_blocks = []
        for block in all_blocks:
            if block['type'] == 0:  # 文本块
                block_bbox = fitz.Rect(block['bbox'])
                if block_bbox.y1 > search_y0 and block_bbox.y0 < search_y1:
                    # 检查是否像表格内容（短文本）
                    block_text = self._extract_block_text(block)
                    if len(block_text) < 100:  # 表格单元格文本通常较短
                        table_blocks.append(block_bbox)

        if table_blocks:
            x0 = min(r.x0 for r in table_blocks)
            y0 = min(r.y0 for r in table_blocks)
            x1 = max(r.x1 for r in table_blocks)
            y1 = max(r.y1 for r in table_blocks)
            return fitz.Rect(x0, y0, x1, y1)

        return None

    def _extract_region(self, page, bbox, output_path):
        """提取指定区域"""
        zoom = self.dpi / 72
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, clip=bbox)
        pix.save(output_path)

    def extract_all(self, extract_tables=True, extract_equations=False, extract_refs=None):
        """
        提取所有元素

        Args:
            extract_tables: 是否提取表格
            extract_equations: 是否提取公式（需要指定页码）
            extract_refs: 要提取的参考文献编号列表
        """
        results = {}

        # 提取Figure
        results['figures'] = self.extract_figures()

        # 提取Table
        if extract_tables:
            results['tables'] = self.extract_tables()

        # 提取Equation
        if extract_equations:
            # 在前10页搜索主要公式
            results['equations'] = self.extract_equations(pages=range(1, 11))

        # 提取Reference
        if extract_refs:
            results['references'] = self.extract_references(extract_refs)

        # 生成索引
        self._generate_index(results)

        return results

    def _generate_index(self, results):
        """生成完整索引"""
        index_file = self.output_dir / "elements_index.md"

        with open(index_file, 'w', encoding='utf-8') as f:
            f.write("# 论文元素提取索引\n\n")

            if 'figures' in results and results['figures']:
                f.write("## Figures\n\n")
                for fig in sorted(results['figures'], key=lambda x: float(x['number'])):
                    f.write(f"### Figure {fig['number']} (第{fig['page']}页)\n\n")
                    f.write(f"- **文件**: figure{fig['number']}.png\n")
                    f.write(f"- **分数**: {fig['score']:.1f}\n")
                    f.write(f"- **图注**: {fig['caption']}\n\n")
                    f.write(f"![Figure {fig['number']}](figure{fig['number']}.png)\n\n")
                    f.write("---\n\n")

            if 'tables' in results and results['tables']:
                f.write("## Tables\n\n")
                for table in sorted(results['tables'], key=lambda x: float(x['number'])):
                    f.write(f"### Table {table['number']} (第{table['page']}页)\n\n")
                    f.write(f"- **文件**: table{table['number']}.png\n")
                    f.write(f"- **表注**: {table['caption']}\n\n")
                    f.write(f"![Table {table['number']}](table{table['number']}.png)\n\n")
                    f.write("---\n\n")

            if 'equations' in results and results['equations']:
                f.write("## Equations\n\n")
                for eq in sorted(results['equations'], key=lambda x: int(x['number'])):
                    f.write(f"### Equation ({eq['number']}) (第{eq['page']}页)\n\n")
                    f.write(f"- **文件**: equation{eq['number']}.png\n\n")
                    f.write(f"![Equation {eq['number']}](equation{eq['number']}.png)\n\n")
                    f.write("---\n\n")

            if 'references' in results and results['references']:
                f.write("## References\n\n")
                for ref in sorted(results['references'], key=lambda x: x['number']):
                    f.write(f"### Reference [{ref['number']}] (第{ref['page']}页)\n\n")
                    f.write(f"- **文件**: reference{ref['number']}.png\n\n")
                    f.write(f"![Reference {ref['number']}](reference{ref['number']}.png)\n\n")
                    f.write("---\n\n")

        print(f"\n📝 索引文件: {index_file}")

    def close(self):
        self.doc.close()


def main():
    if len(sys.argv) < 3:
        print("论文元素提取工具")
        print("\n使用方式:")
        print("  python3 extract_paper_elements.py <pdf> <output_dir> [options]")
        print("\n选项:")
        print("  --figures-only        只提取Figure")
        print("  --with-tables         同时提取Table")
        print("  --with-equations      同时提取编号公式")
        print("  --with-refs N1,N2,N3  同时提取指定编号的参考文献")
        print("  --dpi N               设置DPI（默认200）")
        print("  --min-score N         Figure最低分数（默认15）")
        print("\n示例:")
        print("  # 只提取Figure")
        print("  python3 extract_paper_elements.py paper.pdf figures/")
        print("\n  # 提取Figure和Table")
        print("  python3 extract_paper_elements.py paper.pdf output/ --with-tables")
        print("\n  # 提取所有内容")
        print("  python3 extract_paper_elements.py paper.pdf output/ \\")
        print("    --with-tables --with-equations --with-refs 8,15,22,24,35,38")
        sys.exit(1)

    pdf_path = sys.argv[1]
    output_dir = sys.argv[2]

    # 解析选项
    extract_tables = '--with-tables' in sys.argv
    extract_equations = '--with-equations' in sys.argv
    extract_refs = None
    dpi = 200
    min_score = 15

    for i, arg in enumerate(sys.argv):
        if arg == '--with-refs' and i + 1 < len(sys.argv):
            ref_str = sys.argv[i + 1]
            extract_refs = [int(n.strip()) for n in ref_str.split(',')]
        elif arg == '--dpi' and i + 1 < len(sys.argv):
            dpi = int(sys.argv[i + 1])
        elif arg == '--min-score' and i + 1 < len(sys.argv):
            min_score = float(sys.argv[i + 1])

    if not Path(pdf_path).exists():
        print(f"❌ PDF文件不存在: {pdf_path}")
        sys.exit(1)

    # 执行提取
    print(f"\n{'='*60}")
    print(f"📄 论文元素提取: {Path(pdf_path).name}")
    print(f"{'='*60}")

    extractor = PaperElementExtractor(pdf_path, output_dir, dpi)

    results = extractor.extract_all(
        extract_tables=extract_tables,
        extract_equations=extract_equations,
        extract_refs=extract_refs
    )

    extractor.close()

    # 汇总
    print(f"\n{'='*60}")
    print(f"✅ 提取完成！")
    print(f"{'='*60}")
    print(f"  📊 Figure: {len(results.get('figures', []))} 个")
    if extract_tables:
        print(f"  📋 Table: {len(results.get('tables', []))} 个")
    if extract_equations:
        print(f"  🔢 Equation: {len(results.get('equations', []))} 个")
    if extract_refs:
        print(f"  📚 Reference: {len(results.get('references', []))} 个")
    print(f"\n  输出目录: {output_dir}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
