#!/usr/bin/env python3
"""
md_to_feishu_html_v3.py - 终极版
彻底修复公式被 Markdown 误解析的问题

改进：
1. 转换前保护所有公式（替换为占位符）
2. Markdown 转换 HTML
3. 恢复公式到 HTML
4. MathJax 支持 $...$ 和 $$...$$ 
"""

import re
import base64
import sys
from pathlib import Path
import markdown
import html


def protect_formulas(md_content):
    """保护公式不被 Markdown 解析
    
    返回：(protected_content, formulas)
    """
    formulas = []
    
    # 1. 先保护块级公式 $$...$$（必须先处理，避免和行内公式冲突）
    def save_block_formula(match):
        formula = match.group(0)  # 包含 $$
        idx = len(formulas)
        formulas.append(formula)
        # 使用 HTML 注释作为占位符（Markdown 不会处理）
        return f'<!--FORMULA_BLOCK_{idx}-->'
    
    md_content = re.sub(r'\$\$(.*?)\$\$', save_block_formula, md_content, flags=re.DOTALL)
    
    # 2. 再保护行内公式 $...$
    def save_inline_formula(match):
        formula = match.group(0)  # 包含 $
        idx = len(formulas)
        formulas.append(formula)
        return f'<!--FORMULA_INLINE_{idx}-->'
    
    # 匹配 $...$ 但不匹配 $$
    md_content = re.sub(r'(?<!\$)\$(?!\$)([^\$\n]+?)\$(?!\$)', save_inline_formula, md_content)
    
    return md_content, formulas


def restore_formulas(html_content, formulas):
    """恢复公式到 HTML"""
    for idx, formula in enumerate(formulas):
        if formula.startswith('$$'):
            placeholder = f'<!--FORMULA_BLOCK_{idx}-->'
            # 块级公式用 <p> 包裹
            html_content = html_content.replace(placeholder, f'<p>{formula}</p>')
        else:
            placeholder = f'<!--FORMULA_INLINE_{idx}-->'
            # 行内公式直接替换
            html_content = html_content.replace(placeholder, formula)
    
    return html_content


def check_formula_format(md_content):
    """检查公式格式（简化版）"""
    # 统计公式数量
    block_count = len(re.findall(r'\$\$.*?\$\$', md_content, re.DOTALL))
    inline_count = len(re.findall(r'(?<!\$)\$(?!\$)[^\$\n]+?\$(?!\$)', md_content))
    
    return {
        'block_count': block_count,
        'inline_count': inline_count,
        'total_count': block_count + inline_count
    }


def image_to_base64(image_path):
    """将图片转换为Base64编码"""
    with open(image_path, 'rb') as f:
        image_data = f.read()

    ext = Path(image_path).suffix.lower()
    mime_types = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.gif': 'image/gif',
        '.svg': 'image/svg+xml',
        '.webp': 'image/webp'
    }
    mime_type = mime_types.get(ext, 'image/png')

    base64_str = base64.b64encode(image_data).decode('utf-8')
    return f"data:{mime_type};base64,{base64_str}"


def convert_images_in_markdown(md_content, md_file_path):
    """转换Markdown中的图片引用为Base64"""
    md_dir = Path(md_file_path).parent
    pattern = r'!\[(.*?)\]\((.*?)\)'

    def replace_image(match):
        alt_text = match.group(1)
        image_path = match.group(2)

        # 跳过 equation 和 reference
        if 'equation' in image_path.lower() or 'reference' in image_path.lower():
            return ""

        # 跳过URL
        if image_path.startswith(('http://', 'https://', 'data:')):
            return match.group(0)

        # 解析本地路径
        if Path(image_path).is_absolute():
            abs_image_path = Path(image_path)
        else:
            abs_image_path = (md_dir / image_path).resolve()

        if not abs_image_path.exists():
            return ""

        # 检查大小
        size_mb = abs_image_path.stat().st_size / (1024 * 1024)
        if size_mb > 10:
            return ""

        try:
            base64_data = image_to_base64(abs_image_path)
            print(f"  ✓ 嵌入图片: {image_path} ({size_mb:.2f}MB)")
            return f"![{alt_text}]({base64_data})"
        except Exception as e:
            return ""

    return re.sub(pattern, replace_image, md_content)


def markdown_to_html(md_content, title="文档"):
    """将Markdown转换为HTML"""
    # 使用markdown库转换
    html_body = markdown.markdown(
        md_content,
        extensions=[
            'extra',
            'codehilite',
            'toc',
            'fenced_code',
            'tables',
        ]
    )

    # 生成完整HTML
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <script>
        window.MathJax = {{
            tex: {{
                inlineMath: [['$', '$'], ['\\(', '\\)']],
                displayMath: [['$$', '$$'], ['\\[', '\\]']],
                processEscapes: true,
                processEnvironments: true
            }},
            chtml: {{
                scale: 0.9,
                matchFontHeight: false
            }},
            options: {{
                skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code']
            }}
        }};
    </script>
    <script src='https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-mml-chtml.js'></script>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
            line-height: 1.8;
            max-width: 900px;
            margin: 40px auto;
            padding: 20px;
            color: #333;
            background: #fff;
        }}
        h1, h2, h3, h4, h5, h6 {{
            margin-top: 24px;
            margin-bottom: 16px;
            font-weight: 600;
            line-height: 1.25;
        }}
        h1 {{
            font-size: 2em;
            border-bottom: 1px solid #eaecef;
            padding-bottom: 0.3em;
        }}
        h2 {{
            font-size: 1.5em;
            border-bottom: 1px solid #eaecef;
            padding-bottom: 0.3em;
        }}
        h3 {{ font-size: 1.25em; }}
        img {{
            max-width: 100%;
            height: auto;
            border-radius: 4px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            margin: 20px 0;
        }}
        code {{
            background: #f6f8fa;
            padding: 0.2em 0.4em;
            border-radius: 3px;
            font-family: "SF Mono", Monaco, Menlo, Consolas, monospace;
            font-size: 85%;
        }}
        pre {{
            background: #f6f8fa;
            padding: 16px;
            border-radius: 6px;
            overflow-x: auto;
        }}
        pre code {{
            background: transparent;
            padding: 0;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
        }}
        th, td {{
            border: 1px solid #dfe2e5;
            padding: 8px 12px;
        }}
        th {{
            background: #f6f8fa;
            font-weight: 600;
        }}
        blockquote {{
            border-left: 4px solid #dfe2e5;
            padding-left: 16px;
            color: #6a737d;
            margin: 16px 0;
        }}
        a {{
            color: #0366d6;
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
        hr {{
            border: 0;
            border-top: 1px solid #eaecef;
            margin: 24px 0;
        }}
        .copy-notice {{
            position: fixed;
            top: 20px;
            right: 20px;
            background: #28a745;
            color: white;
            padding: 12px 20px;
            border-radius: 4px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
            font-size: 14px;
            z-index: 1000;
        }}
        /* 公式样式优化 */
        .MathJax {{
            font-size: 110% !important;
        }}
        mjx-container {{
            margin: 0.5em 0 !important;
        }}
    </style>
</head>
<body>
{html_body}

<script>
document.addEventListener('DOMContentLoaded', function() {{
    const notice = document.createElement('div');
    notice.className = 'copy-notice';
    notice.innerHTML = '💡 按 Ctrl+A 全选，Ctrl+C 复制，粘贴到飞书';
    document.body.appendChild(notice);

    setTimeout(() => {{
        notice.style.transition = 'opacity 1s';
        notice.style.opacity = '0';
        setTimeout(() => notice.remove(), 1000);
    }}, 5000);
}});
</script>
</body>
</html>"""

    return html


def convert_markdown_file(md_file_path, output_html_path=None):
    """转换Markdown文件为HTML"""
    md_path = Path(md_file_path)

    if not md_path.exists():
        print(f"❌ 文件不存在: {md_file_path}")
        return False

    print(f"\n{'='*60}")
    print(f"📄 处理文件: {md_file_path}")
    print(f"{'='*60}\n")

    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # 检查公式
    stats = check_formula_format(md_content)
    print(f"📊 公式统计：")
    print(f"   - 行内公式（$...$）：{stats['inline_count']} 个")
    print(f"   - 块级公式（$$...$$）：{stats['block_count']} 个")
    print(f"   - 总计：{stats['total_count']} 个\n")

    # 转换图片
    print("🖼️  转换图片...")
    md_with_images = convert_images_in_markdown(md_content, md_path)

    # **关键步骤：保护公式**
    print("\n🔒 保护公式...")
    protected_md, formulas = protect_formulas(md_with_images)
    print(f"   已保护 {len(formulas)} 个公式\n")

    # 转换为HTML
    print("📝 生成HTML...")
    title = md_path.stem
    html_content = markdown_to_html(protected_md, title)

    # **关键步骤：恢复公式**
    print("🔓 恢复公式...")
    html_content = restore_formulas(html_content, formulas)

    # 保存HTML
    if output_html_path is None:
        output_html_path = md_path.parent / f"{md_path.stem}_with_images.html"
    else:
        output_html_path = Path(output_html_path)

    with open(output_html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    html_size = len(html_content.encode('utf-8')) / (1024 * 1024)

    print(f"\n✅ 转换完成！")
    print(f"   输出: {output_html_path}")
    print(f"   大小: {html_size:.2f} MB\n")

    # 自动打开浏览器
    import subprocess
    try:
        subprocess.run(['open', str(output_html_path)], check=False)
        print("✅ 已在浏览器中打开\n")
    except:
        pass

    return True


def main():
    if len(sys.argv) < 2:
        print("Markdown → 飞书HTML 转换工具 (v3 - 终极版)")
        print("\n✨ 特性:")
        print("  ✅ 彻底修复公式被误解析问题")
        print("  ✅ 支持 $...$ 和 $$...$$ 公式")
        print("  ✅ MathJax 3.2 正确渲染")
        print("\n使用:")
        print("  python3 md_to_feishu_html_v3.py <markdown_file> [output_html]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    success = convert_markdown_file(input_file, output_file)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
