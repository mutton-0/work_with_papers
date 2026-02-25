# Task Auto - 自动论文分析指南

## 概述

`/task_auto` 是一个自动化论文分析 skill，支持单个和批量处理模式：

### 核心功能

1. **单个或批量** PDF 链接输入
2. **三种命名方式**：简化（arxiv-ID）/ 提取标题关键词 / 手动指定
3. **智能过滤**停用词（批量模式）
4. **批量下载** PDF 文件
5. **标准化**目录结构
6. 辅助生成论文分析和架构图

### 三种模式

- **简化参数格式** ⭐: 一行命令，文件夹名为 arxiv-ID，速度最快
- **批量提取标题**: 自动提取论文标题关键词，文件夹名更具描述性
- **单个精确模式**: 手动指定文件夹名称，适合特定版本追踪

## 使用方法

### 方式 1：简化参数格式（最推荐）⭐

直接使用命令行参数，一行搞定：

```
/task_auto -link {url1,url2,url3} -dir task_1_vla
```

**优势：**
- ✅ 最快速的输入方式
- ✅ 无需交互输入
- ✅ 文件夹名称简洁（arxiv-ID）
- ✅ 不需要 API 调用（速度快）

**支持的格式：**
```
# 带花括号
/task_auto -link {url1,url2} -dir task_1_vla

# 不带花括号
/task_auto -link url1,url2 -dir task_1_vla

# 单个链接
/task_auto -link url1 -dir task_1_vla
```

### 方式 2：交互式输入

直接在 Claude Code 中输入：

```
/task_auto
```

然后按照提示输入：
- PDF 链接（单个或多个，换行分隔）
- 目标任务目录

Claude 会自动判断：
- **单个链接** → 询问文件夹名称
- **多个链接** → 自动提取关键词

### 方式 3：直接对话（单个论文）

```
请使用 task_auto 分析这篇论文：
- PDF: https://arxiv.org/abs/2312.14238
- 模型名称: InternVL3-78B
- 任务目录: task_1_vla
```

### 方式 4：直接对话（批量论文）

```
请使用 task_auto 批量分析以下论文，保存到 task_1_vla：
- https://arxiv.org/abs/2312.14238
- https://arxiv.org/abs/2401.12345
- https://arxiv.org/abs/2304.07193
```

### 方式 5：命令行执行

**简化参数格式（推荐）：**
```bash
bash scripts/run_task_auto_simple.sh -link {url1,url2} -dir <task_dir>
```

**批量提取标题：**
```bash
bash scripts/run_task_auto_batch.sh <task_dir> <pdf_url1> <pdf_url2> <pdf_url3> ...
```

**单个论文：**
```bash
bash scripts/run_task_auto.sh <pdf_url> <model_name> <task_dir>
```

## 支持的 PDF 来源

### 1. arXiv 链接

```
https://arxiv.org/abs/2312.14238
```

脚本会自动转换为下载链接：
```
https://arxiv.org/pdf/2312.14238.pdf
```

### 2. 直接 PDF 链接

```
https://example.com/paper.pdf
```

## 目标任务目录

可选的任务目录：

- `task_1_vla` - VLA 模型追踪
- `task_2_encoder` - Encoder 架构追踪
- `task_3_train_process` - 训练流程追踪

## 完整示例

### 示例 1: 简化参数格式（最推荐）⭐

```
用户: /task_auto -link {https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324,https://arxiv.org/abs/2304.07193} -dir task_1_vla

Claude: 检测到简化参数格式，开始处理...

========================================
  简化参数格式批量处理
========================================

任务目录: task_1_vla
论文数量: 3

处理论文 [1/3]
PDF URL: https://arxiv.org/abs/2312.14238
文件夹名称: arxiv-2312.14238
目录创建完成: task_1_vla/arxiv-2312.14238
下载 PDF...
✓ PDF 下载完成: 2312.14238.pdf
✓ 论文 [1/3] 处理完成: arxiv-2312.14238

处理论文 [2/3]
PDF URL: https://arxiv.org/abs/2508.02324
文件夹名称: arxiv-2508.02324
✓ PDF 下载完成: 2508.02324.pdf
✓ 论文 [2/3] 处理完成: arxiv-2508.02324

处理论文 [3/3]
PDF URL: https://arxiv.org/abs/2304.07193
文件夹名称: arxiv-2304.07193
✓ PDF 下载完成: 2304.07193.pdf
✓ 论文 [3/3] 处理完成: arxiv-2304.07193

========================================
  处理完成
========================================
成功: 3 篇

成功处理的论文：
  - task_1_vla/arxiv-2312.14238
  - task_1_vla/arxiv-2508.02324
  - task_1_vla/arxiv-2304.07193
```

### 示例 2: 单个论文（手动命名）

```
用户: /task_auto

Claude: 请提供以下信息：
1. PDF 链接（单个或多个）？
2. 目标任务目录？

用户: https://arxiv.org/abs/2312.14238
      task_1_vla

Claude: 检测到单个链接，请提供文件夹名称（如：InternVL3-78B）？

用户: InternVL3-78B

Claude: [执行 run_task_auto.sh...]
完成！结果保存在 task_1_vla/InternVL3-78B/
```

### 示例 3: 批量论文（自动提取标题）

```
用户: /task_auto

Claude: 请提供以下信息：
1. PDF 链接（单个或多个）？
2. 目标任务目录？

用户:
https://arxiv.org/abs/2312.14238
https://arxiv.org/abs/2508.02324
https://arxiv.org/abs/2304.07193
task_1_vla

Claude: 检测到 3 个链接，将自动提取论文标题作为文件夹名称。
[执行 run_task_auto_batch.sh...]

========================================
  批量论文分析
========================================

处理论文 [1/3]
PDF URL: https://arxiv.org/abs/2312.14238
arXiv ID: 2312.14238
正在提取论文标题...
论文标题: InternVL3: Scaling up Vision Foundation Models
文件夹名称: internvl3-scaling-vision-foundation
✓ PDF 下载完成
✓ 论文 [1/3] 处理完成

处理论文 [2/3]
PDF URL: https://arxiv.org/abs/2508.02324
arXiv ID: 2508.02324
正在提取论文标题...
论文标题: Qwen2-VL: Large Vision-Language Model
文件夹名称: qwen2-vl-large-vision-language
✓ PDF 下载完成
✓ 论文 [2/3] 处理完成

处理论文 [3/3]
PDF URL: https://arxiv.org/abs/2304.07193
arXiv ID: 2304.07193
正在提取论文标题...
论文标题: DINOv2: Learning Robust Visual Features
文件夹名称: dinov2-learning-robust-visual
✓ PDF 下载完成
✓ 论文 [3/3] 处理完成

========================================
  批量处理完成
========================================
成功: 3 篇

成功处理的论文：
  - task_1_vla/internvl3-scaling-vision-foundation
  - task_1_vla/qwen2-vl-large-vision-language
  - task_1_vla/dinov2-learning-robust-visual
```

### 示例 4: 直接对话方式

```
用户: 请帮我批量下载这些 VLA 论文到 task_1_vla：
- https://arxiv.org/abs/2312.14238
- https://arxiv.org/abs/2508.02324
- https://arxiv.org/abs/2304.07193

Claude: 好的，我将使用 task_auto 批量处理这 3 篇论文。
[自动执行批量流程...]
完成！所有论文已下载并创建目录结构。
```

## 生成的目录结构

### 单个论文模式

```
<task_dir>/<model_name>/
├── .claude/
│   └── SKILL.md              # 执行指导
├── download_ref/
│   └── <arxiv-id>.pdf        # 下载的 PDF
└── analysis/
    ├── after_read_paper.md   # 阅读笔记（需要 Claude 生成）
    └── analyse.html          # 架构图（需要 Claude 生成）
```

### 批量论文模式

```
<task_dir>/
├── internvl3-scaling-vision-foundation/
│   ├── .claude/
│   │   └── SKILL.md
│   ├── download_ref/
│   │   └── 2312.14238.pdf
│   └── analysis/
│       ├── after_read_paper.md   # 待生成
│       └── analyse.html          # 待生成
├── qwen2-vl-large-vision-language/
│   ├── .claude/
│   │   └── SKILL.md
│   ├── download_ref/
│   │   └── 2508.02324.pdf
│   └── analysis/
└── dinov2-learning-robust-visual/
    ├── .claude/
    │   └── SKILL.md
    ├── download_ref/
    │   └── 2304.07193.pdf
    └── analysis/
```

## 后续步骤

脚本执行完成后，您可以：

1. **查看 PDF**
   ```bash
   open <task_dir>/<model_name>/download_ref/*.pdf
   ```

2. **让 Claude 生成分析**
   ```
   请读取 <task_dir>/<model_name>/download_ref/<paper>.pdf
   并生成详细的分析报告到 analysis/after_read_paper.md
   ```

3. **生成架构图**
   ```
   请根据论文内容绘制架构流程图
   保存到 analysis/analyse.html
   ```

## 分析重点

Claude 在分析论文时会关注：

### 1. 核心贡献
- 主要创新点
- 技术突破
- 与现有方法的对比

### 2. 模型架构
- 整体结构
- Encoder 类型和层数
- Decoder 结构
- 维度参数

### 3. 多模态融合（如适用）
- 融合机制
- 注意力机制
- 特征对齐方法

### 4. 训练细节
- 数据集
- 训练策略
- 超参数配置
- 优化器和学习率

### 5. 实验结果
- 基准测试
- 性能指标
- 消融实验

## 输出格式规范

### 阅读笔记 (after_read_paper.md)

- 使用有序列表组织内容
- 技术参数必须准确
- 保持学术严谨性
- 不使用 emoji 表情符号
- 未知信息标注为变量

### 架构图 (analyse.html)

- 使用 Mermaid 语法
- 标注维度和层数
- 展示数据流向
- 可在浏览器中交互查看

## 自动命名规则详解

### 提取流程

批量模式下的文件夹命名流程：

1. **获取标题**：从 arXiv API 获取完整论文标题
2. **规范化**：转为小写，去除特殊字符
3. **过滤停用词**：自动过滤常见停用词
   - 冠词: a, an, the
   - 介词: for, in, on, at, to, of, with, from, by
   - 连词: and, or, but
4. **提取关键词**：选取前 3-4 个有意义的单词
5. **组合命名**：用连字符连接
6. **限制长度**：最长 50 字符

### 命名示例

| 原标题 | 生成的文件夹名 |
|--------|---------------|
| InternVL3: Scaling up Vision Foundation Models | `internvl3-scaling-vision-foundation` |
| CLIP: Learning Transferable Visual Models | `clip-learning-transferable-visual` |
| DINOv2: Learning Robust Visual Features | `dinov2-learning-robust-visual` |
| Attention Is All You Need | `attention-need` |
| A Survey of Large Language Models | `survey-large-language-models` |

### 防重复机制

如果文件夹已存在，自动添加序号后缀：
- `clip-learning-transferable-visual`
- `clip-learning-transferable-visual-2`
- `clip-learning-transferable-visual-3`

## 常见问题

### Q: 支持哪些 PDF 来源？

A: 支持以下格式：
- arXiv abs 链接: `https://arxiv.org/abs/2401.12345`
- arXiv pdf 链接: `https://arxiv.org/pdf/2401.12345.pdf`
- 直接 PDF URL: `https://example.com/paper.pdf`

推荐使用 arXiv 链接，可以自动提取标题和元数据。

### Q: 单个模式 vs 批量模式，如何选择？

A:
- **单个模式**：需要精确控制文件夹名称，如特定版本标注（`Model-v2`）
- **批量模式**：快速处理多篇论文，自动命名，适合文献调研

### Q: 自动命名不满意怎么办？

A:
1. 使用单个模式手动指定名称
2. 处理完成后手动重命名文件夹
3. 重新运行时会自动添加序号后缀

### Q: 下载失败怎么办？

A:
1. 检查网络连接
2. 验证 PDF URL 是否有效
3. 如果是 arXiv，检查是否输入了正确的 ID
4. 批量模式下单个失败不影响其他论文

### Q: 可以同时处理多少篇论文？

A: 技术上无限制，但建议：
- 一次处理不超过 10 篇（避免网络请求过频）
- 批量下载之间有 1 秒延迟，避免触发限流

## 技术要求

- **网络连接**: 需要访问 arXiv 或其他 PDF 源
- **存储空间**: 每篇论文约 5-50MB
- **工具依赖**:
  - `curl` 用于下载
  - `pdftotext`（可选）用于提取标题

## 三种模式详细对比

| 特性 | 简化参数格式 ⭐ | 批量提取标题 | 单个精确模式 |
|------|--------------|------------|------------|
| **脚本** | run_task_auto_simple.sh | run_task_auto_batch.sh | run_task_auto.sh |
| **输入方式** | `-link {urls} -dir dir` | 交互式/参数 | 交互式/参数 |
| **文件夹命名** | `arxiv-2312.14238` | `internvl3-scaling-vision` | 手动指定 |
| **API 调用** | ❌ 不需要 | ✅ 需要（arXiv API） | ⚠️ 可选 |
| **处理速度** | ⚡ 最快 | 🐢 较慢 | ⚡ 快 |
| **命名长度** | 简短 | 中等 | 自定义 |
| **适合论文数** | 1-10 篇 | 1-10 篇 | 1 篇 |
| **适用场景** | arXiv 批量下载 | 文献调研 | 版本追踪 |
| **网络依赖** | 仅下载 PDF | 下载 + API | 仅下载 PDF |
| **命名示例** | `arxiv-2312.14238` | `internvl3-scaling-vision-foundation` | `InternVL3-v2` |

### 如何选择？

**选择简化参数格式** 如果：
- ✅ 主要处理 arXiv 论文
- ✅ 需要最快的处理速度
- ✅ 不在意文件夹名称不够描述性
- ✅ 想要一行命令搞定

**选择批量提取标题** 如果：
- ✅ 需要更具描述性的文件夹名称
- ✅ 做文献调研，想通过名称了解论文内容
- ✅ 不介意稍慢的处理速度（API 调用）

**选择单个精确模式** 如果：
- ✅ 需要精确控制文件夹名称
- ✅ 追踪特定模型的不同版本
- ✅ 需要特殊的命名格式

## 与现有 Skills 的区别

| Skill | 用途 | 数量 | 命名方式 | 适用场景 |
|-------|------|------|----------|---------|
| `/task1` | 自动追踪 Top 5 VLA | 固定 5 篇 | 自动：No1_ModelName | 定期更新排行榜 |
| `/task2` | 追踪 Encoder 架构 | 多个 | 预定义目录 | 定期更新进展 |
| `/task3` | 追踪训练流程 | 多个 | 预定义目录 | 定期更新技术 |
| `/task_auto` | 分析指定论文 | 1 或多个 | 3种模式 | 用户指定 URL |

### task_auto 的独特优势

- ✅ **灵活性**：支持任意论文，不限于排行榜
- ✅ **批量处理**：一次处理多篇论文
- ✅ **多种命名**：简化/提取关键词/手动
- ✅ **即时使用**：输入 URL 即可，无需等待定期更新
- ✅ **最快速度**：简化格式无需 API 调用

## 最佳实践

1. **命名规范**: 使用清晰的模型名称，如 `ModelName-Version` 或 `Paper-Topic`

2. **目录选择**: 根据论文主题选择合适的任务目录
   - VLA 相关 → `task_1_vla`
   - Encoder 相关 → `task_2_encoder`
   - 训练方法 → `task_3_train_process`

3. **批量处理**: 对于多篇相关论文，可以创建子目录结构
   ```
   task_1_vla/
   ├── InternVL3-78B/
   ├── InternVL3-78B-v2/
   └── InternVL3-Technical-Report/
   ```

4. **版本管理**: 同一论文的不同版本使用 `-v1`, `-v2` 等后缀

## 高级用法

### 使用场景示例

#### 场景 1: 文献调研

```bash
# 一次性下载某个主题的多篇论文
bash scripts/run_task_auto_batch.sh task_1_vla \
  https://arxiv.org/abs/2312.14238 \
  https://arxiv.org/abs/2508.02324 \
  https://arxiv.org/abs/2304.07193 \
  https://arxiv.org/abs/2103.00020
```

#### 场景 2: 追踪特定模型的多个版本

```bash
# 手动指定版本号
bash scripts/run_task_auto.sh https://arxiv.org/abs/2312.14238 InternVL3-v1 task_1_vla
bash scripts/run_task_auto.sh https://arxiv.org/abs/2401.12345 InternVL3-v2 task_1_vla
```

#### 场景 3: 混合使用不同任务目录

```bash
# VLA 论文
bash scripts/run_task_auto_batch.sh task_1_vla \
  https://arxiv.org/abs/2312.14238 \
  https://arxiv.org/abs/2508.02324

# Encoder 论文
bash scripts/run_task_auto_batch.sh task_2_encoder \
  https://arxiv.org/abs/2304.07193 \
  https://arxiv.org/abs/2103.00020

# 训练方法论文
bash scripts/run_task_auto_batch.sh task_3_train_process \
  https://arxiv.org/abs/2401.67890
```

### 与 Claude 配合使用

下载完成后，可以让 Claude 批量分析：

```
用户: 请分析 task_1_vla 目录下所有新下载的论文

Claude: [遍历各个论文目录]
- 读取 PDF
- 生成 after_read_paper.md
- 生成 analyse.html

用户: 生成对比表格，比较这些论文的架构特点

Claude: [分析并生成对比表格]
```

## 更新日志

### 2026-02-25 v2.0: 批量处理支持

- ✅ **新增批量模式**：支持多个 PDF 链接输入
- ✅ **自动命名**：从 arXiv API 提取标题并生成关键词
- ✅ **智能过滤**：自动过滤停用词
- ✅ **防重复**：文件夹名称冲突时自动添加序号
- ✅ **容错处理**：单个下载失败不影响其他论文
- ✅ **批量脚本**：新增 run_task_auto_batch.sh

### 2026-02-25 v1.0: 初始版本

- 支持 arXiv 和直接 PDF URL
- 自动创建目录结构
- 生成分析指导文件
- 修复所有 skills 的路径问题（使用相对路径）
