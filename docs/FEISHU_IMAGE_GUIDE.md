# 飞书图片导入完整解决方案

## ✅ 最终可行方案

经过多次测试，找到了完美方案：

### 方案：先上传图片 → 替换MD路径 → 导入MD

**流程**：
```
1. 提取Figure和Table → figure1.png, table1.png
2. 上传图片到飞书 → 获取飞书URL
3. 替换MD中的路径 → images/figure1.png 改为飞书URL
4. 导入MD到飞书（调用MCP API）→ 公式自动解析 ✅
5. 完成！图片和公式都正常 ✨
```

---

## 🔧 实现步骤

### 步骤1：准备图片和MD

```bash
# 提取Figure和Table（不要equation和reference）
python3 scripts/extract_key_figures.py \
    论文/download_ref/*.pdf \
    论文/analysis/figures \
    200 15

# 只保留figure*.png和table*.png
```

### 步骤2：上传图片到飞书（获取URL）

**方式A：使用飞书桌面客户端（推荐，最简单）**

1. 打开飞书桌面客户端
2. 创建一个临时文档或聊天
3. 拖拽图片上传
4. 右键图片 → 复制图片链接
5. 获得飞书图片URL：`https://my.feishu.cn/space/api/box/stream/download/asynccode/?code=xxx`

**方式B：使用飞书MCP API（自动化）**

需要调用飞书的上传接口（但MCP工具中可能没有直接的图片上传接口）。

### 步骤3：替换MD中的图片路径

```python
# 读取MD
with open('paper.md', 'r') as f:
    content = f.read()

# 替换图片路径
replacements = {
    'images/figure1.png': 'https://my.feishu.cn/space/api/box/stream/download/asynccode/?code=xxx1',
    'images/figure2.png': 'https://my.feishu.cn/space/api/box/stream/download/asynccode/?code=xxx2',
    'images/table1.png': 'https://my.feishu.cn/space/api/box/stream/download/asynccode/?code=xxx3',
}

for old_path, new_url in replacements.items():
    content = content.replace(old_path, new_url)

# 保存
with open('paper_feishu.md', 'w') as f:
    f.write(content)
```

### 步骤4：导入到飞书

```javascript
mcp__lark-mcp__docx_builtin_import({
  data: {
    file_name: "InternVLA-A1",
    markdown: content  // 包含飞书图片URL的MD
  },
  useUAT: false
})
```

---

## 🎯 半自动化方案（现实可行）

由于图片上传到飞书需要手动操作，我建议**半自动化方案**：

### 一键脚本：prepare_for_feishu_import.sh

```bash
#!/bin/bash
# 一键准备飞书导入文件

# 1. 提取Figure和Table
python3 scripts/extract_key_figures.py paper.pdf figures/

# 2. 生成MD+images目录
bash scripts/prepare_feishu_md.sh analysis/

# 3. 打开images目录
open 论文_feishu/images/

# 4. 提示用户上传图片
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📤 请手动上传图片到飞书："
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "步骤："
echo "  1. 在飞书中创建临时文档"
echo "  2. 拖拽 images/ 中的所有图片到文档"
echo "  3. 右键每张图片 → 复制图片链接"
echo "  4. 填写到 image_urls.txt："
echo ""
echo "     figure1.png=https://my.feishu.cn/space/api/..."
echo "     figure2.png=https://my.feishu.cn/space/api/..."
echo "     table1.png=https://my.feishu.cn/space/api/..."
echo ""
echo "  5. 保存后运行：python3 replace_image_urls.py"
echo ""
```

---

## 💡 我的建议

基于你的测试结果，我建议**简化方案**：

### 最简方案：MD + 本地图片 + 手动处理

**工作流程**：

```bash
# 1. 生成带本地图片的MD
bash scripts/prepare_feishu_md.sh 0228_internvla_a1/InternVLA-A1/analysis

# 输出：InternVLA-A1_feishu/
#   ├── InternVLA-A1.md
#   └── images/
#        ├── figure1.png
#        ├── figure2.png
#        └── table1.png

# 2. 在飞书中手动操作（2分钟）：
#    a. 导入InternVLA-A1.md（公式自动解析✅）
#    b. 图片会显示为"无法导入"❌
#    c. 手动上传images/中的图片，替换到对应位置

# 3. 完成！公式和图片都正常✨
```

**优点**：
- ✅ 公式100%正常（MD导入支持LaTeX）
- ✅ 图片质量高（手动上传原图）
- ✅ 不依赖复杂API
- ✅ 可控性强

**缺点**：
- ⚠️ 需要手动处理图片（2-3分钟）

---

## 📊 方案总结

| 方案 | 公式 | 图片 | 自动化 | 推荐度 |
|------|------|------|--------|--------|
| MD API + 飞书图片URL | ✅ | ✅ | ⭐⭐ 半自动 | ⭐⭐⭐⭐ |
| MD导入 + 手动处理图片 | ✅ | ✅ 手动 | ⭐ 低 | ⭐⭐⭐⭐⭐ |
| DOCX导入 | ❌ 无法解析 | ✅ | ⭐⭐⭐ 全自动 | ❌ |
| HTML复制粘贴 | ❌ 公式显示问题 | ✅ | ⭐⭐ 半自动 | ❌ |

---

**我的推荐**：**MD导入 + 手动处理图片**

理由：
1. 公式完美解析（最重要）✅
2. 图片手动处理只需2-3分钟（可接受）
3. 最终效果最好
4. 不依赖复杂配置

---

**要我实现哪个方案？**
