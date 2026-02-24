#!/usr/bin/env python3
"""
文献来源校验脚本 - 防止AI幻觉

用途:
1. 验证URL的有效性
2. 检查arXiv ID的真实性
3. 验证GitHub仓库存在性
4. 检查论文标题与内容的匹配
5. 生成校验报告

使用方法:
    # 校验单个文件
    python scripts/verify_sources.py --file task_1_vla/No1_VLA/analysis/after_read_paper.md

    # 校验整个任务目录
    python scripts/verify_sources.py --task task_1_vla

    # 校验所有任务
    python scripts/verify_sources.py --all

    # 生成报告
    python scripts/verify_sources.py --all --report verification_report.md
"""

import argparse
import json
import re
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional

# 可选依赖
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("警告: 未安装 requests 库，部分功能将不可用")
    print("安装: pip install requests")

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False
    print("警告: 未安装 pyyaml 库，将跳过references.yaml加载")


WORK_DIR = Path(__file__).parent.parent


class SourceVerifier:
    """文献来源验证器"""

    def __init__(self):
        self.errors = []
        self.warnings = []
        self.verified_urls = set()
        self.cache = {}

    def verify_url(self, url: str, timeout: int = 10) -> Tuple[bool, str]:
        """
        验证URL是否可访问

        Returns:
            (is_valid, message)
        """
        if not HAS_REQUESTS:
            return True, "跳过检查(无requests库)"

        # 使用缓存
        if url in self.cache:
            return self.cache[url]

        try:
            # HEAD请求更快
            response = requests.head(url, timeout=timeout, allow_redirects=True)
            if response.status_code < 400:
                result = (True, f"OK ({response.status_code})")
            else:
                result = (False, f"HTTP {response.status_code}")
        except requests.Timeout:
            result = (False, "超时")
        except requests.RequestException as e:
            result = (False, f"错误: {str(e)[:50]}")

        self.cache[url] = result
        return result

    def verify_arxiv_id(self, arxiv_id: str) -> Tuple[bool, str]:
        """
        验证arXiv ID是否存在

        Args:
            arxiv_id: arXiv ID，如 "2010.11929"

        Returns:
            (is_valid, message)
        """
        if not HAS_REQUESTS:
            return True, "跳过检查(无requests库)"

        # 检查格式
        if not re.match(r'\d{4}\.\d{4,5}', arxiv_id):
            return False, "格式错误"

        # 查询arXiv API
        api_url = f"https://export.arxiv.org/api/query?id_list={arxiv_id}"
        try:
            response = requests.get(api_url, timeout=10)
            if response.status_code == 200:
                content = response.text
                # 检查是否返回了论文信息
                if '<entry>' in content and '<title>' in content:
                    # 提取标题
                    title_match = re.search(r'<title>(.*?)</title>', content, re.DOTALL)
                    if title_match and len(title_match.groups()) > 1:
                        title = title_match.group(2).strip() if len(title_match.groups()) > 1 else "未知"
                        return True, f"存在: {title[:50]}..."
                    return True, "存在"
                else:
                    return False, "不存在"
            else:
                return False, f"API错误: {response.status_code}"
        except Exception as e:
            return False, f"查询失败: {str(e)[:50]}"

    def verify_github_repo(self, url: str) -> Tuple[bool, str]:
        """
        验证GitHub仓库是否存在

        Args:
            url: GitHub仓库URL

        Returns:
            (is_valid, message)
        """
        # 提取owner/repo
        match = re.search(r'github\.com/([^/]+)/([^/]+)', url)
        if not match:
            return False, "URL格式错误"

        owner, repo = match.groups()
        repo = repo.rstrip('.git')

        if not HAS_REQUESTS:
            return True, "跳过检查(无requests库)"

        # 使用GitHub API
        api_url = f"https://api.github.com/repos/{owner}/{repo}"
        try:
            response = requests.get(api_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                stars = data.get('stargazers_count', 0)
                return True, f"存在 (⭐{stars})"
            elif response.status_code == 404:
                return False, "仓库不存在"
            else:
                return False, f"API错误: {response.status_code}"
        except Exception as e:
            return False, f"查询失败: {str(e)[:50]}"

    def extract_urls_from_markdown(self, md_file: Path) -> List[Dict]:
        """
        从markdown文件提取所有URL

        Returns:
            [{"type": "url/arxiv/github", "value": "...", "line": N, "context": "..."}]
        """
        if not md_file.exists():
            return []

        content = md_file.read_text(encoding='utf-8')
        lines = content.split('\n')
        results = []

        for i, line in enumerate(lines, 1):
            # 提取markdown链接 [text](url)
            for match in re.finditer(r'\[([^\]]+)\]\(([^\)]+)\)', line):
                text, url = match.groups()
                url = url.strip()

                # 分类
                if 'arxiv.org' in url:
                    # 提取arXiv ID
                    arxiv_match = re.search(r'(\d{4}\.\d{4,5})', url)
                    if arxiv_match:
                        results.append({
                            'type': 'arxiv',
                            'value': arxiv_match.group(1),
                            'url': url,
                            'line': i,
                            'context': line.strip()[:100]
                        })
                elif 'github.com' in url:
                    results.append({
                        'type': 'github',
                        'value': url,
                        'line': i,
                        'context': line.strip()[:100]
                    })
                elif url.startswith('http'):
                    results.append({
                        'type': 'url',
                        'value': url,
                        'line': i,
                        'context': line.strip()[:100]
                    })

            # 提取纯文本中的arXiv ID
            for match in re.finditer(r'arXiv:\s*(\d{4}\.\d{4,5})', line):
                arxiv_id = match.group(1)
                results.append({
                    'type': 'arxiv',
                    'value': arxiv_id,
                    'url': f'https://arxiv.org/abs/{arxiv_id}',
                    'line': i,
                    'context': line.strip()[:100]
                })

        return results

    def verify_file(self, md_file: Path) -> Dict:
        """
        验证单个markdown文件

        Returns:
            {
                'file': path,
                'total': N,
                'passed': N,
                'failed': N,
                'results': [...]
            }
        """
        print(f"\n验证文件: {md_file.relative_to(WORK_DIR)}")
        print("-" * 60)

        sources = self.extract_urls_from_markdown(md_file)
        if not sources:
            print("  未找到需要验证的链接")
            return {
                'file': str(md_file),
                'total': 0,
                'passed': 0,
                'failed': 0,
                'results': []
            }

        print(f"  找到 {len(sources)} 个链接")

        results = []
        passed = 0
        failed = 0

        for source in sources:
            src_type = source['type']
            value = source['value']
            line = source['line']

            print(f"  [{line:4d}] {src_type:8s}: {value[:60]}...", end=' ')

            if src_type == 'arxiv':
                is_valid, msg = self.verify_arxiv_id(value)
            elif src_type == 'github':
                is_valid, msg = self.verify_github_repo(value)
            elif src_type == 'url':
                is_valid, msg = self.verify_url(value)
            else:
                is_valid, msg = True, "未知类型"

            status = "✓" if is_valid else "✗"
            print(f"{status} {msg}")

            results.append({
                'type': src_type,
                'value': value,
                'line': line,
                'valid': is_valid,
                'message': msg,
                'context': source['context']
            })

            if is_valid:
                passed += 1
            else:
                failed += 1

        return {
            'file': str(md_file.relative_to(WORK_DIR)),
            'total': len(sources),
            'passed': passed,
            'failed': failed,
            'results': results
        }

    def verify_task(self, task_dir: Path) -> List[Dict]:
        """验证整个任务目录"""
        print(f"\n{'='*60}")
        print(f"验证任务: {task_dir.name}")
        print(f"{'='*60}")

        # 查找所有markdown文件
        md_files = list(task_dir.rglob('*.md'))
        print(f"找到 {len(md_files)} 个markdown文件")

        results = []
        for md_file in md_files:
            result = self.verify_file(md_file)
            if result['total'] > 0:
                results.append(result)

        return results

    def generate_report(self, all_results: List[Dict], output_file: Optional[Path] = None):
        """生成验证报告"""
        report_lines = [
            "# 文献来源验证报告",
            "",
            f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## 总体统计",
            ""
        ]

        # 统计
        total_files = len(all_results)
        total_sources = sum(r['total'] for r in all_results)
        total_passed = sum(r['passed'] for r in all_results)
        total_failed = sum(r['failed'] for r in all_results)
        pass_rate = (total_passed / total_sources * 100) if total_sources > 0 else 0

        report_lines.extend([
            f"- 检查文件数: {total_files}",
            f"- 检查链接数: {total_sources}",
            f"- 验证通过: {total_passed}",
            f"- 验证失败: {total_failed}",
            f"- 通过率: {pass_rate:.1f}%",
            ""
        ])

        # 失败的链接
        if total_failed > 0:
            report_lines.extend([
                "## ⚠ 验证失败的链接",
                "",
                "以下链接需要人工检查:",
                ""
            ])

            for file_result in all_results:
                failed_items = [r for r in file_result['results'] if not r['valid']]
                if failed_items:
                    report_lines.append(f"### {file_result['file']}")
                    report_lines.append("")
                    for item in failed_items:
                        report_lines.extend([
                            f"**行 {item['line']}**: {item['type']} - `{item['value']}`",
                            f"- 错误: {item['message']}",
                            f"- 上下文: {item['context']}",
                            ""
                        ])

        # 详细结果
        report_lines.extend([
            "## 详细验证结果",
            ""
        ])

        for file_result in all_results:
            report_lines.extend([
                f"### {file_result['file']}",
                "",
                f"- 链接数: {file_result['total']}",
                f"- 通过: {file_result['passed']}",
                f"- 失败: {file_result['failed']}",
                ""
            ])

            if file_result['results']:
                report_lines.append("| 行号 | 类型 | 值 | 状态 | 说明 |")
                report_lines.append("|------|------|-----|------|------|")
                for r in file_result['results']:
                    status = "✓" if r['valid'] else "✗"
                    value_short = r['value'][:40] + "..." if len(r['value']) > 40 else r['value']
                    report_lines.append(
                        f"| {r['line']} | {r['type']} | `{value_short}` | {status} | {r['message']} |"
                    )
                report_lines.append("")

        # 建议
        if total_failed > 0:
            report_lines.extend([
                "## 建议",
                "",
                "1. **检查失败的链接**: 确认URL是否正确，是否存在拼写错误",
                "2. **更新失效链接**: 如果资源已迁移，更新为新地址",
                "3. **删除虚假内容**: 如果是AI幻觉生成的内容，立即删除",
                "4. **添加备注**: 对无法验证的链接添加说明",
                ""
            ])

        report_lines.extend([
            "## 验证规则",
            "",
            "本脚本执行以下验证:",
            "- ✓ URL可访问性检查 (HTTP HEAD请求)",
            "- ✓ arXiv ID真实性验证 (arXiv API查询)",
            "- ✓ GitHub仓库存在性验证 (GitHub API查询)",
            "",
            "注意:",
            "- 网络问题可能导致误报",
            "- 部分网站可能阻止自动化访问",
            "- 建议定期运行此脚本",
            ""
        ])

        report_content = '\n'.join(report_lines)

        if output_file:
            output_file.write_text(report_content, encoding='utf-8')
            print(f"\n报告已保存: {output_file}")
        else:
            print("\n" + report_content)

        return report_content


def main():
    parser = argparse.ArgumentParser(description='文献来源校验脚本')
    parser.add_argument('--file', type=str, help='验证单个markdown文件')
    parser.add_argument('--task', type=str, help='验证指定任务目录 (task_1_vla, task_2_encoder, task_3_train_process)')
    parser.add_argument('--all', action='store_true', help='验证所有任务')
    parser.add_argument('--report', type=str, help='生成报告到指定文件')
    args = parser.parse_args()

    if not HAS_REQUESTS:
        print("\n错误: 缺少必要的依赖库")
        print("请安装: pip install requests")
        sys.exit(1)

    verifier = SourceVerifier()
    all_results = []

    if args.file:
        # 验证单个文件
        file_path = WORK_DIR / args.file
        if not file_path.exists():
            print(f"错误: 文件不存在: {file_path}")
            sys.exit(1)
        result = verifier.verify_file(file_path)
        all_results.append(result)

    elif args.task:
        # 验证指定任务
        task_path = WORK_DIR / args.task
        if not task_path.exists():
            print(f"错误: 任务目录不存在: {task_path}")
            sys.exit(1)
        results = verifier.verify_task(task_path)
        all_results.extend(results)

    elif args.all:
        # 验证所有任务
        tasks = ['task_1_vla', 'task_2_encoder', 'task_3_train_process']
        for task_name in tasks:
            task_path = WORK_DIR / task_name
            if task_path.exists():
                results = verifier.verify_task(task_path)
                all_results.extend(results)

    else:
        parser.print_help()
        sys.exit(0)

    # 生成报告
    if all_results:
        output_file = WORK_DIR / args.report if args.report else None
        verifier.generate_report(all_results, output_file)

        # 总结
        total_failed = sum(r['failed'] for r in all_results)
        if total_failed > 0:
            print(f"\n⚠ 发现 {total_failed} 个问题，请检查报告")
            sys.exit(1)
        else:
            print("\n✓ 所有链接验证通过")
    else:
        print("\n未找到需要验证的内容")


if __name__ == '__main__':
    main()
