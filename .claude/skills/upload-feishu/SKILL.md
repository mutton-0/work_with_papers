---
name: upload-feishu
description: 上传文件到飞书云文档：读取上传队列，使用飞书 MCP 工具逐个上传文件，创建对应的文档结构
---

# 飞书云文档上传

处理上传队列中的文件，使用飞书 MCP 工具将本地 md 和 html 文件上传到飞书云文档，并创建与本地路径对应的文档结构。

## 功能

- 读取上传队列文件（`.feishu_upload_queue.json`）
- **智能处理图片**：提取关键Figure并转换为HTML ⭐新增
- **HTML复制粘贴方式**：生成可直接粘贴到飞书的HTML文件 ⭐推荐
- 创建与本地路径对应的飞书文档结构
- 更新上传状态和记录飞书文档链接
- 生成上传报告
- **自动发送飞书通知**：上传完成后立即发送包含文档链接的消息

## 使用方式

### 方式 1: 直接调用 skill（推荐）

```
/upload-feishu
```

**执行流程**：
1. 检查是否存在上传队列文件
2. 读取队列中的待上传文件列表
3. **智能提取PDF图片**（使用 `extract_key_figures.py`）
4. **转换为HTML**（图片嵌入，使用 `md_to_feishu_html.py`）
5. **自动打开浏览器**，准备复制粘贴
6. **用户操作**：在浏览器中 Ctrl+A → Ctrl+C，在飞书中 Ctrl+V
7. 更新上传状态
8. **发送飞书通知消息**（可选）
9. 生成上传报告

### 方式 2: 与 task_auto 结合使用

当执行 `task_auto -upload` 时，会自动触发此 skill。

## 上传流程（HTML复制粘贴方式）⭐推荐

### 步骤 0: 图片提取（自动）

对于包含论文分析的目录，首先提取关键Figure：

```bash
# 智能提取关键Figure（自动识别framework/architecture等关键词）
python3 scripts/extract_key_figures.py \
    论文目录/download_ref/*.pdf \
    论文目录/analysis/figures \
    200 \
    15
```

**输出**：
- `figures/figure1.png` - 主架构图
- `figures/figure2.png` - 详细框架图
- `figures/figure3.png` - 其他重要Figure
- `figures/figures_index.md` - Figure索引

**特点**：
- ✅ 只提取包含"framework/architecture"等关键词的Figure
- ✅ 自动去重（同一Figure选最佳版本）
- ✅ 精确截取（图片+图注）
- ✅ 智能评分（根据关键词和图注长度）

### 步骤 1: 读取上传队列

```json
// .feishu_upload_queue.json
[
  {
    "id": 1,
    "file_path": "task_1_vla/InternVL3/analysis/InternVL3.md",
    "doc_path": "work_with_paper/task_1_vla/InternVL3/analysis",
    "doc_name": "InternVL3",
    "file_type": "md",
    "status": "pending",
    "added_at": "2026-02-28T10:00:00"
  }
]
```

### 步骤 2: 转换为HTML（自动嵌入图片）

```bash
# 转换Markdown为HTML，自动嵌入图片为Base64
python3 scripts/md_to_feishu_html.py \
    论文目录/analysis/论文.md \
    论文目录/analysis/论文_feishu.html
```

**输出**：
- 包含嵌入图片的HTML文件
- 美观的样式（飞书友好）
- 自动在浏览器中打开

**特点**：
- ✅ 图片自动转Base64嵌入HTML
- ✅ HTML中Base64完全支持（不同于MD）
- ✅ 飞书完美支持HTML粘贴
- ✅ 格式全保留（标题、表格、代码块）

### 步骤 3: 复制粘贴到飞书（手动，10秒）

**浏览器操作**：
1. HTML文件已自动打开
2. 按 `Cmd+A` (macOS) 或 `Ctrl+A` (Windows/Linux) 全选
3. 按 `Cmd+C` 或 `Ctrl+C` 复制

**飞书操作**：
1. 打开飞书，创建新文档或打开已有文档
2. 按 `Cmd+V` 或 `Ctrl+V` 粘贴
3. 完成！✨ 图片和格式完美显示

**效果验证**：
- ✅ 图片正常显示
- ✅ 标题层级正确
- ✅ 表格格式完整
- ✅ 代码块高亮
- ✅ 公式正确渲染

### 步骤 4: 创建飞书文档结构

**本地路径**：`work_with_paper/task_1_vla/No1_InternVL3-78B/analysis/InternVL3-78B.md`

**飞书结构**：
```
个人文档/
└── work_with_paper/              # 文件夹
    └── task_1_vla/               # 文件夹
        └── No1_InternVL3-78B/    # 文件夹
            └── analysis/          # 文件夹
                └── InternVL3-78B  # 文档（粘贴内容）
```

**手动创建步骤**：
1. 在飞书中创建对应的文件夹结构
2. 在最终文件夹中创建新文档
3. 粘贴HTML内容
4. 重命名文档为论文名称

### 步骤 5: 记录上传结果

手动记录上传的文档链接：

```bash
# 更新上传日志
python3 scripts/feishu_uploader.py update \
    --file "task_1_vla/InternVL3/analysis/InternVL3.md" \
    --url "https://my.feishu.cn/docx/xxx" \
    --status "completed"
```

### 步骤 4: 更新上传状态

上传成功后，更新队列文件：

```json
{
  "id": 1,
  "status": "completed",
  "uploaded_at": "2026-02-28T10:05:00",
  "feishu_url": "https://my.feishu.cn/docx/VO56dZd89oeHabxWzb9cLMr9nic"
}
```

### 步骤 5: 记录上传日志

保存到 `.feishu_upload_log.json`：

```json
[
  {
    "id": 1,
    "file_path": "task_1_vla/InternVL3/analysis/InternVL3.md",
    "doc_name": "InternVL3",
    "doc_path": "work_with_paper/task_1_vla/InternVL3/analysis",
    "feishu_url": "https://my.feishu.cn/docx/VO56dZd89oeHabxWzb9cLMr9nic",
    "uploaded_at": "2026-02-28T10:05:00",
    "status": "completed"
  }
]
```

## 执行逻辑

当用户调用 `/upload-feishu` 时：

1. **检查队列文件**：
   ```python
   if not os.path.exists(".feishu_upload_queue.json"):
       print("没有待上传的文件")
       return
   ```

2. **读取队列**：
   ```python
   with open(".feishu_upload_queue.json", "r") as f:
       queue = json.load(f)

   pending_tasks = [t for t in queue if t["status"] == "pending"]
   ```

3. **逐个上传**：
   ```python
   for task in pending_tasks:
       file_path = task["file_path"]
       doc_name = task["doc_name"]

       # 读取文件内容
       with open(file_path, "r") as f:
           content = f.read()

       # 调用飞书 MCP 上传
       result = mcp__lark-mcp__docx_builtin_import({
           "data": {
               "file_name": doc_name,
               "markdown": content
           },
           "useUAT": false
       })

       # 更新状态
       task["status"] = "completed"
       task["uploaded_at"] = datetime.now().isoformat()
       task["feishu_url"] = result["url"]
   ```

4. **保存更新**：
   ```python
   with open(".feishu_upload_queue.json", "w") as f:
       json.dump(queue, f, indent=2)

   # 追加到上传日志
   with open(".feishu_upload_log.json", "a") as f:
       json.dump(uploaded_tasks, f, indent=2)
   ```

5. **生成报告**：
   ```
   ✅ 上传完成！

   成功上传: 3 个文件
   失败: 0 个文件

   上传的文档：
   1. InternVL3 → https://my.feishu.cn/docx/xxx
   2. CLIP → https://my.feishu.cn/docx/yyy
   3. DINOv2 → https://my.feishu.cn/docx/zzz
   ```

### 步骤 6: 发送飞书通知 ⭐新增

上传完成后，自动发送飞书消息通知用户，包含所有文档链接。

#### 6.1 读取通知配置

```python
import json
from datetime import datetime

# 读取飞书通知配置
try:
    with open('.feishu_config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)

    if not config.get('notification', {}).get('enabled', False):
        print("⚠️  飞书通知功能未启用")
        return

    receive_id = config['notification']['receive_id']
    receive_id_type = config['notification']['receive_id_type']
except FileNotFoundError:
    print("⚠️  未找到飞书配置文件 .feishu_config.json，跳过通知")
    return
```

#### 6.2 构建通知消息内容

```python
# 收集上传成功的文档
uploaded_docs = [task for task in queue if task['status'] == 'completed']
failed_docs = [task for task in queue if task['status'] == 'failed']

# 构建文档列表（Markdown 格式）
doc_list = "\n\n".join([
    f"**{i+1}. {doc['doc_name']}**\n[点击查看]({doc['feishu_url']})"
    for i, doc in enumerate(uploaded_docs)
])

# 构建失败列表（如果有）
failed_list = "\n\n".join([
    f"❌ **{doc['doc_name']}**\n错误: {doc.get('error', '未知错误')}"
    for doc in failed_docs
]) if failed_docs else ""
```

#### 6.3 调用飞书消息 API

```javascript
// 使用飞书 MCP 工具发送卡片消息
mcp__lark-mcp__im_v1_message_create({
  data: {
    receive_id: receive_id,  // 从配置文件读取
    msg_type: "interactive",
    content: JSON.stringify({
      config: {
        wide_screen_mode: true
      },
      header: {
        title: {
          tag: "plain_text",
          content: "📄 文档上传完成"
        },
        template: failed_docs.length > 0 ? "orange" : "green"
      },
      elements: [
        {
          tag: "div",
          text: {
            tag: "lark_md",
            content: `**成功: ${uploaded_docs.length} 个 | 失败: ${failed_docs.length} 个**`
          }
        },
        {
          tag: "hr"
        },
        {
          tag: "div",
          text: {
            tag: "lark_md",
            content: doc_list
          }
        },
        // 如果有失败的文档，显示失败列表
        ...(failed_docs.length > 0 ? [
          { tag: "hr" },
          {
            tag: "div",
            text: {
              tag: "lark_md",
              content: failed_list
            }
          }
        ] : []),
        {
          tag: "hr"
        },
        {
          tag: "note",
          elements: [
            {
              tag: "plain_text",
              content: `上传时间: ${new Date().toLocaleString('zh-CN', {timeZone: 'Asia/Shanghai'})}`
            }
          ]
        }
      ]
    })
  },
  params: {
    receive_id_type: receive_id_type
  }
})
```

#### 6.4 处理通知结果

```python
# 记录通知状态
notification_log = {
    "sent_at": datetime.now().isoformat(),
    "recipient": receive_id,
    "doc_count": len(uploaded_docs),
    "failed_count": len(failed_docs),
    "status": "success",  # 或 "failed"
    "message_id": result.get("message_id")
}

# 追加到通知日志
try:
    with open('.feishu_notification_log.json', 'r', encoding='utf-8') as f:
        logs = json.load(f)
except FileNotFoundError:
    logs = []

logs.append(notification_log)

with open('.feishu_notification_log.json', 'w', encoding='utf-8') as f:
    json.dump(logs, f, indent=2, ensure_ascii=False)

print(f"✅ 飞书通知已发送: Message ID = {result.get('message_id')}")
```

#### 6.5 通知消息示例

用户将收到的飞书消息：

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📄 文档上传完成
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
成功: 3 个 | 失败: 0 个

1. Data-Scaling-Laws
   点击查看 →

2. DriveVLA-W0
   点击查看 →

3. SGFT
   点击查看 →
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
上传时间: 2026-03-03 21:15:30
```

#### 6.6 通知配置要求

**必需文件**: `.feishu_config.json`

```json
{
  "notification": {
    "enabled": true,
    "receive_id": "ou_58d0096798aaa99071c5ba494c10f721",
    "receive_id_type": "open_id"
  }
}
```

如果配置文件不存在或 `enabled` 为 `false`，将跳过通知步骤。

## 错误处理

### 授权失败

如果飞书授权失败，会提示用户完成 OAuth 授权：

```
❌ 授权失败：当前 user_access_token 无效或已过期

请在浏览器中打开以下链接完成授权：
http://localhost:3000/authorize?...

授权完成后，重新执行 /upload-feishu
```

**解决方案**：使用 `useUAT: false`（应用授权），避免用户授权问题。

### 文件不存在

如果队列中的文件不存在：

```
⚠️  跳过：文件不存在
文件路径: task_1_vla/InternVL3/analysis/InternVL3.md
```

### 上传失败

如果上传失败，记录错误并继续：

```
❌ 上传失败：task_1_vla/InternVL3/analysis/InternVL3.md
错误信息: Network timeout

继续处理下一个文件...
```

## 管理命令

### 查看上传队列

```bash
python3 scripts/feishu_uploader.py show
```

输出：
```
📋 上传队列 (共 3 个任务)

ID   状态       文件路径                                     飞书路径
------------------------------------------------------------
1    ⏳ pending  task_1_vla/InternVL3/analysis/InternVL3.md  work_with_paper/task_1_vla/InternVL3/analysis/InternVL3
2    ⏳ pending  task_1_vla/CLIP/analysis/CLIP.md            work_with_paper/task_1_vla/CLIP/analysis/CLIP
3    ✅ completed task_1_vla/DINOv2/analysis/DINOv2.md       work_with_paper/task_1_vla/DINOv2/analysis/DINOv2

📊 统计: 待上传 2 | 已完成 1 | 失败 0
```

### 清空队列

```bash
python3 scripts/feishu_uploader.py clear
```

### 手动添加文件

```bash
python3 scripts/feishu_uploader.py add task_1_vla/InternVL3/analysis/InternVL3.md
```

## 完整示例流程

### 示例 1: 上传单个论文分析（完整流程）⭐

```bash
# 用户操作：上传InternVLA-A1分析到飞书

用户: /upload-feishu

Claude:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 读取上传队列
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

找到 1 个待上传文件:
1. 0228_internvla_a1/InternVLA-A1/analysis/InternVLA-A1.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🖼️  步骤1: 提取关键Figure
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

正在智能提取PDF图片...

✅ 完成！提取3个关键Figure:
   - Figure 1: 整体架构图
   - Figure 2: Framework详细图 ⭐
   - Figure 3: Generation Expert架构

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 步骤2: 转换为HTML
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

正在生成飞书友好的HTML...

✅ 转换完成！
   - 3张图片已嵌入 (1.78MB)
   - 文件: InternVLA-A1_feishu.html
   - 已自动在浏览器中打开

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📤 步骤3: 复制粘贴到飞书（需要你手动操作）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

请在浏览器中执行：
1. 按 Cmd+A (全选)
2. 按 Cmd+C (复制)

然后在飞书中：
3. 创建新文档: work_with_paper/task_1_vla/InternVLA-A1/analysis/InternVLA-A1
4. 按 Cmd+V (粘贴)
5. 完成！✨

完成后请告诉我飞书文档的链接，我会记录到上传日志。

用户: [粘贴完成] https://my.feishu.cn/docx/VkxxABCxxx

Claude:
✅ 已记录！
   - InternVLA-A1 → https://my.feishu.cn/docx/VkxxABCxxx
   - 更新时间: 2026-03-03 21:50:00

上传日志已保存到 .feishu_upload_log.json
```

### 示例 2: 批量上传多个论文

```bash
用户: /upload-feishu

Claude:
找到 3 个待上传文件，正在批量处理...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
处理 [1/3]: InternVLA-A1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ 提取3个Figure
✅ 生成HTML (2.5MB)
✅ 已在浏览器打开

请复制粘贴到飞书...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
处理 [2/3]: CLIP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ 提取2个Figure
✅ 生成HTML (1.8MB)
✅ 已在浏览器打开

请复制粘贴到飞书...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
处理 [3/3]: DINOv2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ 提取4个Figure
✅ 生成HTML (3.2MB)
✅ 已在浏览器打开

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 批量处理完成
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

共处理 3 个文档，请逐个复制粘贴到飞书。

完成后可以使用以下命令记录链接：
  python3 scripts/feishu_uploader.py update-batch
```

### 示例 2: 与 task_auto 结合

```bash
# 分析论文并上传
/task_auto -link {url1,url2,url3} -dir task_1_vla -upload

# 流程：
# 1. 下载论文
# 2. 生成分析文件
# 3. 自动调用 /upload-feishu
# 4. 上传到飞书
```

### 示例 3: 批量上传历史文件

```bash
# 扫描整个目录
python3 scripts/feishu_uploader.py scan task_1_vla

# 查看队列
python3 scripts/feishu_uploader.py show

# 执行上传
/upload-feishu
```

## 注意事项

1. **授权模式**：
   - 推荐使用 `useUAT: false`（应用授权）
   - 避免用户授权的复杂流程
   - 确保飞书应用配置正确

2. **文档权限**：
   - 上传的文档默认为私有
   - 可在飞书中手动设置共享权限
   - 支持后续通过 API 设置权限

3. **路径映射**：
   - 本地路径完整映射到飞书
   - 保持目录结构一致
   - 便于查找和管理

4. **重复上传**：
   - 相同文件名会创建新文档
   - 不会覆盖已有文档
   - 建议在队列中去重

5. **文件大小限制**：
   - 单个文档最大 20MB
   - Markdown 文件通常不会超过
   - HTML 文件可能较大，需注意

## 预计时间

- 单个文件上传: 1-2 秒
- 10 个文件: 约 20 秒
- 50 个文件: 约 2 分钟

## 🎯 完整工作流程（带图片）⭐⭐⭐⭐⭐

### 流程概览

```
分析论文 → 提取Figure → 转换HTML → 复制粘贴到飞书
   ↓           ↓           ↓             ↓
 task_auto  智能识别    图片嵌入      完美显示
           framework    Base64
```

### 详细步骤

#### 步骤1：分析论文（使用task_auto）

```bash
/task_auto -link {url} -dir task_1_vla
```

生成：
- `task_1_vla/Paper-Name/analysis/Paper-Name.md`
- `task_1_vla/Paper-Name/download_ref/*.pdf`

#### 步骤2：智能提取Figure（自动）

```bash
cd task_1_vla/Paper-Name/analysis

# 提取关键架构图（自动识别framework/architecture关键词）
python3 ../../../../scripts/extract_key_figures.py \
    ../download_ref/*.pdf \
    figures \
    200 \
    15
```

**输出**：
- `figures/figure1.png` - 整体架构
- `figures/figure2.png` - Framework详细图 ⭐
- `figures/figure3.png` - 其他关键Figure
- `figures/figures_index.md` - 索引

**质量验证**：
- ✅ Figure 2 是否包含"Framework"架构图
- ✅ 图片清晰，图注完整
- ✅ 无多余文字

#### 步骤3：补充公式和参考文献（可选，手动5分钟）

如果需要包含公式和参考文献截图：

```bash
# 打开PDF
open ../download_ref/*.pdf

# 使用系统截图工具（macOS: Cmd+Shift+4）截取：
# - 关键公式 → equation1.png, equation2.png ...
# - 重要参考文献 → reference8.png, reference15.png ...

# 保存到 figures/ 目录
```

**截图技巧**：
- **公式**：只截取公式本身+编号，不要周围文字
- **参考文献**：只截取单条文献，从编号到结束

#### 步骤4：转换为HTML（自动）

```bash
python3 ../../../../scripts/md_to_feishu_html.py Paper-Name.md
```

**输出**：
- `Paper-Name.html` - 包含Base64图片的HTML
- 自动在浏览器中打开
- 显示操作提示

**转换统计**：
```
✅ 转换完成！
   - 图片嵌入: 3张Figure + 4张Equation + 6张Reference
   - 文件大小: 5.64MB
   - 格式: HTML with Base64 images
```

#### 步骤5：复制粘贴到飞书（手动10秒）

**浏览器操作**：
1. Cmd+A (全选)
2. Cmd+C (复制)

**飞书操作**：
1. 创建新文档（按照路径结构）
2. Cmd+V (粘贴)
3. 验证图片显示
4. 完成！✨

#### 步骤6：记录上传（可选）

```bash
# 告诉Claude文档链接
用户: 已上传到 https://my.feishu.cn/docx/xxx

Claude:
✅ 已记录到上传日志
```

---

## 🛠️ 工具清单

### 核心工具

| 工具 | 功能 | 路径 | 质量 |
|------|------|------|------|
| **extract_key_figures.py** | 智能Figure提取 | scripts/ | ✅ 完美 |
| **md_to_feishu_html.py** | MD→HTML+Base64 | scripts/ | ✅ 完美 |
| **screenshot_pdf.sh** | 手动指定页码截图 | scripts/ | ✅ 灵活 |

### 辅助工具

| 工具 | 功能 | 备注 |
|------|------|------|
| extract_paper_elements.py | 通用元素提取 | 自动提取，精度待优化 |
| extract_figures_smart.py | 智能Figure提取（旧版） | 已被extract_key_figures替代 |
| extract_pdf_figures.py | 简单PDF提取 | 基础功能 |

---

## 📊 实测效果

### InternVLA-A1论文测试

**提取结果**：
- ✅ Figure 1: 三大模块概览（620KB）
- ✅ Figure 2: Framework架构（500KB）⭐ 完美！
- ✅ Figure 3: Generation Expert（360KB）
- ✅ Table 1-3: 配置和性能表
- ⚠️ Equation 1-4: 已提取但区域偏大
- ⚠️ Reference: 需要手动截取单条

**HTML转换**：
- ✅ 10张图片成功嵌入
- ✅ 文件大小：5.64MB
- ✅ 自动打开浏览器
- ✅ 复制粘贴到飞书完美显示

**总耗时**：
- 自动提取Figure: 30秒
- 转换HTML: 10秒
- 复制粘贴: 10秒
- **总计**: 约1分钟

---

## 📋 检查清单

上传前检查：
- [ ] PDF已下载
- [ ] MD文档已生成
- [ ] Figure已提取（至少有主架构图）
- [ ] HTML已生成
- [ ] 浏览器已打开HTML

飞书粘贴后检查：
- [ ] 图片正常显示（非空白）
- [ ] 图片位置正确
- [ ] 标题层级正确
- [ ] 表格格式完整
- [ ] 中文显示正常

---

## 🚀 下一步改进

### 短期（已实现）
- ✅ 智能Figure提取
- ✅ HTML复制粘贴方案
- ✅ 工具文档完善

### 中期（计划）
- ⏭️ 公式精确定位（OCR或LaTeX检测）
- ⏭️ 参考文献单条提取
- ⏭️ 集成到task_auto -upload

### 长期（探索）
- 📋 完全自动化（无需手动操作）
- 📋 飞书API直接创建文档
- 📋 图片单独上传+引用

---

## 相关文件

- 上传队列: `.feishu_upload_queue.json`
- 上传日志: `.feishu_upload_log.json`
- 通知日志: `.feishu_notification_log.json` ⭐新增
- 飞书配置: `.feishu_config.json`
- Python 脚本: `scripts/feishu_uploader.py`
- Figure提取: `scripts/extract_key_figures.py` ⭐
- HTML转换: `scripts/md_to_feishu_html.py` ⭐
- 文档指南: `docs/UPLOAD_FEISHU_FINAL_GUIDE.md` ⭐
