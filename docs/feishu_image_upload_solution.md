# 飞书云文档图片上传解决方案

## 问题描述

在将包含图片的 Markdown 文档上传到飞书时，需要同时上传图片并确保在飞书文档中正确显示。

---

## 📊 方案对比

| 方案 | 实现难度 | 显示效果 | 维护成本 | 推荐度 |
|------|---------|---------|---------|--------|
| 方案 1: Base64 嵌入 | ⭐ 简单 | ✅ 优秀 | ⭐ 低 | ⭐⭐⭐⭐⭐ |
| 方案 2: 飞书图片 API | ⭐⭐ 中等 | ✅ 优秀 | ⭐⭐ 中等 | ⭐⭐⭐⭐ |
| 方案 3: 富文本转换 | ⭐⭐⭐ 复杂 | ✅ 完美 | ⭐⭐⭐ 高 | ⭐⭐⭐ |

---

## ⭐ 方案 1：Base64 图片嵌入（推荐）

### 原理
将本地图片转换为 Base64 编码，直接嵌入 Markdown 中，无需额外上传步骤。

### 实现步骤

#### 步骤 1: 创建图片处理脚本

```python
#!/usr/bin/env python3
"""
convert_images_to_base64.py
将 Markdown 中的本地图片引用转换为 Base64 编码
"""

import re
import base64
from pathlib import Path

def image_to_base64(image_path):
    """将图片转换为 Base64 编码"""
    with open(image_path, 'rb') as f:
        image_data = f.read()

    # 检测图片类型
    ext = Path(image_path).suffix.lower()
    mime_types = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.gif': 'image/gif',
        '.svg': 'image/svg+xml'
    }
    mime_type = mime_types.get(ext, 'image/png')

    # 转换为 Base64
    base64_str = base64.b64encode(image_data).decode('utf-8')

    return f"data:{mime_type};base64,{base64_str}"

def convert_markdown_images(md_content, md_file_path):
    """
    转换 Markdown 中的图片引用

    Args:
        md_content: Markdown 文本内容
        md_file_path: Markdown 文件路径（用于解析相对路径）

    Returns:
        转换后的 Markdown 内容
    """
    md_dir = Path(md_file_path).parent

    # 匹配图片引用：![alt](path)
    pattern = r'!\[(.*?)\]\((.*?)\)'

    def replace_image(match):
        alt_text = match.group(1)
        image_path = match.group(2)

        # 跳过已经是 URL 的图片
        if image_path.startswith(('http://', 'https://', 'data:')):
            return match.group(0)

        # 解析相对路径
        abs_image_path = (md_dir / image_path).resolve()

        if not abs_image_path.exists():
            print(f"⚠️  图片不存在: {image_path}")
            return match.group(0)

        # 检查文件大小（飞书可能有限制）
        size_mb = abs_image_path.stat().st_size / (1024 * 1024)
        if size_mb > 5:  # 超过 5MB
            print(f"⚠️  图片过大 ({size_mb:.1f}MB): {image_path}，跳过")
            return match.group(0)

        # 转换为 Base64
        try:
            base64_data = image_to_base64(abs_image_path)
            print(f"✓ 转换: {image_path} ({size_mb:.2f}MB)")
            return f"![{alt_text}]({base64_data})"
        except Exception as e:
            print(f"❌ 转换失败: {image_path} - {e}")
            return match.group(0)

    # 替换所有图片引用
    converted_md = re.sub(pattern, replace_image, md_content)

    return converted_md

def process_markdown_file(md_file_path, output_path=None):
    """
    处理单个 Markdown 文件

    Args:
        md_file_path: 输入的 Markdown 文件路径
        output_path: 输出路径（如果为 None，则覆盖原文件）
    """
    md_path = Path(md_file_path)

    if not md_path.exists():
        print(f"❌ 文件不存在: {md_file_path}")
        return False

    # 读取原始内容
    with open(md_path, 'r', encoding='utf-8') as f:
        original_content = f.read()

    # 转换图片
    print(f"\n处理文件: {md_file_path}")
    converted_content = convert_markdown_images(original_content, md_path)

    # 保存
    output_path = output_path or md_path
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(converted_content)

    print(f"✅ 保存到: {output_path}")
    return True

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("使用方式:")
        print("  python convert_images_to_base64.py <markdown_file> [output_file]")
        print("\n示例:")
        print("  python convert_images_to_base64.py paper.md")
        print("  python convert_images_to_base64.py paper.md paper_feishu.md")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    process_markdown_file(input_file, output_file)
```

#### 步骤 2: 集成到上传流程

修改 `scripts/feishu_uploader.py`，在上传前自动转换图片：

```python
# 在上传前处理图片
if task['file_type'] == 'md':
    # 读取原始内容
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 转换图片为 Base64
    from convert_images_to_base64 import convert_markdown_images
    content = convert_markdown_images(content, file_path)

    # 上传转换后的内容
    result = mcp__lark-mcp__docx_builtin_import({
        "data": {
            "file_name": doc_name,
            "markdown": content
        },
        "useUAT": False
    })
```

### 优点
- ✅ **实现简单**：只需一个 Python 脚本
- ✅ **无额外步骤**：图片随 Markdown 一起上传
- ✅ **自包含**：文档和图片在一起，不依赖外部链接
- ✅ **兼容性好**：大多数 Markdown 渲染器支持 Base64 图片
- ✅ **易于维护**：本地和飞书保持一致

### 缺点
- ⚠️ **文件变大**：Base64 编码会增加约 33% 的大小
- ⚠️ **大图片问题**：单个图片超过 5MB 可能导致文档过大
- ⚠️ **加载速度**：飞书可能需要时间解析大量 Base64 数据

### 适用场景
- ✅ 图片数量少（< 20 张）
- ✅ 图片大小适中（每张 < 2MB）
- ✅ 需要快速实现
- ✅ 文档独立性要求高

---

## 🔧 方案 2：飞书图片 API 上传

### 原理
先上传图片到飞书获取 URL，然后在 Markdown 中引用飞书 URL。

### 实现步骤

#### 步骤 1: 上传图片到飞书

使用飞书的"上传素材"API：

```python
def upload_image_to_feishu(image_path):
    """
    上传图片到飞书

    Returns:
        飞书图片 URL
    """
    # 读取图片
    with open(image_path, 'rb') as f:
        image_data = f.read()

    # 调用飞书 MCP 上传接口
    # 注意：需要使用 drive v1 的文件上传接口
    result = mcp__lark-mcp__drive_v1_file_upload({
        "data": {
            "file_name": Path(image_path).name,
            "file_type": "image",
            "file_content": base64.b64encode(image_data).decode()
        },
        "useUAT": False
    })

    return result['url']
```

#### 步骤 2: 替换 Markdown 中的图片引用

```python
def upload_and_replace_images(md_content, md_file_path):
    """上传图片并替换 Markdown 中的引用"""
    md_dir = Path(md_file_path).parent

    pattern = r'!\[(.*?)\]\((.*?)\)'

    def replace_image(match):
        alt_text = match.group(1)
        image_path = match.group(2)

        # 跳过 URL
        if image_path.startswith(('http://', 'https://')):
            return match.group(0)

        # 解析本地路径
        abs_image_path = (md_dir / image_path).resolve()

        if not abs_image_path.exists():
            return match.group(0)

        # 上传到飞书
        try:
            feishu_url = upload_image_to_feishu(abs_image_path)
            print(f"✓ 上传: {image_path} → {feishu_url}")
            return f"![{alt_text}]({feishu_url})"
        except Exception as e:
            print(f"❌ 上传失败: {image_path} - {e}")
            return match.group(0)

    return re.sub(pattern, replace_image, md_content)
```

### 优点
- ✅ **文件小**：Markdown 文件只包含 URL，体积小
- ✅ **图片复用**：多个文档可以引用同一张图片
- ✅ **大图支持**：支持上传大图片（飞书限制通常是 50MB）
- ✅ **加载快**：飞书 CDN 加速

### 缺点
- ⚠️ **实现复杂**：需要额外的图片上传步骤
- ⚠️ **依赖外部**：图片链接依赖飞书服务
- ⚠️ **权限管理**：需要确保图片链接的访问权限
- ⚠️ **API 限制**：需要考虑飞书 API 的调用频率限制

### 适用场景
- ✅ 图片数量多（> 20 张）
- ✅ 图片大小大（> 2MB）
- ✅ 需要图片复用
- ✅ 对文档大小敏感

---

## 🎨 方案 3：富文本文档转换（最完美）

### 原理
不使用 Markdown 导入，而是创建飞书原生的富文本文档（Docx），直接插入图片。

### 实现步骤

#### 步骤 1: 解析 Markdown 为富文本

```python
def markdown_to_feishu_blocks(md_content, md_file_path):
    """
    将 Markdown 转换为飞书富文本块

    Returns:
        飞书文档块列表
    """
    import markdown
    from bs4 import BeautifulSoup

    # 解析 Markdown
    html = markdown.markdown(md_content, extensions=['extra', 'codehilite'])
    soup = BeautifulSoup(html, 'html.parser')

    blocks = []

    # 遍历 HTML 元素
    for element in soup.find_all(['h1', 'h2', 'h3', 'p', 'img', 'pre']):
        if element.name in ['h1', 'h2', 'h3']:
            # 标题块
            blocks.append({
                "block_type": "heading",
                "heading": {
                    "level": int(element.name[1]),
                    "text": element.get_text()
                }
            })
        elif element.name == 'p':
            # 段落块
            blocks.append({
                "block_type": "text",
                "text": {
                    "text": element.get_text()
                }
            })
        elif element.name == 'img':
            # 图片块
            image_src = element.get('src')

            # 如果是本地图片，先上传
            if not image_src.startswith(('http://', 'https://')):
                abs_path = (Path(md_file_path).parent / image_src).resolve()
                if abs_path.exists():
                    # 上传图片
                    feishu_url = upload_image_to_feishu(abs_path)
                    image_src = feishu_url

            blocks.append({
                "block_type": "image",
                "image": {
                    "token": image_src  # 飞书图片 token
                }
            })
        elif element.name == 'pre':
            # 代码块
            blocks.append({
                "block_type": "code",
                "code": {
                    "language": "plain",
                    "text": element.get_text()
                }
            })

    return blocks
```

#### 步骤 2: 创建飞书文档并插入块

```python
# 创建飞书文档
result = mcp__lark-mcp__docx_v1_document_create({
    "data": {
        "title": doc_name
    }
})

document_id = result['document_id']

# 插入内容块
blocks = markdown_to_feishu_blocks(md_content, md_file_path)

for block in blocks:
    mcp__lark-mcp__docx_v1_block_create({
        "path": {
            "document_id": document_id
        },
        "data": block
    })
```

### 优点
- ✅ **显示完美**：原生飞书文档，所有格式都完美支持
- ✅ **功能强大**：支持飞书的所有富文本特性
- ✅ **用户体验好**：在飞书中查看体验最佳
- ✅ **图片独立**：图片可以单独管理和更新

### 缺点
- ⚠️ **实现复杂**：需要完整的 Markdown → 飞书块的转换
- ⚠️ **API 调用多**：每个块需要单独调用 API
- ⚠️ **维护成本高**：需要处理各种 Markdown 语法
- ⚠️ **速度慢**：创建大文档需要较长时间

### 适用场景
- ✅ 追求完美显示效果
- ✅ 需要利用飞书的协作功能
- ✅ 文档需要频繁更新
- ✅ 团队协作场景

---

## 🎯 推荐方案选择

### 快速实现（大多数情况）
**选择方案 1：Base64 嵌入**

**实施步骤**：
1. 创建 `scripts/convert_images_to_base64.py`
2. 修改 `scripts/feishu_uploader.py`，集成图片转换
3. 在上传队列时自动转换
4. 测试几个文档确认效果

**预计工作量**：1-2 小时

### 专业场景（图片多/文档大）
**选择方案 2：飞书图片 API**

**实施步骤**：
1. 实现飞书图片上传函数
2. 创建图片 URL 缓存机制（避免重复上传）
3. 替换 Markdown 图片引用
4. 记录图片上传日志

**预计工作量**：4-6 小时

### 完美体验（长期项目）
**选择方案 3：富文本转换**

**实施步骤**：
1. 研究飞书文档块 API
2. 实现完整的 Markdown 解析器
3. 实现各种块类型的转换
4. 测试和优化

**预计工作量**：2-3 天

---

## 📝 测试清单

### 测试用例
- [ ] 包含 1-5 张图片的小文档
- [ ] 包含 10+ 张图片的大文档
- [ ] 包含大图片（> 2MB）的文档
- [ ] 图片路径使用相对路径
- [ ] 图片路径使用绝对路径
- [ ] Markdown 中已经是 URL 的图片
- [ ] 图片不存在的情况
- [ ] 图片格式：PNG、JPG、GIF、SVG

### 验证点
- [ ] 飞书文档中图片正常显示
- [ ] 图片清晰度满足要求
- [ ] 上传速度可接受
- [ ] 文档大小合理
- [ ] 本地和飞书文档一致

---

## 🔍 FAQ

### Q1: 飞书支持 Base64 图片吗？
**A**: 支持。飞书的 Markdown 导入功能支持 Base64 格式的图片。

### Q2: 单个文档有大小限制吗？
**A**: 是的，飞书文档建议不超过 20MB。如果包含大量 Base64 图片，建议使用方案 2。

### Q3: 图片上传后会压缩吗？
**A**: 飞书可能会对图片进行压缩。如果需要保留原始质量，建议在 Markdown 中指定图片大小。

### Q4: 可以批量转换多个文档吗？
**A**: 可以。使用以下脚本：
```bash
find task_1_vla -name "*.md" -exec python convert_images_to_base64.py {} \;
```

### Q5: 如何回滚到原始文档？
**A**: 建议在转换前备份：
```bash
python convert_images_to_base64.py paper.md paper_feishu.md
```
保留原始的 `paper.md`，上传转换后的 `paper_feishu.md`。

---

## 下一步行动

1. **立即可做**：实现方案 1（Base64 嵌入）
2. **测试验证**：用 InternVLA-A1 论文测试
3. **文档更新**：更新 upload-feishu SKILL 文档
4. **完善功能**：根据需求逐步实现方案 2/3

---

**创建时间**: 2026-03-03
**最后更新**: 2026-03-03
**维护者**: Claude Code
