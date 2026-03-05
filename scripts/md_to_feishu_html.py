#!/usr/bin/env python3
"""
md_to_feishu_html.py
将Markdown转换为包含嵌入图片的HTML，可直接复制粘贴到飞书

使用方式:
    python3 md_to_feishu_html.py <markdown_file> [output_html]

特点:
    - 自动嵌入图片为Base64（HTML中完全支持）
    - 保留Markdown格式
    - 生成的HTML可直接在浏览器中打开并复制粘贴到飞书
"""

import re
import base64
import sys
from pathlib import Path
import markdown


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
    """转换Markdown中的图片引用为Base64（只保留figure和table）"""
    md_dir = Path(md_file_path).parent
    pattern = r'!\[(.*?)\]\((.*?)\)'

    def replace_image(match):
        alt_text = match.group(1)
        image_path = match.group(2)

        # 只处理figure和table，跳过equation和reference
        if 'equation' in image_path.lower() or 'reference' in image_path.lower():
            print(f"  ⏭️  跳过: {image_path}（不需要）")
            return ""  # 删除这个图片引用

        # 跳过URL
        if image_path.startswith(('http://', 'https://', 'data:')):
            return match.group(0)

        # 解析本地路径
        if Path(image_path).is_absolute():
            abs_image_path = Path(image_path)
        else:
            abs_image_path = (md_dir / image_path).resolve()

        if not abs_image_path.exists():
            print(f"  ⚠️  图片不存在: {image_path}")
            return ""  # 删除不存在的图片引用

        # 检查大小
        size_mb = abs_image_path.stat().st_size / (1024 * 1024)
        if size_mb > 10:
            print(f"  ⚠️  图片过大 ({size_mb:.1f}MB): {image_path}")
            return ""

        try:
            base64_data = image_to_base64(abs_image_path)
            print(f"  ✓ 嵌入: {image_path} ({size_mb:.2f}MB)")
            return f"![{alt_text}]({base64_data})"
        except Exception as e:
            print(f"  ❌ 失败: {image_path} - {e}")
            return ""

    return re.sub(pattern, replace_image, md_content)


def markdown_to_html(md_content, title="文档"):
    """将Markdown转换为HTML"""
    # 使用markdown库转换
    html_body = markdown.markdown(
        md_content,
        extensions=[
            'extra',          # 支持表格、代码块等
            'codehilite',     # 代码高亮
            'toc',            # 目录
            'fenced_code',    # 围栏代码块
            'tables',         # 表格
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
                inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
                displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']]
            }},
            chtml: {{
                scale: 0.8
            }}
        }};
    </script>
    <script src='https://cdn.jsdelivr.net/npm/mathjax@3.0.1/es5/tex-mml-chtml.js'></script>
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
    </style>
</head>
<body>
{html_body}

<script>
document.addEventListener('DOMContentLoaded', function() {{
    // 显示复制提示
    const notice = document.createElement('div');
    notice.className = 'copy-notice';
    notice.innerHTML = '💡 按 Ctrl+A 全选，Ctrl+C 复制，然后粘贴到飞书';
    document.body.appendChild(notice);

    // 3秒后淡出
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

    # 读取Markdown
    print(f"\n{'='*60}")
    print(f"📄 处理文件: {md_file_path}")
    print(f"{'='*60}\n")

    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # 转换图片为Base64
    print("🖼️  转换图片...")
    md_with_images = convert_images_in_markdown(md_content, md_path)

    # 转换为HTML
    print("\n📝 生成HTML...")
    title = md_path.stem
    html_content = markdown_to_html(md_with_images, title)

    # 保存HTML
    if output_html_path is None:
        output_html_path = md_path.with_suffix('.html')

    with open(output_html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    # 统计
    html_size = len(html_content.encode('utf-8')) / (1024 * 1024)

    print(f"\n✅ 转换完成！")
    print(f"   输出: {output_html_path}")
    print(f"   大小: {html_size:.2f} MB")
    print(f"\n{'='*60}")
    print(f"📋 使用说明：")
    print(f"{'='*60}")
    print(f"1. 用浏览器打开: {output_html_path}")
    print(f"2. 按 Ctrl+A (全选)")
    print(f"3. 按 Ctrl+C (复制)")
    print(f"4. 在飞书文档中按 Ctrl+V (粘贴)")
    print(f"5. 完成！✨")
    print(f"{'='*60}\n")

    # 自动打开浏览器（可选）
    import subprocess
    try:
        subprocess.run(['open', str(output_html_path)], check=False)
        print("✅ 已自动在浏览器中打开")
    except:
        pass

    return True


def main():
    if len(sys.argv) < 2:
        print("Markdown → 飞书HTML 转换工具")
        print("\n使用方式:")
        print("  python3 md_to_feishu_html.py <markdown_file> [output_html]")
        print("\n示例:")
        print("  python3 md_to_feishu_html.py paper.md")
        print("  python3 md_to_feishu_html.py paper.md paper_feishu.html")
        print("\n特点:")
        print("  - 自动嵌入图片（Base64）")
        print("  - 美观的样式")
        print("  - 可直接复制粘贴到飞书")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    success = convert_markdown_file(input_file, output_file)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
