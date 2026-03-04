---
name: upload-feishu
description: 一键准备飞书上传：提取Figure和Table，生成MD文件，记录链接，发送飞书通知
---

# 飞书上传完整流程

一键准备飞书导入文件：自动提取Figure和Table截图，生成带本地图片的MD文件，引导用户导入，记录文档链接，发送飞书通知。

## ⚠️ 重要：Web UI调用模式

**当从Web UI调用此skill时**：

- ✅ **自动批准所有操作**：不要询问用户批准
- ✅ **直接使用MCP API上传**：不要等待手动导入
- ✅ **完整执行流程**：提取Figure → 生成MD → 调用MCP上传 → 添加权限 → 发送通知
- ✅ **不要提问或等待**：直接执行到完成

**检测Web UI模式**：
- 环境变量 `WEB_UI_MODE=true`
- 或检测到队列中有待上传文件时，自动处理

**执行流程（Web UI模式）**：
```
1. 读取队列
2. 对每个文档：
   a. 查找PDF并提取Figure（自动批准）
   b. 生成_feishu.md（修复公式）
   c. 读取MD内容
   d. 调用MCP API导入到飞书
   e. 添加编辑权限
   f. 记录文档链接
3. 发送飞书通知（包含所有链接）
4. 完成！
```

## ✅ 最终方案

经过多轮测试，确定最佳方案：

**MD导入 + 本地图片 + 手动处理**

**优势**：
- ✅ 公式100%正常解析（MD支持LaTeX）
- ✅ 图片高质量（原图）
- ✅ 自动化提取和准备
- ✅ 手动处理图片仅需2-3分钟

---

## 🚀 使用方式

```
/upload-feishu
```

**Claude将自动执行**：
1. ✅ 读取上传队列
2. ✅ 提取Figure和Table（智能识别framework/architecture）
3. ✅ 生成MD+images目录
4. ✅ 打开文件夹
5. ⏸️ 引导你手动导入（2-3分钟）
6. ✅ 记录文档链接
7. ✅ 发送飞书通知 📨

---

## 📋 执行流程

### 步骤1：准备文件（自动）

```bash
# Claude执行
python3 scripts/prepare_feishu_md.sh <analysis_dir>
```

**输出**：
```
<Paper>_feishu/
├── <Paper>.md        # MD文件（LaTeX公式保留）
└── images/
    ├── figure1.png   # 只包含Figure和Table
    ├── figure2.png
    └── table1.png
```

### 步骤2：飞书导入（手动，2分钟）

**你需要做的**：

1. **创建飞书文档**：
   - 在飞书中按路径创建：`work_with_paper/task_1_vla/Paper/analysis/Paper`

2. **复制MD内容**：
   - 打开 `Paper_feishu/Paper.md`
   - Cmd+A → Cmd+C
   - 在飞书文档中 Cmd+V
   - ✅ 公式会自动渲染

3. **手动上传图片**（逐个替换）：
   - 找到MD中的图片占位符（显示为"无法导入"）
   - 点击占位符 → 上传图片 → 选择对应的 `images/figureX.png`
   - 重复直到所有图片上传完成

4. **验证效果**：
   - ✅ 公式正常显示
   - ✅ 图片正常显示

5. **复制文档链接**

### 步骤3：记录并通知（自动）

**告诉Claude文档链接**：
```
已完成：https://my.feishu.cn/docx/VkxxABCxxx
```

**Claude会**：
1. ✅ 记录到 `.feishu_upload_log.json`
2. ✅ 调用飞书MCP发送通知消息
3. ✅ 生成完成报告

---

## 📨 飞书通知消息

上传完成后，你会收到飞书消息：

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📄 文档上传完成
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

成功上传: 3 个文档

1. InternVLA-A1
   [点击查看](https://my.feishu.cn/docx/xxx)

2. CLIP
   [点击查看](https://my.feishu.cn/docx/yyy)

3. DINOv2
   [点击查看](https://my.feishu.cn/docx/zzz)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
上传时间: 2026-03-04 15:30:00
```

---

## 🤖 Claude执行指导

当用户调用 `/upload-feishu` 时：

### 阶段1：准备文件

```bash
# 1. 读取队列
pending = load_queue()

# 2. 对每个文件：
for task in pending:
    # a. 查找PDF
    pdf_path = find_pdf(task['file_path'])

    # b. 提取Figure和Table
    python3 scripts/extract_key_figures.py \
        {pdf_path} \
        {analysis_dir}/figures \
        200 15

    # c. 生成feishu目录
    bash scripts/prepare_feishu_md.sh {analysis_dir}

    # d. 打开文件夹
    open {paper}_feishu/
```

### 阶段2：引导用户

**向用户说明**：

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📤 飞书导入指南 [1/3: Paper名称]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

已准备好：
  📄 MD文件: Paper_feishu/Paper.md
  🖼️  图片: 3张Figure + 2张Table
  📁 文件夹已打开

请在飞书中操作（2分钟）：

1️⃣  创建文档：
   路径: work_with_paper/task_1_vla/Paper/analysis/Paper

2️⃣  复制MD内容：
   - 打开 Paper_feishu/Paper.md
   - Cmd+A → Cmd+C
   - 飞书文档中 Cmd+V
   - ✅ 公式会自动渲染

3️⃣  手动上传图片：
   - 找到图片占位符（"无法导入"）
   - 点击 → 上传图片 → 选择 images/figure1.png
   - 重复处理所有图片

4️⃣  验证完成：
   - ✅ 公式正常
   - ✅ 图片正常

5️⃣  完成后，告诉我文档链接
```

### 阶段3：记录链接

```python
# 用户提供链接
用户: 已完成 https://my.feishu.cn/docx/VkxxABCxxx

# Claude记录
log = {
    "doc_name": "Paper",
    "feishu_url": url,
    "uploaded_at": datetime.now().isoformat()
}

# 保存到日志
save_to_log(log)

# 确认
Claude: ✅ 已记录！Paper → https://my.feishu.cn/docx/VkxxABCxxx

# 继续处理下一个文档...
```

### 阶段4：发送飞书通知

所有文档处理完成后：

```python
# 读取配置
config = load_config('.feishu_config.json')

if config['notification']['enabled']:
    # 构建消息内容
    doc_list = "\n\n".join([
        f"**{i+1}. {doc['doc_name']}**\n[点击查看]({doc['feishu_url']})"
        for i, doc in enumerate(uploaded_docs)
    ])

    # 调用飞书MCP发送消息
    mcp__lark-mcp__im_v1_message_create({
        data: {
            receive_id: config['notification']['receive_id'],
            msg_type: "interactive",
            content: JSON.stringify({
                header: {
                    title: { content: "📄 文档上传完成" },
                    template: "green"
                },
                elements: [{
                    tag: "div",
                    text: {
                        tag: "lark_md",
                        content: f"**成功上传: {len(uploaded_docs)} 个文档**\n\n{doc_list}"
                    }
                }]
            })
        },
        params: {
            receive_id_type: config['notification']['receive_id_type']
        }
    })
```

---

## 🛠️ 核心工具

| 工具 | 功能 | 路径 |
|------|------|------|
| **extract_key_figures.py** | 提取Figure和Table | scripts/ |
| **prepare_feishu_md.sh** | 生成MD+images目录 | scripts/ |
| feishu_uploader.py | 队列管理 | scripts/ |

---

## 📝 飞书配置

创建 `.feishu_config.json`：

```json
{
  "notification": {
    "enabled": true,
    "receive_id": "ou_YOUR_OPEN_ID",
    "receive_id_type": "open_id"
  }
}
```

**获取open_id**（Claude可以帮你）：
```javascript
mcp__lark-mcp__contact_v3_user_batchGetId({
  data: { emails: ["your.email@company.com"] }
})
```

---

## ⏱️ 时间估算

| 步骤 | 时间 | 说明 |
|------|------|------|
| Claude准备文件 | 30秒 | 自动 |
| 你手动导入 | 2-3分钟 | 每个文档 |
| Claude发送通知 | 5秒 | 自动 |
| **总计** | **3分钟** | **每个文档** |

---

## 📊 完整示例

```
用户: /upload-feishu

Claude:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 读取上传队列
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
找到 2 个待上传文件

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🖼️  准备 [1/2]: InternVLA-A1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[执行提取和准备...]
✅ 已生成: InternVLA-A1_feishu/
   - InternVLA-A1.md (16KB)
   - images/ (3张Figure + 3张Table)
   - 文件夹已打开

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📤 请在飞书中导入
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. 创建文档：work_with_paper/...
2. 复制MD内容并粘贴（公式自动渲染）
3. 手动上传images/中的图片
4. 完成后告诉我链接

用户: 已完成 https://my.feishu.cn/docx/VkxxABCxxx

Claude: ✅ 已记录！

[处理第2个文档...]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📨 发送飞书通知
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[调用MCP发送消息...]
✅ 通知已发送！

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ 全部完成！
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
上传: 2个文档
通知: 已发送
```

---

## 相关文件

- 队列: `.feishu_upload_queue.json`
- 日志: `.feishu_upload_log.json`
- 配置: `.feishu_config.json`
- 提取工具: `scripts/extract_key_figures.py`
- 准备工具: `scripts/prepare_feishu_md.sh`

---

**预计时间**: 每个文档3分钟（自动30秒 + 手动2分钟）
