---
name: task_auto
description: 自动分析论文：输入单个或多个 PDF 链接，自动下载、创建目录结构并生成分析报告，文件夹名称自动从论文标题提取关键词
---

# 自动论文分析

自动化论文处理流程：接收单个或多个 PDF 链接，下载论文，自动提取论文标题关键词作为文件夹名称，创建标准化目录结构，并辅助生成完整的分析报告。

## 功能

- 支持单个或批量 PDF 链接输入
- 自动从 arXiv 提取论文标题
- 自动提取关键词作为文件夹名称
- 自动创建标准化目录结构
- 批量下载 PDF 到指定目录
- 辅助生成阅读笔记 (analysis/after_read_paper.md)
- 辅助生成架构流程图 (analysis/analyse.html)

## 使用方式

当用户调用 `/task_auto` 时，支持三种调用格式：

### 方式 1: 简化参数格式（推荐）⭐

用户可以直接使用命令行参数格式：

```
/task_auto -link {url1,url2,url3} -dir task_1_vla
```

执行命令：
```bash
bash scripts/run_task_auto_simple.sh -link {url1,url2,url3} -dir <task_dir>
```

**特点：**
- 最简洁的输入方式
- 直接从 PDF URL 提取文件名作为文件夹名
- 支持花括号包裹链接列表
- 自动截断过长的名称（限制 50 字符）

### 方式 2: 交互式输入

1. 询问用户以下信息：
   - PDF 链接（支持多个，用换行或逗号分隔）
   - 目标任务目录（task_1_vla / task_2_encoder / task_3_train_process）

2. 根据输入链接数量选择执行方式：

   **单个链接（需要指定文件夹名称）：**
   ```bash
   bash scripts/run_task_auto.sh "<pdf_url>" "<model_name>" "<task_dir>"
   ```

   **多个链接（自动提取关键词）：**
   ```bash
   bash scripts/run_task_auto_batch.sh "<task_dir>" "<pdf_url1>" "<pdf_url2>" "<pdf_url3>" ...
   ```

### 方式 3: 直接识别

当用户使用类似以下格式时，自动识别并执行：

```
/task_auto -link https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324 -dir task_1_vla
```

## 执行步骤

### 单个论文模式

1. **收集信息**
   - PDF 链接
   - 文件夹名称（手动指定）
   - 目标任务目录

2. **创建目录结构并下载**

### 批量论文模式

1. **收集信息**
   - 多个 PDF 链接
   - 目标任务目录

2. **自动处理每篇论文**
   - 从 arXiv API 提取论文标题
   - 提取关键词作为文件夹名称（3-4个单词）
   - 创建目录结构
   - 下载 PDF

3. **生成的目录结构**
   ```
   <task_dir>/<auto-extracted-keywords>/
   ├── .claude/
   │   └── SKILL.md         # 执行指导
   ├── download_ref/
   │   └── <arxiv-id>.pdf   # 下载的 PDF
   └── analysis/
       ├── after_read_paper.md  # 阅读笔记（待生成）
       └── analyse.html         # 架构图（待生成）
   ```

4. **支持的 URL 格式**
   - arXiv abs: `https://arxiv.org/abs/2401.12345`
   - arXiv pdf: `https://arxiv.org/pdf/2401.12345.pdf`
   - 直接 PDF: `https://example.com/paper.pdf`

5. **文件夹命名示例**
   - "InternVL3: Vision-Language Model" → `internvl3-vision-language-model`
   - "CLIP: Contrastive Learning" → `clip-contrastive-learning`
   - 自动过滤停用词（a, the, and, for, etc.）
   - 限制长度为 50 字符

## 预计时间

3-5分钟

## 示例对话

### 示例 1: 简化参数格式（最推荐）⭐

```
用户: /task_auto -link {https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324,https://arxiv.org/abs/2304.07193} -dir task_1_vla

Claude: 检测到简化参数格式，开始处理 3 篇论文...
[执行 run_task_auto_simple.sh]

处理论文 [1/3]
PDF URL: https://arxiv.org/abs/2312.14238
文件夹名称: arxiv-2312.14238
✓ PDF 下载完成

处理论文 [2/3]
PDF URL: https://arxiv.org/abs/2508.02324
文件夹名称: arxiv-2508.02324
✓ PDF 下载完成

处理论文 [3/3]
PDF URL: https://arxiv.org/abs/2304.07193
文件夹名称: arxiv-2304.07193
✓ PDF 下载完成

完成！结果保存在：
- task_1_vla/arxiv-2312.14238/
- task_1_vla/arxiv-2508.02324/
- task_1_vla/arxiv-2304.07193/
```

### 示例 2: 不带花括号的简化格式

```
用户: /task_auto -link https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324 -dir task_1_vla

Claude: [执行 run_task_auto_simple.sh]
完成！已处理 2 篇论文。
```

### 示例 3: 单个论文（交互式，手动命名）

```
用户: /task_auto

Claude: 请提供以下信息：
1. PDF 链接（单个或多个）？
2. 目标任务目录？

用户: https://arxiv.org/abs/2312.14238
      task_1_vla

Claude: 检测到单个链接，请提供文件夹名称（如：InternVL3-78B）？

用户: InternVL3-78B

Claude: [执行 run_task_auto.sh]
完成！结果保存在 task_1_vla/InternVL3-78B/
```

### 示例 4: 批量论文（自动提取标题关键词）

```
用户: /task_auto

Claude: 请提供以下信息：
1. PDF 链接（单个或多个）？
2. 目标任务目录？

用户:
https://arxiv.org/abs/2312.14238
https://arxiv.org/abs/2401.12345
https://arxiv.org/abs/2304.07193
task_1_vla

Claude: 检测到 3 个链接，将自动提取论文标题作为文件夹名称。
[执行 run_task_auto_batch.sh]

处理中...
- 论文 1: internvl3-vision-language-model
- 论文 2: multimodal-learning-framework
- 论文 3: dinov2-self-supervised

完成！所有论文已保存到 task_1_vla/ 目录下。
```

## 特性优势

### 批量模式优势

- ✅ **自动命名**: 无需手动输入文件夹名称
- ✅ **智能提取**: 从论文标题提取关键词
- ✅ **批量处理**: 一次处理多篇论文
- ✅ **防重复**: 自动检测并添加序号后缀
- ✅ **容错处理**: 单个失败不影响其他论文

### 文件夹命名规则

**简化格式模式（run_task_auto_simple.sh）：**
1. arXiv 链接 → `arxiv-<arxiv-id>` (如: `arxiv-2312.14238`)
2. 其他 PDF URL → 从 URL 提取文件名
3. 清理特殊字符，转小写
4. 限制总长度 50 字符（从前面截断）

**批量模式（run_task_auto_batch.sh）：**
1. 从 arXiv API 获取论文完整标题
2. 转小写并去除特殊字符
3. 过滤常见停用词（a, the, and, for, in, on, at, to, of, with, from, by 等）
4. 提取前 3-4 个关键词
5. 用连字符连接
6. 限制总长度 50 字符

### 适用场景

**简化参数格式** - 最快速的批量处理⭐
- 直接从命令行输入所有参数
- 适合批量下载 arXiv 论文
- 文件夹名称简洁（arxiv-<id>）

**单个论文模式** - 精确控制文件夹名称
- 特定模型追踪（如 InternVL3-78B）
- 需要版本标注（如 Model-v2）

**批量提取标题模式** - 智能命名
- 文献调研批量下载
- 自动提取论文标题关键词
- 更具描述性的文件夹名称

## 三种模式对比

| 特性 | 简化参数格式 | 批量提取标题 | 单个论文 |
|------|------------|------------|---------|
| 脚本 | run_task_auto_simple.sh | run_task_auto_batch.sh | run_task_auto.sh |
| 输入方式 | `-link {urls} -dir dir` | 交互式/参数 | 交互式/参数 |
| 文件夹命名 | arxiv-ID | 标题关键词 | 手动指定 |
| API 调用 | 否 | 是 | 可选 |
| 速度 | ⚡ 最快 | 较慢 | 快 |
| 适用场景 | arXiv 批量下载 | 文献调研 | 精确命名 |

## 相关文件

- 简化参数脚本: scripts/run_task_auto_simple.sh ⭐
- 批量处理脚本: scripts/run_task_auto_batch.sh
- 单个论文脚本: scripts/run_task_auto.sh
- 输出目录: <task_dir>/<folder_name>/analysis/
