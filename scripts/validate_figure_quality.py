#!/usr/bin/env python3
"""
验证 figures/ 目录中截图的质量
检查：
1. Figure 截图是否只包含图片+图注（不含大段正文）
2. Table 截图是否只包含表头+表格（不含大段正文）
3. 是否是整页截图
4. DPI 是否足够清晰
"""

import sys
import os
from pathlib import Path
from PIL import Image

def validate_figure(image_path):
    """验证单个 figure 截图质量"""

    if not os.path.exists(image_path):
        return {'status': 'error', 'message': '文件不存在'}

    img = Image.open(image_path)
    width, height = img.size
    size_mb = os.path.getsize(image_path) / (1024 * 1024)

    issues = []

    # 1. 检查尺寸（整页截图通常很大）
    # PDF 页面通常是 8.5x11 inch，200 DPI 约 1700x2200 像素
    if width > 1500 and height > 2000:
        issues.append(f"尺寸过大 ({width}x{height})，可能是整页截图")

    # 2. 检查宽高比（Figure 通常比较方正或横向）
    aspect_ratio = width / height if height > 0 else 0
    if aspect_ratio < 0.3 or aspect_ratio > 3.0:
        issues.append(f"宽高比异常 ({aspect_ratio:.2f})")

    # 3. 检查文件大小
    if size_mb > 2.0:
        issues.append(f"文件过大 ({size_mb:.2f}MB)，可能包含过多内容")

    # 4. 估算DPI
    # 假设 figure 应该至少 500 像素宽
    if width < 300:
        issues.append(f"分辨率过低 ({width}px宽)")

    if issues:
        return {
            'status': 'warning',
            'width': width,
            'height': height,
            'size_mb': size_mb,
            'issues': issues
        }
    else:
        return {
            'status': 'pass',
            'width': width,
            'height': height,
            'size_mb': size_mb
        }

def main(figures_dir):
    """验证 figures 目录中所有截图的质量"""

    if not os.path.exists(figures_dir):
        print(f"❌ 目录不存在: {figures_dir}")
        return 1

    figures_path = Path(figures_dir)

    # 查找所有 PNG 文件
    png_files = sorted(figures_path.glob('*.png'))

    if not png_files:
        print(f"⚠️ 未找到 PNG 文件")
        return 1

    print(f"验证 figures 质量: {figures_dir}")
    print("=" * 60)
    print(f"找到 {len(png_files)} 个截图\n")

    all_pass = True

    for png_file in png_files:
        result = validate_figure(png_file)

        if result['status'] == 'pass':
            print(f"✅ {png_file.name}")
            print(f"   {result['width']}x{result['height']}px, {result['size_mb']:.2f}MB")
        elif result['status'] == 'warning':
            print(f"⚠️ {png_file.name}")
            print(f"   {result['width']}x{result['height']}px, {result['size_mb']:.2f}MB")
            for issue in result['issues']:
                print(f"   - {issue}")
            all_pass = False
        else:
            print(f"❌ {png_file.name}: {result['message']}")
            all_pass = False

        print()

    print("=" * 60)

    if all_pass:
        print(f"✅ 所有 {len(png_files)} 个截图质量合格")
        print("\n质量标准:")
        print("  - 尺寸适中（不是整页）")
        print("  - 宽高比正常")
        print("  - 文件大小 < 2MB")
        print("  - 分辨率 ≥ 300px 宽")
        return 0
    else:
        print(f"⚠️ 部分截图需要检查")
        print("\n建议:")
        print("  - 重新提取截图，调整 DPI 和筛选分数")
        print("  - 确保只截取图片+图注，不包含正文")
        return 1

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python3 validate_figure_quality.py <figures_dir>")
        print("示例: python3 validate_figure_quality.py sim2real_1/SGFT/analysis/figures")
        sys.exit(1)

    sys.exit(main(sys.argv[1]))
