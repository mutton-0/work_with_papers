---
name: task_auto
description: 自动分析论文：输入单个或多个 PDF 链接，自动下载、创建目录结构并生成分析报告，文件夹名称自动从论文标题提取关键词
---

# 自动论文分析

自动化论文处理流程：接收单个或多个 PDF 链接，下载论文，自动提取论文标题并生成简短模型名作为文件夹名称和文件名称，创建标准化目录结构，并辅助生成完整的分析报告。

## 功能

- 支持单个或批量 PDF 链接输入
- 自动从 arXiv API 提取论文完整标题
- **使用简短模型名作为文件夹名称**（如 `V-JEPA 2/`、`SAM 3/`、`CLIP/`）
- **使用简短模型名作为文件名称**（如 `V-JEPA 2.md`、`V-JEPA 2.html`）
- 自动创建标准化目录结构
- 批量下载 PDF 到指定目录
- 辅助生成阅读笔记 (analysis/<简短名>.md) **[中文版本]**
- 辅助生成架构流程图 (analysis/<简短名>.html) **[中文版本]**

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

# 启用横向比较分析
bash scripts/run_task_auto_simple.sh -link {url1,url2,url3} -dir <task_dir> -comp

# 启用飞书自动上传
bash scripts/run_task_auto_simple.sh -link {url1,url2,url3} -dir <task_dir> -upload
```

**特点：**
- 最简洁的输入方式
- 直接从 PDF URL 提取文件名作为文件夹名
- 支持花括号包裹链接列表
- 自动截断过长的名称（限制 50 字符）
- **支持 -comp 参数进行横向比较分析**
- **支持 -upload 参数自动上传到飞书云文档** ⭐新增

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
   <task_dir>/<简短模型名>/
   ├── .claude/
   │   └── SKILL.md                # 执行指导
   ├── download_ref/
   │   └── <arxiv-id>.pdf          # 下载的 PDF
   └── analysis/
       ├── after_read_paper.md     # 阅读笔记（待生成）
       └── analyse.html            # 架构图（待生成）
   ```

   **注意**：
   - 文件夹名称：使用简短模型名（如 `V-JEPA 2/`、`Alpamayo-R1/`、`SAM 3/`）
   - Markdown 文件名：`after_read_paper.md`（标准统一名称）
   - HTML 文件名：`analyse.html`（标准统一名称）
   - Markdown 内的一级标题使用完整论文标题

4. **支持的 URL 格式**
   - arXiv abs: `https://arxiv.org/abs/2401.12345`
   - arXiv pdf: `https://arxiv.org/pdf/2401.12345.pdf`
   - 直接 PDF: `https://example.com/paper.pdf`

5. **文件夹和文件命名规则**

   **⭐ 推荐：使用简短易读的文件夹名称**

   **文件夹命名规则**：
   - **优先使用简短名称**：提取论文的核心模型名称或简称
   - **保持可读性**：避免过长的标题，使用关键词
   - **统一格式**：模型名 + 版本号（如适用）

   **推荐格式示例**：
   ```
   ✅ 推荐格式（简短易读）：
   - V-JEPA 2/                    # 而非 arxiv-2506.09985/
   - Alpamayo-R1/                 # 而非 arxiv-2511.00088/
   - SAM 3/                       # 而非 SAM 3: Segment Anything with Concepts/
   - CLIP/                        # 而非 Learning Transferable Visual Models.../
   - InternVL-X/                  # 而非 InternVL-X: Advancing and Accelerating.../
   - DINOv2/                      # 而非 DINOv2: Learning Robust Visual Features.../

   ❌ 避免格式（过长或不直观）：
   - arxiv-2506.09985/            # arXiv ID 不直观
   - InternVL-X: Advancing and Accelerating InternVL Series with Efficient Visual Token Compression/  # 太长
   - Learning Transferable Visual Models From Natural Language Supervision/  # 太长
   ```

   **命名提取规则**：
   1. **有明确模型名称**：直接使用模型名 + 版本号
      - "V-JEPA 2: Self-Supervised..." → `V-JEPA 2/`
      - "SAM 3: Segment Anything..." → `SAM 3/`
      - "Alpamayo-R1: Bridging..." → `Alpamayo-R1/`

   2. **无明确模型名但有缩写**：使用论文常见缩写
      - "Learning Transferable Visual Models..." (CLIP论文) → `CLIP/`
      - "Masked Autoencoders Are..." (MAE论文) → `MAE/`

   3. **无模型名无缩写**：提取核心关键词（2-3个词）
      - "Attention Is All You Need" → `Transformer/`
      - "Deep Residual Learning..." → `ResNet/`

   **文件命名**（保持详细）：
   - **Markdown**：`after_read_paper.md`（标准名称）
   - **HTML**：`analyse.html`（标准名称）
   - Markdown 内的一级标题使用完整论文标题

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
提取论文标题: InternVL3: Vision-Language Model for Understanding
文件夹名称: InternVL3
✓ PDF 下载完成

处理论文 [2/3]
PDF URL: https://arxiv.org/abs/2508.02324
提取论文标题: CLIP: Contrastive Learning of Visual Representations
文件夹名称: CLIP
✓ PDF 下载完成

处理论文 [3/3]
PDF URL: https://arxiv.org/abs/2304.07193
提取论文标题: DINOv2: Learning Robust Visual Features
文件夹名称: DINOv2
✓ PDF 下载完成

完成！结果保存在：
- task_1_vla/InternVL3/
- task_1_vla/CLIP/
- task_1_vla/DINOv2/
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
- 论文 1: InternVL3
- 论文 2: Multimodal-LF
- 论文 3: DINOv2

完成！所有论文已保存到 task_1_vla/ 目录下。
生成的分析文件：
- InternVL3/analysis/after_read_paper.md
- InternVL3/analysis/analyse.html
```

## 特性优势

### 批量模式优势

- ✅ **自动命名**: 无需手动输入文件夹名称
- ✅ **智能提取**: 从论文标题提取关键词
- ✅ **批量处理**: 一次处理多篇论文
- ✅ **防重复**: 自动检测并添加序号后缀
- ✅ **容错处理**: 单个失败不影响其他论文

### 文件夹和文件命名规则

**新规则（推荐：使用简短模型名称）：**

1. **文件夹命名**：
   - **优先使用简短的模型名称或缩写**（如 `V-JEPA 2/`、`SAM 3/`、`CLIP/`）
   - 从 arXiv API 或 PDF 提取论文完整标题后，提取核心模型名
   - 规则参见上述"文件夹和文件命名规则"章节

2. **Markdown 文件命名**：
   - 文件名：`after_read_paper.md`（**标准统一名称**）
   - 路径：`<task_dir>/<简短文件夹名>/analysis/after_read_paper.md`
   - 示例：`task_1_vla/V-JEPA 2/analysis/after_read_paper.md`
   - Markdown 内的一级标题使用完整论文标题

3. **HTML 文件命名**：
   - 文件名：`analyse.html`（**标准统一名称**）
   - 路径：`<task_dir>/<简短文件夹名>/analysis/analyse.html`
   - 示例：`task_1_vla/V-JEPA 2/analysis/analyse.html`
   - HTML 页面标题使用完整论文标题

**优势**：
- ✅ 文件夹名称简短易读，便于快速识别
- ✅ 文件名统一（after_read_paper.md、analyse.html），易于批处理
- ✅ 避免文件系统路径过长问题
- ✅ 命令行操作更方便（无需转义特殊字符）
- ✅ Markdown 和 HTML 内部仍保留完整标题

### 适用场景

**所有模式** - 统一使用简短模型名称⭐
- 文件夹使用简短模型名（如 V-JEPA 2、SAM 3、CLIP）
- 文件名统一为标准名称（after_read_paper.md、analyse.html）
- 易于识别和查找，避免路径过长
- 适合所有场景（批量下载、文献调研、模型追踪）

## 三种模式对比

| 特性 | 简化参数格式 | 批量提取标题 | 单个论文 |
|------|------------|------------|---------|
| 脚本 | run_task_auto_simple.sh | run_task_auto_batch.sh | run_task_auto.sh |
| 输入方式 | `-link {urls} -dir dir` | 交互式/参数 | 交互式/参数 |
| 文件夹命名 | **简短模型名** | **简短模型名** | **简短模型名** |
| 文件命名 | **after_read_paper.md / analyse.html** | **after_read_paper.md / analyse.html** | **after_read_paper.md / analyse.html** |
| API 调用 | 是 (提取标题) | 是 (提取标题) | 是 (提取标题) |
| 速度 | ⚡ 最快 | 快 | 快 |
| 适用场景 | arXiv 批量下载 | 文献调研 | 精确命名 |

## 横向比较分析（-comp 参数）⭐

### 功能说明

当使用 `-comp` 参数时，task_auto 将在完成所有论文的逐个分析后，自动生成横向比较文档。

### 使用方式

```bash
/task_auto -link {url1,url2,url3} -dir task_1_vla -comp
```

### 执行流程

#### 模式 1：完整分析+对比（-comp）

**阶段 1：逐个分析**
1. 下载所有论文 PDF
2. 逐个生成每篇论文的深度分析：
   - `<论文目录>/analysis/after_read_paper.md` (8章完整分析)
   - `<论文目录>/analysis/analyse.html` (架构流程图)

**阶段 2：横向比较**
1. 读取所有已生成的 `after_read_paper.md`
2. 提取关键信息进行系统对比
3. 基于知识库 `docs/references.yaml` 进行深度分析
4. 生成 `<task_dir>/compare.md`（横向对比文档）
5. 可选生成 `<task_dir>/compare.html`（对比流程图）

#### 模式 2：快速对比（-only-comp）⚡

**仅一个阶段：快速对比**
1. 下载所有论文 PDF
2. **跳过逐个深度分析**
3. 快速读取 PDF 提取关键信息（摘要、方法概览、性能表格）
4. 生成 `<task_dir>/compare.md`（快速对比文档）
5. 生成 `<task_dir>/compare.html`（对比流程图）

**适用场景**：
- ✅ 快速了解多篇论文的差异
- ✅ 技术选型的初步调研
- ✅ 不需要每篇论文的详细分析
- ✅ 节省时间（快速提取）

**使用方式**：
```bash
/task_auto -link {url1,url2,url3} -dir task_1_vla -only-comp
```

#### 模式 3：深度对比（-comp-deep-only）⭐ 推荐

**仅一个阶段：深度对比**
1. 下载所有论文 PDF
2. **跳过逐个深度分析**（不生成单独的 after_read_paper.md）
3. **完整阅读每篇 PDF**，提取详细信息
4. 进行深度的横向对比分析
5. 生成 `<task_dir>/deep_comp.md`（**非常详细**的深度对比文档）
6. 生成 `<task_dir>/deep_comp.html`（**丰富的**对比流程图和可视化）

**与 -only-comp 的区别**：
- `-only-comp`：快速提取，适度对比（10章结构）
- `-comp-deep-only`：完整阅读，深度对比（**15章+结构**，更详细）

**适用场景**：
- ✅ 深度技术选型（需要全面评估）
- ✅ 学术文献综述（需要详细对比）
- ✅ 投资决策（需要全面了解）
- ✅ 不需要单独分析文档，只需要对比
- ✅ 相比 -comp 节省单独分析的时间，但对比更深入

**使用方式**：
```bash
/task_auto -link {url1,url2,url3} -dir task_1_vla -comp-deep-only
```

### 输出文件格式

#### compare.md - 横向对比文档

**内容结构**（8个部分）：
```markdown
# 论文横向对比分析

## 1. 基本信息对比
| 论文 | arXiv ID | 发布时间 | 机构 | 主要作者 |
|------|----------|----------|------|----------|

## 2. 核心贡献对比
| 论文 | 主要创新点 | 技术突破 | 与前人工作的差异 |
|------|-----------|---------|-----------------|

## 3. 技术路线对比
| 论文 | Vision Encoder | Language Model | 融合方式 | 训练策略 |
|------|---------------|----------------|----------|----------|

## 4. 模型架构对比
| 论文 | 参数量 | 输入分辨率 | 上下文长度 | 特殊设计 |
|------|--------|-----------|-----------|----------|

## 5. 性能指标对比
| 论文 | Benchmark1 | Benchmark2 | Benchmark3 | 平均分 |
|------|-----------|-----------|-----------|--------|

## 6. 训练资源对比
| 论文 | GPU数量 | 训练时长 | 数据规模 | 预训练数据来源 |
|------|---------|----------|----------|--------------|

## 7. 优劣势分析
### 7.1 各论文的独特优势
### 7.2 各论文的主要局限
### 7.3 适用场景对比
### 7.4 技术演进趋势

## 8. 选型建议与深度对比（基于知识库）
### 8.1 基于 task_1_vla 的分析
### 8.2 基于 task_2_encoder 的分析
### 8.3 基于 task_3_train_process 的分析
### 8.4 综合选型建议
```

#### compare.html - 对比流程图（可选）

**内容**：
- 多个模型架构的并排对比图（Mermaid）
- 技术路线演进图
- 性能雷达对比图
- 交互式对比表格
- 全部中文化

### 比较分析要求

**数据来源**：
- 从各论文的 `after_read_paper.md` 提取信息
- 确保对比维度一致
- 所有数据必须来自实际论文

**对比原则**：
- 客观公正，不偏袒任何论文
- 指出各自的优势和局限
- 基于实际性能数据对比
- 考虑不同应用场景

**知识库引用**：
- 跨 task1/2/3 使用相关资源
- 引用格式：`docs/references.yaml - task_X.category.resource`
- 推荐相关论文和工具

### 适用场景

**推荐使用 -comp**：
- ✅ 对比 Top 5 VLA 模型
- ✅ 对比多种 Vision Encoder（ViT vs CLIP vs DINOv2）
- ✅ 对比不同训练方法（LoRA vs Adapter vs Full Fine-tuning）
- ✅ 技术选型决策
- ✅ 文献综述写作

**不推荐使用**：
- ❌ 只有 1 篇论文（无法对比）
- ❌ 论文主题差异太大（对比意义不大）

### 使用示例

```bash
# 示例 1: 对比 Top 3 VLA
/task_auto -link {
  https://arxiv.org/abs/2312.14238,
  https://arxiv.org/abs/2508.02324,
  https://arxiv.org/abs/2601.02456
} -dir task_1_vla -comp

# 输出：
# - task_1_vla/InternVL3/analysis/after_read_paper.md
# - task_1_vla/InternVL3/analysis/analyse.html
# - task_1_vla/CLIP/analysis/after_read_paper.md
# - task_1_vla/CLIP/analysis/analyse.html
# - task_1_vla/DINOv2/analysis/after_read_paper.md
# - task_1_vla/DINOv2/analysis/analyse.html
# - task_1_vla/compare.md ⭐
# - task_1_vla/compare.html ⭐

# 示例 2: 对比多种 Vision Encoder
/task_auto -link {
  https://arxiv.org/abs/2010.11929,  # ViT
  https://arxiv.org/abs/2103.00020,  # CLIP
  https://arxiv.org/abs/2304.07193   # DINOv2
} -dir task_2_encoder -comp

# 输出：
# - task_2_encoder/ViT/analysis/ (各自分析)
# - task_2_encoder/CLIP/analysis/
# - task_2_encoder/DINOv2/analysis/
# - task_2_encoder/compare.md (横向对比)

# 示例 3: 快速对比（不逐个分析）⚡
/task_auto -link {
  https://arxiv.org/abs/2010.11929,  # ViT
  https://arxiv.org/abs/2103.00020,  # CLIP
  https://arxiv.org/abs/2304.07193   # DINOv2
} -dir task_2_encoder -only-comp

# 输出（快速模式）：
# - task_2_encoder/ViT/download_ref/*.pdf (仅PDF)
# - task_2_encoder/CLIP/download_ref/*.pdf
# - task_2_encoder/DINOv2/download_ref/*.pdf
# - task_2_encoder/compare.md (快速对比) ⭐
# - task_2_encoder/compare.html (对比流程图) ⭐

# 示例 4: 深度对比（不逐个分析）⭐ 推荐
/task_auto -link {
  https://arxiv.org/abs/2010.11929,  # ViT
  https://arxiv.org/abs/2103.00020,  # CLIP
  https://arxiv.org/abs/2304.07193   # DINOv2
} -dir task_2_encoder -comp-deep-only

# 输出（深度对比模式）：
# - task_2_encoder/ViT/download_ref/*.pdf (仅PDF)
# - task_2_encoder/CLIP/download_ref/*.pdf
# - task_2_encoder/DINOv2/download_ref/*.pdf
# - task_2_encoder/deep_comp.md (深度对比，15+章) ⭐⭐
# - task_2_encoder/deep_comp.html (丰富可视化) ⭐⭐
```

## 论文分析质量保证

### ⚠️ 重要：防止分析错误

**历史问题**: 2025-02-26 发现在分析 InternVLA-A1 时错误地生成了 GR00T-Embodied 的分析。

**根本原因**: 调用 subagent 时没有强制要求先确认论文标题。

### 标准分析流程（必须遵守）

当调用 subagent 进行论文分析时，**必须**在 prompt 开头包含以下验证步骤：

#### 步骤 0：强制确认论文标题

```markdown
## ⚠️ 重要：防止分析错误

在开始分析之前，**必须**执行以下验证步骤：

### 步骤 0：确认论文标题（强制执行）

1. 读取 PDF 第 1 页：`{pdf_path}` pages: "1"
2. 提取论文标题并输出确认信息
3. **预期标题**: {expected_title}
4. **arXiv ID**: {arxiv_id}
5. **如果标题不匹配，立即停止并报错**

示例输出：
✓ 确认论文标题: [实际标题]
✓ arXiv ID: [实际ID]
✓ 标题匹配，继续分析...
```

#### ⭐ 步骤 0.5：截图嵌入要求（重要新增，2026-03-04更新）

在生成分析文档时，**只截取Figure和Table**，以便更好地结合原文理解：

**⚠️ 重要限制**：

- ✅ **只截取Figure和Table**：PDF中明确标注为"Figure X:"或"Table X:"的内容
- ❌ **不要截取Equation**：公式保留LaTeX格式（$$...$$），不需要截图
- ❌ **不要截取Reference**：参考文献用文字标注，不需要截图
- ❌ **不要截取纯文字段落**：即使段落中提到"Figure"，如果是纯文字也不截取
- ❌ **不要截取整页文字**：避免"长图"问题

**1. Figure截图规范**

**截图范围**：
- ✅ **图片内容（上方）**：实际的图表、架构图、流程图
- ✅ **图注文字（下方）**：通常格式为"Figure X: 描述文字"
- ✅ 从图片顶部截取到图注文字结束
- ❌ 不包含图注下方的正文段落

**识别方法**：
- 查找"Figure X:"标注（X为数字）
- 向上查找对应的图片内容
- 截取：图片 + 图注

**2. Table截图规范**

**截图范围**：
- ✅ **表注文字（上方）**：通常格式为"Table X: 描述文字"
- ✅ **表格内容（下方）**：实际的数据表格
- ✅ 从表注开始截取到表格底部
- ❌ 不包含表格下方的正文段落

**识别方法**：
- 查找"Table X:"标注
- 向下查找对应的表格内容
- 截取：表注 + 表格

**3. 质量要求**

**必须满足**：
- ✅ 截图包含实际的图表或表格内容（不是纯文字）
- ✅ DPI ≥ 150，清晰可读
- ✅ 完整的图注或表注
- ✅ 裁剪适当，无多余空白
- ❌ 不要截取PDF某页的纯文字段落
- ❌ 单张图片 < 2MB

**验证截图质量**：
- 打开截图，确认包含实际的图表/表格
- 如果只有文字，说明截图位置不对，需要重新提取

**实现方式**：
```markdown
## 2. 模型架构

论文提出了以下架构（见图1）：

![Figure 1: 模型整体架构](analysis/figures/figure1.png)
*图1：模型整体架构图，展示了视觉编码器、语言模型和融合模块的连接关系*

### 2.1 视觉编码器
该架构使用 ViT-Large 作为视觉编码器，具体结构如下图所示：

![Figure 2: 视觉编码器结构](analysis/figures/figure2.png)
*图2：ViT-Large 编码器的详细结构，包含 24 层 Transformer*
```

**截图时机**：
- 分析"模型架构"章节时：截取架构总览图、各模块详细结构图
- 分析"实验结果"章节时：截取性能对比表、结果曲线图、可视化示例
- 分析"消融实验"章节时：截取消融实验结果表、关键组件影响图

**4. 截图工具**

**使用 `extract_key_figures.py`**：
```bash
python3 scripts/extract_key_figures.py \
    论文.pdf \
    analysis/figures \
    200 \  # DPI
    15     # 最低分数（只提取重要Figure）
```

**工作原理**：
- 智能识别包含"framework"、"architecture"关键词的Figure
- 自动定位图片和图注的位置
- 精确截取（图片+图注），不包含周围文字
- 自动去重，选择最佳版本

**存储路径**：
```
analysis/figures/
├── figure1.png      # 整体架构图
├── figure2.png      # Framework详细图
├── figure3.png      # 其他重要Figure
└── figures_index.md # 索引文件
```

**命名规范**：
- 只使用：`figure{n}.png` 和 `table{n}.png`
- 不使用：`equation{n}.png`、`reference{n}.png`

**5. 质量标准**

**截图必须包含**：
- ✅ 实际的图表内容（架构图、流程图、结果图、数据表格）
- ✅ 完整的图注或表注文字
- ✅ DPI ≥ 150，清晰可读
- ❌ 不是PDF某页的纯文字段落

**验证方法**：
打开截图，检查：
- 是否包含实际的图形元素？（框图、箭头、图表等）
- 还是只有大段文字？（如果是，截图错误）

**6. 工作流程**

**推荐流程**：
1. 使用 `extract_key_figures.py` 自动提取
2. 查看 `figures/figures_index.md` 确认提取结果
3. 在生成 MD 时引用这些Figure
4. 生成 HTML 时自动嵌入图片（Base64）

**MD引用格式**：
```markdown
## 2. 模型架构

![Figure 2: Framework架构](figures/figure2.png)
*图2：SGFT框架，包含价值函数引导和奖励重塑机制*
```

**HTML生成**：
- 从**原始MD**生成（不是_feishu.md）
- 自动将图片转为Base64嵌入
- 只嵌入figure*.png和table*.png
- 跳过equation*.png和reference*.png

#### 语言要求：必须使用中文

**重要**: 生成的 `after_read_paper.md` 阅读笔记**必须使用中文**撰写。

**中文翻译规范**：
- 保持学术严谨性和准确性
- 核心技术术语适当保留英文（如 VLA、V-JEPA 2、Transformer、ViT、DINOv2、CLIP 等）
- 通用术语使用中文翻译（如 Vision Encoder → 视觉编码器、Pre-training → 预训练、Fine-tuning → 微调）
- 所有技术参数、数字、公式保持不变
- 不使用 emoji 表情符号
- 使用有序列表组织内容

**公式格式要求（飞书兼容）**：
- 行内公式：`$公式内容$`（公式内部**不要有空格**）
- 独立公式：`$$公式内容$$`（公式内部**不要有空格**）
- ✅ 正确示例：`$R^{T×H×W×3}$`、`$\mathbb{R}^{d}$`、`$B×T×D$`
- ❌ 错误示例：`$R^{T × H × W × 3}$`、`$\mathbb{R}^{d }$`、`$B × T × D$`
- 维度表示：使用 `×` 而非空格或 `\times`
- 注意：等号、加减号等运算符两侧也不要有空格（如 `$a=b+c$` 而非 `$a = b + c$`）

#### HTML 架构图语言要求：必须使用中文

**重要**: 生成的 `analyse.html` 架构流程图中的**所有文字描述必须使用中文**。

**中文化要求**：
- HTML 页面标题使用中文
- Mermaid 流程图中的节点标签使用中文
- 模块名称使用中文（如 Vision Encoder → 视觉编码器）
- 图表说明和注释使用中文
- 核心技术术语保留英文（如 V-JEPA 2、ViT-Large、Transformer）
- 示例：
  - ✅ "视觉编码器 (V-JEPA 2)"
  - ✅ "输入: 视频帧序列"
  - ✅ "输出: 动作Token"
  - ❌ "Vision Encoder (V-JEPA 2)"
  - ❌ "Input: Video Frames"

**⚠️ Mermaid 箭头语法（防止语法错误）**：
- **必须使用 ASCII 箭头**，禁止使用 Unicode 箭头字符
- ✅ 正确语法：`-->` (实线), `-.->` (虚线), `==>` (粗箭头)
- ❌ 错误语法：`→`, `-.→`, `-->→` (会导致 Mermaid 渲染失败)
- 历史问题：2025-02-27 发现 36 个 HTML 文件使用了 Unicode 箭头导致语法错误

**⚠️ 生成HTML后必须检查（强制执行）**：

在生成 `analyse.html` 后，**必须**立即执行以下自动校验和修复：

```bash
# 步骤1：检查是否包含Unicode箭头
UNICODE_COUNT=$(grep -c "→\|←\|↓\|↑" analyse.html || echo "0")

if [ "$UNICODE_COUNT" -gt 0 ]; then
    echo "⚠️ 发现 $UNICODE_COUNT 个Unicode箭头，自动修复中..."

    # 步骤2：自动修复
    sed -i '' 's/→/-->/g' analyse.html
    sed -i '' 's/←/<--/g' analyse.html
    sed -i '' 's/↓/-->/g' analyse.html
    sed -i '' 's/↑/-->/g' analyse.html

    echo "✅ Unicode箭头已修复"

    # 步骤3：验证修复结果
    REMAINING=$(grep -c "→\|←\|↓\|↑" analyse.html || echo "0")

    if [ "$REMAINING" -eq 0 ]; then
        echo "✅ 验证通过：无Unicode箭头"
    else
        echo "❌ 警告：仍有 $REMAINING 个Unicode箭头"
    fi
else
    echo "✅ analyse.html无Unicode箭头，无需修复"
fi
```

**集成到生成流程**：

在调用subagent或生成analyse.html后，立即执行：

```bash
# 生成analyse.html
[subagent生成HTML]

# 自动校验和修复（强制执行）
bash scripts/validate_html.sh sim2real_1/DriveVLA-W0/analysis/analyse.html

# 或直接执行sed命令
sed -i '' 's/→/-->/g' sim2real_1/DriveVLA-W0/analysis/analyse.html
sed -i '' 's/←/<--/g' sim2real_1/DriveVLA-W0/analysis/analyse.html

# 验证Mermaid可用
open sim2real_1/DriveVLA-W0/analysis/analyse.html
```

**检查清单**（每次生成analyse.html后）：
- [x] 生成HTML后立即检查Unicode箭头
- [x] 发现则自动修复（sed替换）
- [x] 重新检查确认无Unicode箭头
- [ ] 在浏览器中打开验证Mermaid正常渲染

#### 主 Agent 的验证职责

在收到 subagent 结果后，主 agent 也应该：

1. 检查生成的 `after_read_paper.md` 中的标题是否正确
2. 对比 arXiv ID 和预期标题
3. 如果发现错误，立即使用改进的 prompt 重新分析

### 参考文档

详细的防错措施和模板，请参考：
- `paper_analysis_template.md` - 完整的分析流程和 prompt 模板
- 包含历史错误案例和防止措施

## 相关文件

- 简化参数脚本: scripts/run_task_auto_simple.sh ⭐
- 批量处理脚本: scripts/run_task_auto_batch.sh
- 单个论文脚本: scripts/run_task_auto.sh
- 分析模板文档: paper_analysis_template.md
- 输出目录: `<task_dir>/<论文标题>/analysis/`
- 输出文件: `<task_dir>/<论文标题>/analysis/<论文标题>.md` 和 `<论文标题>.html`

**示例输出路径**：
```
task_1_vla/
├── InternVLA-A1/              # 简短文件夹名
│   ├── download_ref/
│   │   └── 2601.02456.pdf
│   └── analysis/
│       ├── InternVLA-A1.md        # 与文件夹名一致
│       └── InternVLA-A1.html      # 与文件夹名一致
└── compare.md (如果使用 -comp 参数)
```

**实际案例**：
```
v-jepa_comps/
├── V-JEPA 2/                  # 而非 arxiv-2506.09985/
│   └── analysis/
│       ├── V-JEPA 2.md        # 而非 after_read_paper.md
│       └── V-JEPA 2.html      # 而非 analyse.html
├── Alpamayo-R1/               # 而非 arxiv-2511.00088/
│   └── analysis/
│       ├── Alpamayo-R1.md
│       └── Alpamayo-R1.html
├── SAM 3/                     # 而非 arxiv-2511.16719/
│   └── analysis/
│       ├── SAM 3.md
│       └── SAM 3.html
└── CLIP/                      # 而非 arxiv-2103.00020/
    └── analysis/
        ├── CLIP.md
        └── CLIP.html
```

## 横向比较分析（-comp 参数）⭐

### 功能说明

当使用 `-comp` 参数时，task_auto 将在完成所有论文的逐个分析后，生成横向比较文档。

### 使用方式

```bash
/task_auto -link {url1,url2,url3} -dir task_1_vla -comp
```

### 执行流程

1. **阶段 1：逐个分析**
   - 下载所有论文 PDF
   - 生成每篇论文的 `analysis/after_read_paper.md`
   - 生成每篇论文的 `analysis/analyse.html`

2. **阶段 2：横向比较**
   - 读取所有已生成的分析文档
   - 提取关键信息进行对比
   - 生成 `<task_dir>/compare.md`
   - 可选生成 `<task_dir>/compare.html`

### 输出文件

#### compare.md - 横向对比文档

**内容结构**：
```markdown
# 论文横向对比分析

## 1. 基本信息对比
| 论文 | arXiv ID | 发布时间 | 机构 |
|------|----------|----------|------|
| ... | ... | ... | ... |

## 2. 技术路线对比
| 论文 | Vision Encoder | Language Model | 融合方式 | 创新点 |
|------|---------------|----------------|----------|--------|
| ... | ... | ... | ... | ... |

## 3. 性能对比
| 论文 | MMMU | DocVQA | MathVista | 平均分 |
|------|------|--------|-----------|--------|
| ... | ... | ... | ... | ... |

## 4. 训练资源对比
| 论文 | GPU数量 | 训练时长 | 数据规模 | 预训练数据 |
|------|---------|----------|----------|------------|
| ... | ... | ... | ... | ... |

## 5. 优劣势分析
### 5.1 各论文优势
### 5.2 各论文局限性
### 5.3 适用场景对比

## 6. 技术演进趋势
分析这些论文反映的技术发展趋势

## 7. 选型建议
基于对比结果，为不同场景推荐最合适的方案

## 8. 基于知识库的深度对比
跨 task1/2/3 引用相关资源进行深度分析
```

#### compare.html - 对比流程图（可选）

**内容**：
- 多个模型架构的并排对比图
- 技术路线演进图
- 性能雷达图
- 交互式对比表格

### 适用场景

**推荐使用 -comp 的情况**：
- 对比 Top 5 VLA 模型（task1）
- 对比多种 Vision Encoder（task2）
- 对比不同训练方法（task3）
- 技术选型决策
- 文献综述

**不推荐使用的情况**：
- 只有 1 篇论文（无法对比）
- 论文主题差异太大（对比意义不大）

### 示例

```bash
# 对比 Top 3 VLA
/task_auto -link {
  https://arxiv.org/abs/2312.14238,
  https://arxiv.org/abs/2508.02324,
  https://arxiv.org/abs/2601.02456
} -dir task_1_vla -comp

# 输出：
# - task_1_vla/InternVL3: Vision-Language Model/analysis/InternVL3: Vision-Language Model.md
# - task_1_vla/InternVL3: Vision-Language Model/analysis/InternVL3: Vision-Language Model.html
# - task_1_vla/CLIP: Contrastive Learning/analysis/ (论文2分析)
# - task_1_vla/DINOv2: Self-Supervised Learning/analysis/ (论文3分析)
# - task_1_vla/compare.md (横向对比)
# - task_1_vla/compare.html (对比流程图)
```

### 三种对比模式详细对比

| 特性 | -comp（完整） | -only-comp（快速） | -comp-deep-only（深度） |
|------|-------------|------------------|---------------------|
| **逐个深度分析** | ✅ 8章/篇 | ❌ 无 | ❌ 无 |
| **PDF 阅读方式** | 完整阅读 | 快速提取 | **完整阅读** |
| **after_read_paper.md** | ✅ 每篇都有 | ❌ 无 | ❌ 无 |
| **analyse.html** | ✅ 每篇都有 | ❌ 无 | ❌ 无 |
| **对比文档** | compare.md (10章) | compare.md (10章) | **deep_comp.md (15章)** |
| **对比HTML** | compare.html (8图) | compare.html (8图) | **deep_comp.html (14图)** |
| **对比章节数** | 10 | 10 | **15** |
| **对比详细度** | 详细 | 适中 | **非常详细** |
| **预计字数** | 15,000-20,000 | 10,000-15,000 | **30,000-50,000** |
| **知识库引用** | 10-15个 | 10-15个 | **20-30个** |
| **处理时间** | 最长（2-4h） | 最短（10-20min） | **中等（30-60min）** |
| **适用场景** | 完整研究 | 快速调研 | **深度选型/综述** |

**推荐使用场景**：

1. **初步调研** → `-only-comp`（快速了解）
2. **深度选型** → `-comp-deep-only`（详细对比）⭐ 推荐
3. **学术研究** → `-comp`（每篇都需要详细分析）

**为什么推荐 -comp-deep-only**：
- ✅ 对比深度高（15章 vs 10章）
- ✅ 不生成单独分析文档（节省时间）
- ✅ 完整阅读理解（非快速提取）
- ✅ 知识库深度整合（20-30个资源）
- ✅ 兼顾深度和效率

## 飞书云文档自动上传（-upload 参数）⭐新功能

### 功能说明

当使用 `-upload` 参数时，task_auto 将在完成论文分析后，自动将生成的 md 和 html 文件上传到飞书云文档，并创建与本地路径对应的文档结构。

### 使用方式

```bash
# 基础用法：分析+上传
/task_auto -link {url1,url2,url3} -dir task_1_vla -upload

# 组合用法：对比+上传
/task_auto -link {url1,url2,url3} -dir task_1_vla -comp -upload
```

### 执行流程

#### 阶段 1：论文分析（同常规流程）

1. 下载论文 PDF
2. 生成阅读笔记（md）
3. 生成架构流程图（html）
4. 可选：生成横向对比文档（-comp）

#### 阶段 2：飞书上传

1. **扫描生成的文件**：
   - 自动识别 `analysis/` 目录下的 md 和 html 文件
   - 添加到上传队列（`.feishu_upload_queue.json`）

2. **创建文档结构**：
   在飞书个人文档中创建与本地路径对应的文档结构

   **示例**：本地路径 `work_with_paper/task_1_vla/No1_InternVL3-78B/analysis/InternVL3-78B.md`

   飞书结构：
   ```
   个人文档/
   └── work_with_paper/              # 根文档
       └── task_1_vla/               # 子文档
           └── No1_InternVL3-78B/    # 子文档
               └── analysis/          # 子文档
                   └── InternVL3-78B  # 最终文档（md内容）
   ```

3. **上传文件内容**：
   - MD 文件：直接上传 Markdown 内容
   - HTML 文件：转换为 Markdown code block 或创建独立文档

4. **记录上传结果**：
   - 保存飞书文档链接到 `.feishu_upload_log.json`
   - 记录上传时间和状态
   - 支持查看上传历史

### 输出文件

#### .feishu_upload_queue.json - 上传队列

记录待上传的文件列表：
```json
[
  {
    "id": 1,
    "file_path": "task_1_vla/InternVL3/analysis/InternVL3.md",
    "doc_path": "work_with_paper/task_1_vla/InternVL3/analysis",
    "doc_name": "InternVL3",
    "file_type": "md",
    "status": "pending",
    "added_at": "2026-02-28T10:00:00",
    "uploaded_at": null,
    "feishu_url": null
  }
]
```

#### .feishu_upload_log.json - 上传日志

记录已上传的文档信息：
```json
[
  {
    "id": 1,
    "file_path": "task_1_vla/InternVL3/analysis/InternVL3.md",
    "doc_name": "InternVL3",
    "feishu_url": "https://my.feishu.cn/docx/xxx",
    "uploaded_at": "2026-02-28T10:05:00",
    "status": "completed"
  }
]
```

### 管理上传队列

可以使用 Python 脚本手动管理上传队列：

```bash
# 查看上传队列
python scripts/feishu_uploader.py show

# 添加单个文件到队列
python scripts/feishu_uploader.py add task_1_vla/InternVL3/analysis/InternVL3.md

# 扫描整个目录并添加到队列
python scripts/feishu_uploader.py scan task_1_vla

# 清空上传队列
python scripts/feishu_uploader.py clear
```

### Claude Code 处理上传队列

当检测到上传队列文件（`.feishu_upload_queue.json`）存在时，Claude Code 会：

1. 读取队列中的待上传文件
2. 逐个使用飞书 MCP 工具上传
3. 更新上传状态和飞书链接
4. 生成上传报告

**手动触发上传**（在队列文件存在时）：
```
用户: "上传队列中的文件到飞书"
Claude: [读取队列 → 逐个上传 → 更新状态]
```

### 使用示例

#### 示例 1: 单次分析+上传

```bash
/task_auto -link {https://arxiv.org/abs/2312.14238} -dir task_1_vla -upload

# 流程：
# 1. 下载论文 → task_1_vla/InternVL3/download_ref/2312.14238.pdf
# 2. 生成分析 → task_1_vla/InternVL3/analysis/InternVL3.md
# 3. 生成流程图 → task_1_vla/InternVL3/analysis/InternVL3.html
# 4. 上传到飞书 → 个人文档/work_with_paper/task_1_vla/InternVL3/analysis/InternVL3
# 5. 记录链接 → .feishu_upload_log.json
```

#### 示例 2: 批量对比+上传

```bash
/task_auto -link {url1,url2,url3} -dir task_1_vla -comp -upload

# 流程：
# 1. 分析 3 篇论文（生成各自的 md/html）
# 2. 生成横向对比文档 compare.md
# 3. 上传所有文件到飞书（包括对比文档）
# 4. 飞书结构：
#    work_with_paper/task_1_vla/
#    ├── InternVL3/analysis/InternVL3 (文档)
#    ├── CLIP/analysis/CLIP (文档)
#    ├── DINOv2/analysis/DINOv2 (文档)
#    └── compare (对比文档)
```

#### 示例 3: 仅上传（不重新分析）

如果已经有分析文件，只想上传：

```bash
# 添加到上传队列
python scripts/feishu_uploader.py scan task_1_vla

# 然后通知 Claude Code
用户: "上传队列中的文件到飞书"
Claude: [执行上传]
```

### 注意事项

1. **飞书授权**：首次使用需要完成飞书 OAuth 授权
2. **文档权限**：上传的文档默认为私有，可在飞书中手动设置共享
3. **路径映射**：本地路径会原样映射到飞书文档结构
4. **重复上传**：相同路径的文档会创建新版本，不会覆盖旧文档
5. **上传限制**：单个文档大小不超过 20MB（Markdown 通常不会超过）

### 适用场景

✅ **推荐使用 -upload**：
- 需要在飞书中查看和分享论文分析
- 团队协作需要统一的文档管理
- 需要在移动端查看分析结果
- 定期追踪论文进展并归档

❌ **不推荐使用**：
- 仅本地使用，不需要云端备份
- 分析文件包含敏感信息
- 网络环境不稳定

## 参考知识库

本项目维护了一个统一的参考资源知识库：`docs/references.yaml`

**知识库内容**：
- Task 1 VLA 数据源（排行榜、评测工具、基准测试）
- Task 2 Encoder 官方仓库和基准测试
- Task 3 训练流程官方文档和框架
- 通用工具（实验管理、文献管理）

**使用方式**：
- 所有资源默认 `status: "active"`，可用于论文搜索和参考
- 不需要的资源可注释掉或设置 `status: "inactive"`
- 支持精简的增删，保持知识库更新

**查看知识库**：参见 `docs/references.yaml`

## 论文标题提取和文件命名

### 标题提取方式

1. **从 arXiv API 提取**：
   - 对于 arXiv 链接，使用 arXiv API 获取论文元数据
   - 提取 `title` 字段作为论文标题
   - 保留原始标题格式（大小写、标点符号、冒号、空格）

2. **从 PDF 提取**：
   - 对于非 arXiv 链接，读取 PDF 第一页
   - 提取论文标题（通常是最大字体的文本）
   - 保留原始格式

### 文件和文件夹命名规则

**文件夹命名**（推荐简短格式）：
```
<task_dir>/<简短模型名>/
```
- 示例：`task_1_vla/InternVLA-A1/`（而非完整标题）
- 示例：`task_2_encoder/ViT/`（而非 ViT: An Image is Worth 16x16 Words/）
- 示例：`v-jepa_comps/V-JEPA 2/`（而非 arxiv-2506.09985/）

**Markdown 文件命名**：
```
<task_dir>/<简短文件夹名>/analysis/<简短文件夹名>.md
```
- 使用与文件夹相同的简短名称作为文件名
- 示例：`V-JEPA 2/analysis/V-JEPA 2.md`
- 示例：`Alpamayo-R1/analysis/Alpamayo-R1.md`
- 示例：`SAM 3/analysis/SAM 3.md`
- 文件内容的一级大标题使用完整论文标题

**HTML 文件命名**：
```
<task_dir>/<简短文件夹名>/analysis/<简短文件夹名>.html
```
- 使用与文件夹相同的简短名称作为文件名
- 示例：`V-JEPA 2/analysis/V-JEPA 2.html`
- 示例：`Alpamayo-R1/analysis/Alpamayo-R1.html`
- 示例：`SAM 3/analysis/SAM 3.html`
- HTML 页面标题使用完整论文标题

### 命名优势

✅ **简短易读**：文件夹和文件名都直观（V-JEPA 2 vs arxiv-2506.09985）
✅ **易于查找**：通过模型名快速定位，无需记忆 arXiv ID
✅ **避免过长路径**：防止文件系统路径长度限制问题
✅ **命令行友好**：文件名简短，便于 tab 补全
✅ **一致性**：文件夹名与文件名保持一致（V-JEPA 2/ → V-JEPA 2.md）
✅ **易于引用**：在文档中引用时更清晰（`见 V-JEPA 2.md` 而非 `见 after_read_paper.md`）
✅ **保留完整信息**：Markdown 和 HTML 内部仍使用完整论文标题
