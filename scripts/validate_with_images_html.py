#!/usr/bin/env python3
"""
验证 _with_images.html 的图片质量
检查：
1. 是否包含 Base64 图片
2. 图片大小是否合理（不是整页截图）
3. 图片数量是否与 figures/ 目录一致
"""

import sys
import re
import os
import base64
from pathlib import Path

def validate_with_images_html(html_file):
    """验证 _with_images.html"""

    if not os.path.exists(html_file):
        return {
            'status': 'error',
            'message': f"文件不存在: {html_file}"
        }

    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. 检查是否包含 Base64 图片
    img_tags = re.findall(r'<img[^>]+src="data:image/[^"]+"[^>]*>', content)
    base64_images = re.findall(r'data:image/(png|jpg|jpeg);base64,([A-Za-z0-9+/=]+)', content)

    if not base64_images:
        return {
            'status': 'fail',
            'message': "❌ 未找到 Base64 图片",
            'image_count': 0
        }

    # 2. 分析每个图片的大小
    image_sizes = []
    issues = []

    for i, (img_type, base64_data) in enumerate(base64_images, 1):
        # 解码计算大小
        try:
            decoded_size = len(base64.b64decode(base64_data))
            size_mb = decoded_size / (1024 * 1024)
            image_sizes.append(size_mb)

            # 检查是否是整页截图（通常 > 2MB）
            if size_mb > 2.0:
                issues.append(f"图片{i}: {size_mb:.2f}MB（可能是整页截图）")

            # 检查是否太小（可能截取错误）
            if size_mb < 0.01:
                issues.append(f"图片{i}: {size_mb:.3f}MB（太小，可能有问题）")

        except Exception as e:
            issues.append(f"图片{i}: 解码失败")

    # 3. 检查 figures/ 目录
    analysis_dir = Path(html_file).parent
    figures_dir = analysis_dir / 'figures'

    expected_count = 0
    if figures_dir.exists():
        png_files = list(figures_dir.glob('*.png'))
        expected_count = len(png_files)

    # 4. 验证图片数量一致性（只要有图就算通过）
    # 注意：HTML图片数可能少于figures/（MD只引用最重要的图）
    if expected_count > 0 and len(base64_images) > expected_count:
        issues.append(f"图片数量异常: HTML有{len(base64_images)}个，figures/有{expected_count}个")

    # 5. 总结
    if issues:
        return {
            'status': 'warning',
            'image_count': len(base64_images),
            'sizes': image_sizes,
            'expected_count': expected_count,
            'issues': issues
        }
    else:
        return {
            'status': 'pass',
            'image_count': len(base64_images),
            'sizes': image_sizes,
            'expected_count': expected_count,
            'message': f"✅ 包含 {len(base64_images)} 个合格图片"
        }

def main(html_file):
    """主函数"""
    result = validate_with_images_html(html_file)

    print(f"验证: {html_file}")
    print("=" * 60)

    if result['status'] == 'error':
        print(result['message'])
        return 1

    if result['status'] == 'fail':
        print(result['message'])
        return 1

    # 显示图片信息
    print(f"📊 图片数量: {result['image_count']}")

    if result.get('expected_count', 0) > 0:
        print(f"   figures/ 目录: {result['expected_count']} 个 PNG")

    if result['sizes']:
        print(f"📏 图片大小:")
        for i, size in enumerate(result['sizes'], 1):
            status = "✅" if 0.05 < size < 2.0 else "⚠️"
            print(f"   {status} 图片{i}: {size:.2f} MB")

    # 显示问题
    if result.get('issues'):
        print(f"\n⚠️ 发现 {len(result['issues'])} 个问题:")
        for issue in result['issues']:
            print(f"   - {issue}")
        return 1

    print(f"\n✅ 验证通过")
    return 0

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python3 validate_with_images_html.py <html_file>")
        print("示例: python3 validate_with_images_html.py sim2real_1/SGFT/analysis/SGFT_with_images.html")
        sys.exit(1)

    sys.exit(main(sys.argv[1]))
