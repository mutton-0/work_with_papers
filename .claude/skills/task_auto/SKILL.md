---
name: task_auto
description: 自动分析论文：输入单个或多个 PDF 链接，自动下载、创建目录结构并生成分析报告，文件夹名称自动从论文标题提取关键词
---

# 自动论文分析

自动化论文处理流程：接收单个或多个 PDF 链接，下载论文，自动提取论文标题并生成简短模型名作为文件夹名称和文件名称，创建标准化目录结构，并辅助生成完整的分析报告。

## ⚠️ 重要执行原则

### 1. 自动执行，不询问确认
- ✅ 分析过程一律**自动执行**，不询问用户确认
- ✅ 下载、创建目录、生成文件都自动完成
- ✅ 检测和修复 HTML 也自动执行

### 2. 后台验证，不弹窗
- ❌ **不要使用 `open` 命令打开 HTML 文件**（会弹窗干扰用户）
- ✅ 使用脚本后台验证 Mermaid 渲染
- ✅ 只在发现无法自动修复的问题时才报告给用户

### 3. 静默处理流程
```bash
# ❌ 错误示例：会弹窗
open analyse.html

# ✅ 正确示例：后台验证
python3 scripts/validate_single_mermaid.py analyse.html

# 如果发现问题，自动修复
if [ $? -ne 0 ]; then
    # 自动修复，不弹窗
    python3 scripts/fix_single_mermaid.py analyse.html <block_num>
fi
```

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

3. **完整的分析流程**

   **步骤 3.1：提取关键 Figure 和 Table 截图**
   ```bash
   python3 scripts/extract_key_figures.py \
       <pdf_path> \
       <analysis_dir>/figures \
       200 \  # DPI
       15     # 最低分数（只提取重要Figure）
   ```

   **步骤 3.2：生成中文阅读笔记（带图片引用）**
   - 生成 `<name>.md` - 包含 `![Figure X](figures/figureX.png)` 引用
   - 8章完整结构
   - 在关键位置嵌入Figure引用

   **步骤 3.3：生成中文 Mermaid 架构图（分层结构+公式严谨性）**

   生成 `<name>.html` - Mermaid 流程图

   **⚠️ 关键改进（2026-03-06）**：

   **采用分层结构**：
   - **大标题**（一级）：宏观流程（如 "1. 整体架构与三阶段流程"）
   - **总体流程图** + **description（包含LaTeX公式）**
   - **小标题**（二级）：具体模块（如 "1.1 Vision Transformer编码器"）
   - **详细模块图** + **description（包含技术细节和公式）**

   **结构示例**：
   ```html
   <div class="diagram-title">1. 整体架构与三阶段流程</div>
   <div class="mermaid">
       <!-- 宏观流程图 -->
       graph LR
           A[输入数据] --> B[预训练]
           B --> C[微调]
           C --> D[下游任务]
   </div>
   <div class="description">
       <strong>三阶段流程</strong>：...<br/>
       训练目标：$\min_\theta \mathcal{L}(\theta)$
   </div>

   <div class="diagram-subtitle">1.1 Vision Transformer编码器</div>
   <div class="mermaid">
       <!-- 编码器详细架构 -->
       graph TD
           A[输入图像] --> B[Patch Embedding]
           B --> C[位置编码]
           C --> D[Transformer Block]
   </div>
   <div class="description">
       <strong>架构细节</strong>：...<br/>
       输入维度：$\mathbb{R}^{B\times H\times W\times 3}$
   </div>

   <div class="diagram-subtitle">1.2 Transformer预测器时间建模</div>
   <div class="mermaid">
       <!-- 预测器详细架构 -->
   </div>
   <div class="description">
       <strong>时间建模</strong>：...<br/>
       预测损失：$\mathcal{L}_{pred}=\|...\|_1$
   </div>
   ```

   **⚠️ 生成时必须遵守的铁律**：

   **Mermaid 节点中完全不使用数学公式**：
   - ❌ 任何下标 `_`
   - ❌ 任何上标 `^`
   - ❌ 任何花括号 `{}`
   - ❌ 任何 LaTeX 命令

   **生成策略**：
   - ✅ 节点使用纯文字：`[基础策略]`, `[数据收集]`, `[价值函数V]`
   - ✅ 复杂公式放在 `<div class="description">` 中：
     ```html
     <div class="description">
         策略表示为 $\pi_\theta$，价值函数为 $V_{sim}(s)$
     </div>
     ```
   - ✅ 在图的上方或下方添加符号说明

   **CSS 样式（保持旧版本风格）**：
   ```css
   .diagram-title {
       font-weight: bold;
       margin-top: 40px;
       font-size: 20px;
       color: #1976D2;
       background: #E3F2FD;
       padding: 10px;
       border-radius: 5px;
   }
   .diagram-subtitle {
       font-weight: bold;
       margin-top: 25px;
       font-size: 17px;
       color: #0288D1;
       background: #F1F8FB;
       padding: 8px 15px;
       border-radius: 4px;
       border-left: 4px solid #0288D1;
   }
   .description {
       background: #FFF3E0;
       padding: 20px;
       border-left: 5px solid #FF9800;
       margin: 20px 0;
       border-radius: 5px;
       line-height: 1.8;
   }
   .description strong {
       color: #E65100;
   }
   ```

   **检测问题图数量**：
   - 如果检测出 > 3 个问题图：建议**重新生成**，而非逐个修复
   - 如果检测出 ≤ 3 个问题图：逐个修复即可

   **生成后立即验证**（不弹窗）：
   ```bash
   python3 scripts/validate_single_mermaid.py <name>.html

   # 如果发现问题：
   if [ $? -ne 0 ]; then
       问题图数=$(统计)
       if [ $问题图数 > 3 ]; then
           # 重新生成（更简化的节点文字）
           重新生成
       else
           # 逐个修复
           python3 scripts/fix_single_mermaid.py <name>.html <block_num>
       fi
   fi
   ```

   **步骤 3.4：生成带截图的 HTML**

   **⚠️ 重要：必须使用 v3 脚本（修复公式被误解析问题）**

   ```bash
   python3 scripts/md_to_feishu_html_v3.py <name>.md <name>_with_images.html
   ```

   **v3 脚本改进**（2026-03-05）：
   1. ✅ **公式保护机制**：转换前保护所有公式，避免被 Markdown 误解析
   2. ✅ **修复下标问题**：公式内的 `_` 不会被误解析为斜体（`<em>`）
   3. ✅ **支持双美元符号**：`$$...$$` 块级公式正确渲染
   4. ✅ **MathJax 3.2 配置**：正确支持行内和块级公式

   **工作原理**：
   ```
   原始 MD 
     ↓ 
   保护公式（替换为 HTML 注释占位符）
     ↓ 
   Markdown 转 HTML（不会处理 HTML 注释）
     ↓ 
   恢复公式（占位符替换回公式）
     ↓ 
   最终 HTML（公式完整无损）
   ```

   **MathJax 配置（已自动包含在 v3 脚本）**：
   ```javascript
   window.MathJax = {
       tex: {
           inlineMath: [['$', '$'], ['\\(', '\\)']],      // 行内公式
           displayMath: [['$$', '$$'], ['\\[', '\\]']],   // 块级公式
           processEscapes: true,
           processEnvironments: true
       },
       chtml: {
           scale: 0.9,
           matchFontHeight: false
       }
   };
   ```

   **常见问题修复**：
   
   **问题 1：公式内的下标被误解析**
   - ❌ 错误：`$\bar{E}_{\phi}$` → `$\bar{E}<em>{\phi}$</em>`
   - ✅ 正确：使用 v3 脚本自动修复

   **问题 2：长公式被截断**
   - 现象：Teacher-forcing损失公式显示不完整
   - 原因：Markdown 库解析问题
   - 解决：v3 脚本的公式保护机制自动解决

   **问题 3：$$...$$ 不被识别**
   - 检查：MathJax 配置中 `displayMath: [['$$', '$$'], ...]`
   - 确认：v3 脚本已包含正确配置

   **输出结果**：
   - 生成 `<name>_with_images.html` - 图片Base64嵌入
   - 从 `<name>.md` 生成，自动嵌入 figures/ 中的图片
   - 所有公式正确渲染，无误解析
   - 自动在浏览器中打开预览

   **验证公式质量**（可选）：
   ```bash
   # 检查公式数量和格式
   python3 scripts/md_to_feishu_html_v3.py <name>.md
   # 会输出：
   # 📊 公式统计：
   #    - 行内公式（$...$）：42 个
   #    - 块级公式（$$...$$）：4 个
   #    - 总计：46 个
   ```


   **步骤 3.5：生成飞书上传版本**
   - 生成 `<name>_feishu.md` - 图片改为文字标注
   - 格式：`> **💡 原文Fig X**: 描述`

   **步骤 3.5.5：验证 `_with_images.html` 质量（新增）**

   **必须验证（生成前）**：
   ```bash
   # 验证 1: 检查列表缩进（生成 HTML 前）⭐
   grep -n "^   -" <name>.md
   # 如果有输出，说明有 3 空格子列表，需要修复

   # 修复列表缩进
   if grep -q "^   -" <name>.md; then
       python3 scripts/fix_list_indentation.py <name>.md
       echo "✅ 已修复列表缩进"
   fi
   ```

   **必须验证（生成后）**：
   ```bash
   # 验证 2: 检查图片
   python3 scripts/validate_with_images_html.py <name>_with_images.html

   # 验证 3: 检查 figures 目录截图质量
   python3 scripts/validate_figure_quality.py figures/

   # 验证 4: 检查公式
   python3 scripts/validate_formula_in_html.py <name>_with_images.html
   ```

   **验证标准**：
   1. ✅ **列表格式正确**（最优先！）：子列表缩进 4 个空格，HTML 编号与 MD 一致
   2. ✅ **公式无误解析**（最重要！）：HTML 中不含 `<em>` 标签破坏公式
   3. ✅ HTML 包含 Base64 图片（`<img src="data:image/png;base64,...">`）
   4. ✅ 图片数量与 figures/ 一致
   5. ✅ 单个图片 < 2MB（避免整页截图）
   6. ✅ 图片尺寸合理（不是 1700x2200 这种整页尺寸）
   7. ✅ 宽高比正常（0.3 < ratio < 3.0）
   8. ✅ **Figure 截图完整**（包含图表上半部分+下半部分+图注）

   **如果验证失败**：

   **问题 1：列表编号混乱**（最优先修复）⭐
   - 症状：HTML 编号与 MD 不一致（1,2 变成 1,2,3,4,5...）
   - 原因：子列表缩进只有 3 个空格
   - 解决：
     ```bash
     python3 scripts/fix_list_indentation.py <name>.md
     rm <name>_with_images.html
     python3 scripts/md_to_feishu_html_v3.py <name>.md <name>_with_images.html
     ```

   **问题 2：公式被误解析**（最严重）
   - 症状：公式中出现 `<em>` 标签
   - 原因：没有使用 v3 脚本
   - 解决：
     ```bash
     rm <name>_with_images.html
     python3 scripts/md_to_feishu_html_v3.py <name>.md <name>_with_images.html
     ```

   **问题 3：图片问题**
   - **无图片** → 不合格！必须修复：
     1. 检查 figures/ 是否有截图
     2. 如无截图：调低筛选分数（尝试 10-15-20）
     3. 如有截图但未引用：重新生成 `<name>.md` 添加图片引用
     4. 重新生成 `<name>_with_images.html`
   - **图片过大** → 重新提取，提高筛选分数（25-30）
   - **图片数量不一致** → 检查 MD 引用是否完整
   - **图片不完整**（缺上半部分）→ 检查截图工具参数，确保完整截取

   **重要原则**：
   - ❌ `_with_images.html` 没有图片 = 不合格
   - ✅ 必须包含至少1张 Figure 或 Table 截图
   - ✅ 如果论文确实无图，调低筛选分数重试（10分）

   **步骤 3.6：清理临时文件（强制执行）**

   **必须清理**：
   ```bash
   # 删除所有备份文件
   find <task_dir>/ -type f \( \
       -name "*.backup*" \
       -o -name "*before_fix*" \
       -o -name "*.original" \
       -o -name "*.bak" \
   \) -delete

   # 删除 .DS_Store
   find <task_dir>/ -name ".DS_Store" -delete

   # 删除临时缓存
   rm .need_fix.json .scan_projects.json .temp_rename -rf 2>/dev/null

   echo "✅ 已清理临时文件"
   ```

   **analysis 目录最终状态**：
   ```
   analysis/
   ├── figures/                    # Figure截图目录
   │   ├── figure1.png
   │   ├── figure2.png
   │   └── figures_index.md
   ├── <name>.md                   # 原始笔记（带图）
   ├── <name>.html                 # Mermaid架构图
   ├── <name>_with_images.html     # 带截图HTML
   └── <name>_feishu.md            # 飞书版本
   ```

   **只保留这些文件，其他全部删除**

4. **最终的目录结构**
   ```
   <task_dir>/<简短模型名>/
   ├── .claude/
   │   └── SKILL.md                    # 执行指导
   ├── download_ref/
   │   └── <arxiv-id>.pdf              # 下载的 PDF
   └── analysis/
       ├── figures/                     # Figure 和 Table 截图
       │   ├── figure1.png
       │   ├── figure2.png
       │   ├── table1.png
       │   └── figures_index.md
       ├── <name>.md                    # 阅读笔记（带图片引用）⭐
       ├── <name>.html                  # Mermaid 架构图⭐
       ├── <name>_with_images.html      # 带截图HTML（Base64）⭐
       └── <name>_feishu.md             # 飞书上传版本⭐
   ```

   **4个核心文件说明**：
   1. **`<name>.md`**: 原始阅读笔记，包含 `![Figure](figures/figureX.png)` 真实图片引用
   2. **`<name>.html`**: Mermaid 交互式流程图，纯流程图无截图
   3. **`<name>_with_images.html`**: 基于 `<name>.md` 生成，图片Base64嵌入，用于本地查看
   4. **`<name>_feishu.md`**: 基于 `<name>.md` 生成，图片改为 `> **💡 原文Fig X**: 描述`，用于飞书上传

   **注意**：
   - 文件夹名称：使用简短模型名（如 `SGFT/`、`TRANSIC/`、`DriveVLA-W0/`）
   - 所有文件名都使用项目名称（如 `SGFT.md`, `SGFT.html`）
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

**⚠️ 最常见错误：漏掉图表的上半部分**
- ❌ 错误：只截取了图注附近的部分内容（下半部分），漏掉了上方的主要图表
- ✅ 正确：从图表的**顶部**开始截取，包含完整的视觉内容

**截图范围（关键）**：
- ✅ **图表内容（上半部分）**：完整的架构图、流程图、对比图、示意图
  - ⚠️ 必须从图表的**最顶部**开始（标题、图表主体）
  - ⚠️ 不要从中间或下方开始截取
- ✅ **图注文字（下半部分）**：通常格式为"Figure X: 描述文字"
- ✅ 完整截取范围：图表顶部 → 图表主体 → 图注文字
- ❌ 不包含图注下方的正文段落

**识别方法（改进）**：
1. 查找"Figure X:"标注（X为数字）
2. **向上扫描**，找到图表的**顶部边界**
   - 查找图表标题（通常在图表最上方，加粗或大字体）
   - 查找图表主体的起始位置
   - 查找大块空白区域的上边界
3. **确定截取区域**：
   - 起点：图表顶部（标题或主体起始）
   - 终点：图注文字结束
4. **验证完整性**：
   - 检查是否包含完整的视觉元素（框图、箭头、标注等）
   - 检查是否包含图注文字
   - 如果缺失内容，向上扩展截取范围

**检查清单**：
- [ ] 图表标题（如果有）
- [ ] 完整的图表主体（架构图、流程图等）
- [ ] 所有图表内的标注和说明文字
- [ ] 完整的图注文字（"Figure X: ..."）
- [ ] 没有漏掉上方内容

**2. Table截图规范**

**截图范围**：
- ✅ **表格内容**：实际的数据表格（横竖线构成）
- ✅ **表注文字**：通常格式为"Table X: 描述文字"
- ⚠️ **表注位置可能在上方或下方**（需要通过识别表格横竖线确认）

**识别方法**：
1. 查找"Table X:"标注
2. **识别表格位置**：
   - 检测横竖线（表格特征）
   - 表格可能在表注**上方**或**下方**
3. **截取策略**：
   - 如果表格在上方：截取 **表格 + 下方表注**
   - 如果表格在下方：截取 **上方表注 + 表格**
4. ❌ 不包含表格上下的正文段落

**表格识别特征**：
- 横线：`─`, `━`, `|`, 连续的 `-` 或 `_`
- 竖线：`│`, `┃`, `|`
- 表格框架：`┌`, `└`, `┐`, `┘`, `├`, `┤`
- 连续的表格行（多行文字对齐排列）

**实现建议（Python）**：
```python
import re

def has_table_structure(text):
    """检测文本块是否包含表格"""
    # 方法1: 检测横竖线字符
    if re.search(r'[─━│┃├┤┬┴┼]', text):
        return True

    # 方法2: 检测连续的竖线分隔
    lines = text.split('\n')
    pipe_lines = [l for l in lines if l.count('|') >= 2]
    if len(pipe_lines) >= 3:  # 至少3行有竖线 = 表格
        return True

    return False

# 确定表格位置后，截取表格+最近的"Table X:"标注
```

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
    15     # 最低分数（只提取重要Figure，范围5-30）
```

**筛选分数建议**：
- **5-10分**：非常宽松，提取几乎所有 Figure（用于找不到图时兜底）
- **15分**：宽松，提取较多 Figure（推荐首次尝试）
- **20分**：标准，提取主要 Figure
- **25分**：严格，只提取最关键的 Framework 图
- **30分**：极严格，可能漏掉一些有用的图

**渐进式提取策略**：
```bash
# 1. 首次尝试：标准分数
python3 scripts/extract_key_figures.py 论文.pdf analysis/figures 200 15

# 2. 如果无图：降低到10
python3 scripts/extract_key_figures.py 论文.pdf analysis/figures 200 10

# 3. 仍无图：降低到5（几乎提取所有）
python3 scripts/extract_key_figures.py 论文.pdf analysis/figures 200 5

# 4. 还无图：手动提取关键图
# 查找包含论文标题关键词或方法名的图片
```

**工作原理**：
- **关键词检测**（2026-03-06更新）：
  - **架构类**（高权重10分）：framework, architecture, **overview**, structure
  - **训练/推理类**（高权重9-10分）：**training**, pretraining, **inference**, prediction
  - **模型组件类**（高权重10分）：**encoder**, **decoder**, **predictor**, **probe**, **mask**
  - **流程图类**（高权重7-8分）：**arrow**, flow, process, **stage**, **multistage**
  - **领域类**：sim-to-real, reality gap, transfer
  - **方法类**：method, workflow, flowchart, pipeline, diagram
  - **论文标题关键词**：例如 "SGFT", "TRANSIC", "DriveVLA", "V-JEPA"
- 自动定位图片和图注的位置
- **精确截取**：只包含图片+图注，不包含周围正文
- 自动去重，选择最佳版本
- **前3个Figure优先**：通常 Figure 1-3 包含架构图

**新增关键词说明**（针对V-JEPA等论文）：
- ✅ **overview** → 识别为总览图（如 "V-JEPA 2 Overview"）
- ✅ **training/inference** → 识别训练/推理流程图（如 "Multistage training"）
- ✅ **encoder/decoder/predictor/probe** → 识别模型关键模块
- ✅ **mask/masking** → 识别掩码机制相关图
- ✅ **arrow/stage/multistage** → 识别流程图元素

**检测规则改进**（2026-03-05）：
1. ✅ 图片包含论文标题关键词 → 可能是流程图
2. ✅ 图片包含方法名或简称 → 可能是流程图
3. ✅ 图注包含 "sim-to-real", "reality gap" → 领域关键图
4. ✅ 前3个 Figure 自动加分（通常是主要架构图）

**提取后必须验证质量**：
```bash
python3 scripts/validate_figure_quality.py analysis/figures/
```

**验证内容**：
1. ✅ 每张图片大小 < 2MB（避免整页截图）
2. ✅ 尺寸不是整页（不是 1700x2200 这种）
3. ✅ 宽高比正常（0.3 < ratio < 3.0）
4. ✅ 分辨率足够（≥ 300px 宽）

**如果验证失败**：
```bash
# 重新提取，提高筛选分数
rm -rf analysis/figures
python3 scripts/extract_key_figures.py 论文.pdf analysis/figures 200 25
```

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

---

## 📄 生成 4 个文件的详细说明

### 文件 1: `<name>.md` - 原始阅读笔记（带图片引用）

**内容要求**：
- 8章完整结构
- 中文撰写（核心术语保留英文）
- **必须包含 Figure 和 Table 引用**
- **列表格式规范**（重要！2026-03-06新增）：
  - 有序列表下的无序子列表必须缩进 **4 个空格**（不是 3 个）
  - 错误：`1. 父项\n   - 子项`（3 空格）
  - 正确：`1. 父项\n    - 子项`（4 空格）
  - 原因：Markdown 标准要求子列表至少 4 空格，否则 HTML 会将子项解析为父列表的一级项

**Figure 引用格式**：
```markdown
## 2. 模型架构

### 2.1 整体框架

![Figure 1: 模型整体架构](figures/figure1.png)
*图1：模型整体架构图，展示了视觉编码器、语言模型和融合模块*

模型采用...（文字说明）

![Figure 2: 详细框架](figures/figure2.png)
*图2：各模块的详细连接关系和数据流*
```

**引用时机**：
- 模型架构章节：引用架构图（Framework、Architecture）
- 实验结果章节：引用性能对比图、结果表格
- 消融实验章节：引用消融结果表

**注意**：
- 图片路径使用相对路径：`figures/figureX.png`
- 必须添加中文图注说明（斜体）
- 图注格式：`*图X：描述*`

---

### 文件 2: `<name>.html` - Mermaid 架构流程图

**内容**：
- 纯 Mermaid 交互式流程图
- 不包含 PDF 截图
- 所有节点标签中文化

**生成后必须执行的检查和修复**：
```bash
# 1. 后台验证（不弹窗）
python3 scripts/validate_single_mermaid.py <name>.html

# 2. 如有问题，逐图修复
if [ $? -ne 0 ]; then
    # 获取问题图编号
    problem_blocks=$(检测输出)

    # 逐个修复
    for block in $problem_blocks; do
        python3 scripts/fix_single_mermaid.py <name>.html $block
        python3 scripts/validate_single_mermaid.py <name>.html $block
    done
fi

# 3. 清理备份文件
find analysis/ -name "*.backup*" -delete
```

---

### 文件 3: `<name>_with_images.html` - 带截图的完整HTML

**⚠️ 重要：内容必须与 `<name>.md` 一致**

**⚠️ 重要：必须使用 v3 脚本（修复公式被误解析问题）**

**生成方式**：
```bash
python3 scripts/md_to_feishu_html_v3.py <name>.md <name>_with_images.html
```

**⚠️ 为什么必须用 v3**：
- v1/v2 脚本：公式中的 `_` 会被 Markdown 误解析为斜体标记 `<em>`
- 例如：`$\bar{E}_{\phi}$` 被错误解析为 `$\bar{E}<em>{\phi}</em>$`
- v3 脚本：在 Markdown 转换**前**保护所有公式，避免误解析

**功能**：
- **直接读取 `<name>.md`** 作为源文件
- **公式保护机制**：转换前保护所有公式，转换后恢复
- 将所有 `![...](figures/figureX.png)` 转换为 `<img src="data:image/png;base64,...">`
- **自动添加 MathJax 3.2 支持**（公式正常渲染）
- 文字内容完全相同（标题、章节、段落、公式）
- 生成单文件 HTML（无需外部图片）

**MathJax 配置**（自动添加）：
```html
<script>
    window.MathJax = {
        tex: {
            inlineMath: [['$', '$'], ['\\(', '\\)']],
            displayMath: [['$$', '$$'], ['\\[', '\\]']]
        },
        chtml: {
            scale: 0.8
        }
    };
</script>
<script src='https://cdn.jsdelivr.net/npm/mathjax@3.0.1/es5/tex-mml-chtml.js'></script>
```

**公式渲染效果**：
- ✅ 行内公式：`$V_{sim}$`, `$\alpha=0.5$` 正常显示
- ✅ 块级公式：`$$\sum_{i=1}^n x_i$$` 正常显示
- ✅ 支持所有 LaTeX 命令（在 HTML 中安全）

**内容一致性**：
- ✅ `<name>_with_images.html` = `<name>.md` 的 HTML 版本 + Base64 图片
- ✅ 文字、章节、公式完全相同
- ✅ 唯一区别：图片从文件引用变为 Base64 嵌入

**用途**：
- 本地查看（完整版，带所有图表）
- 离线分享（单文件，无需图片文件）
- 打印输出

**大小**：通常 0.5-5 MB（取决于图片数量和大小）

**验证内容一致性**：
```bash
# 检查 HTML 是否真的包含图片
python3 scripts/validate_with_images_html.py <name>_with_images.html

# 应该输出：
✅ 包含 X 个图片（X 应该等于 <name>.md 中的图片引用数量）
```

**生成后必须验证**：
```bash
# 验证 1: 检查图片
python3 scripts/validate_with_images_html.py <name>_with_images.html

# 验证 2: 检查公式（最重要！）⭐
python3 scripts/validate_formula_in_html.py <name>_with_images.html
```

**验证内容**：
1. ✅ HTML 中是否包含 Base64 图片（`data:image/png;base64,...`）
2. ✅ 图片数量是否与 figures/ 目录一致
3. ✅ 每张图片大小是否合理（< 2MB，避免整页截图）
4. ✅ 图片尺寸是否合理（不是 1700x2200 这种整页尺寸）
5. ✅ **公式中不含 `<em>` 标签**（最重要！检测公式是否被误解析）

**验证输出示例**：
```
✅ 包含 2 个合格图片
   - 图片1: 0.20 MB (1101x721px)
   - 图片2: 0.40 MB (1101x1102px)
✅ 无公式误解析
```

**如果验证失败**：

**问题 1：未找到图片**
- `❌ 未找到图片` → 检查 `<name>.md` 是否有 `![Figure](figures/...)`
- `⚠️ 图片过大` → 重新提取 figures，提高筛选分数（25-30）

**问题 2：公式被误解析（最严重）**
- 症状：`grep '<em' HTML` 返回结果，例如 `<em 1="1">`, `<em k="k">`
- 原因：**没有使用 v3 脚本**，或使用了错误版本
- 解决：**必须删除错误文件，重新用 v3 脚本生成**
  ```bash
  # 删除错误的 HTML
  rm <name>_with_images.html

  # 重新生成（确保用 v3）
  python3 scripts/md_to_feishu_html_v3.py <name>.md <name>_with_images.html

  # 重新验证
  grep '<em' <name>_with_images.html  # 应该无输出
  ```

---

### 文件 4: `<name>_feishu.md` - 飞书上传版本

**生成方式**：
```bash
python3 scripts/generate_three_formats.py <pdf_path> <analysis_dir>
```

**转换规则**：

**图片引用 → 文字标注**：
```markdown
<!-- 原始 MD -->
![Figure 2: Framework架构](figures/figure2.png)
*图2：SGFT框架详细说明*

<!-- 转换为 feishu MD -->
> **💡 原文Fig 2**: SGFT框架详细说明
```

**Table 引用 → 文字标注**：
```markdown
<!-- 原始 MD -->
![Table 1: 性能对比](figures/table1.png)
*表1：各方法的性能对比结果*

<!-- 转换为 feishu MD -->
> **📊 原文Table 1**: 各方法的性能对比结果
```

**保留内容**：
- ✅ 所有文字说明
- ✅ 所有 LaTeX 公式（飞书支持）
- ✅ 章节结构

**移除内容**：
- ❌ 图片引用 `![...](...)`
- ❌ Equation 截图引用（公式已保留LaTeX）
- ❌ Reference 截图引用

**质量验证**：
```bash
python3 scripts/validate_feishu_md.py <name>_feishu.md

# 如有问题自动修复
python3 scripts/fix_feishu_md.py <name>_feishu.md
```

**用途**：
- 导入到飞书云文档
- 公式能正常渲染
- 图表用文字标注位置，手动上传图片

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

#### HTML 架构图生成要求（关键）

**重要**: 生成 `<name>.html` 时必须遵守以下规则。

**1. 语言要求：必须使用中文**
- HTML 页面标题使用中文
- Mermaid 流程图中的节点标签使用中文
- 模块名称使用中文（如 Vision Encoder → 视觉编码器）
- 核心技术术语保留英文（如 SGFT、ViT-Large、Transformer）

**2. Mermaid 节点公式铁律（最严格，2026-03-05最终版本）**

❌ **完全禁止在节点中使用**：
- 任何下标 `_`（即使单字符，如 `SR_sim`）
- 任何上标 `^`（即使单字符，如 `a^B`）
- 任何花括号 `{}`
- 任何 LaTeX 命令（`\mathcal`, `\mathbb`, `\hat` 等）
- Unicode数学符号+下标上标（如 `∪_m`）
- **双箭头** `-->>`, `==>>` （应为 `-->`, `==>`）

**常见错误**（2026-03-05 发现）：
- `SR_sim`, `SR_real` - 下标
- `p(θ|x_real)` - 下标
- `f_max`, `f_100` - 下标
- `-->>` - 双箭头（Mermaid 不支持）

✅ **只能在节点中使用**：
- 纯文字描述：`[基础策略]`, `[数据收集]`
- 简化变量（无修饰）：`[策略π]`, `[动作a]`, `[数据D]`

**3. 处理公式的正确方式**

**节点中使用纯文字**：
```mermaid
<!-- ❌ 错误：包含公式 -->
A[价值函数<br/>$V_{sim}(s)$]
B[策略<br/>$\pi_\theta$]
C[状态表示<br/>$s_t \in \mathbb{R}^n$]

<!-- ✅ 正确：纯文字描述 -->
A[价值函数V]
B[策略π]
C[状态表示s]
```

**公式放在图的 description 中**：
```html
<div class="description">
    <strong>符号说明</strong>:
    - 价值函数: $V_{sim}(s)$ 表示仿真环境中的价值
    - 策略: $\pi_\theta$ 是参数化策略
    - 状态: $s_t \in \mathbb{R}^n$ 是n维状态向量
</div>
```

**4. 如果必须在节点中标识变量**

使用最简化的形式：
- `V` 而非 `$V_{sim}$`
- `π` 而非 `$\pi_\theta$`
- `数据D` 而非 `$\mathcal{D}$`
- `动作a` 而非 `$a_t^B$`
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

## ⚠️ HTML Mermaid 质量检查（生成后强制执行）

### 为什么需要自动检查

**历史问题**：生成的 HTML 文件经常出现 Mermaid 渲染失败（"Syntax error in text" 炸弹图标），导致流程图无法显示。

**根本原因**：
**Mermaid 节点中不能使用任何数学公式符号（2026-03-05 最终结论）**

❌ **完全禁止**：
- 任何花括号 `{}`
- **任何下标** `_`（即使单字符，如 `$V_sim$`）
- **任何上标** `^`（即使单字符，如 `$a^B$`）
- 任何 LaTeX 命令（`\mathcal`, `\mathbb`, `\mathbf`, `\hat`, `\tilde`）
- 任何特殊符号（`\oplus`, `\ominus`, `\bigcup`）
- **Unicode数学符号 + 下标上标**（如 `∪_m`）

✅ **只能使用**：
- 纯文字描述：`[基础策略]`, `[残差动作]`, `[门控函数]`
- 简单变量名（无任何修饰）：`[策略π]`, `[动作a]`, `[数据D]`
- 中文+简单符号：`[状态s]`, `[函数φ]`

❌ **错误示例**（全部导致炸弹）：
- `$V_{sim}$` - 花括号
- `$V_sim$` - **下标（即使单字符也不行！）**
- `$a^B$` - **上标（即使单字符也不行！）**
- `$\pi_\psi^R$` - 下标+上标
- `∪_m=1^M` - Unicode+下标上标

✅ **正确示例**：
- `策略V` - 纯文字
- `π策略` - 希腊字母+文字
- `基础动作a` - 文字+变量名
- `门控I` - 简化变量

---

## 📋 Base Skill 1: 验证 Mermaid 渲染

### 工具
`scripts/validate_single_mermaid.py`

### 功能
精准检测会导致"Syntax error in text"炸弹的 LaTeX 命令。

### 检测规则
1. **检测危险 LaTeX 字体命令**：`\mathcal{}`, `\mathbb{}`, `\mathbf{}`, `\hat{}`, `\tilde{}`
2. **检测特殊运算符**：`\oplus`, `\ominus`, `\bigcup`, `\bigcap`
3. **检测花括号**：节点中的 `$公式$` 是否包含 `{}`

### 使用方式

```bash
# 检查所有图表
python3 scripts/validate_single_mermaid.py <html_file>

# 只检查特定图（从1开始）
python3 scripts/validate_single_mermaid.py <html_file> 2

# 输出示例：
✅ 图 1: 整体流程
❌ 图 2: 方法详解
   发现 3 个危险命令:
   行5: \mathcal (花体)
      D --> E[数据集$\mathcal{D}$]
   行8: \mathbf (粗体)
      H --> I[向量$\mathbf{q}$]
✅ 图 3: 实验结果
```

### 支持的 HTML 格式
1. `<div class="diagram-title">标题</div><div class="mermaid">`
2. `<h2>标题</h2><div class="mermaid">`
3. 直接 `<div class="mermaid">`（无标题）

### 返回值
- `0`: 所有检查的图表安全
- `1`: 发现问题图表

---

## 📋 Base Skill 2: 验证 with_images.html 图片

### 工具
`scripts/validate_with_images_html.py`

### 功能
验证 `_with_images.html` 是否真的包含 Base64 图片。

### 检查内容
1. ✅ 是否包含 `<img src="data:image/png;base64,...">`
2. ✅ 图片数量是否与 figures/ 一致
3. ✅ 每张图片大小是否合理（< 2MB）

### 使用方式
```bash
python3 scripts/validate_with_images_html.py <name>_with_images.html
```

### 输出示例
```
✅ 验证通过
📊 图片数量: 2
   figures/ 目录: 2 个 PNG
📏 图片大小:
   ✅ 图片1: 0.20 MB
   ✅ 图片2: 0.40 MB
```

### 常见问题
- `❌ 未找到图片` → `<name>.md` 没有 `![Figure](figures/...)` 引用
- `⚠️ 图片数量不一致` → 部分图片未被引用或转换失败
- `⚠️ 图片过大` → 可能是整页截图，需要重新提取

---

## 📋 Base Skill 2.5: 验证 HTML 公式（最重要）⭐

### 工具
`scripts/validate_formula_in_html.py`

### 功能
检测 HTML 中的公式是否被 Markdown 误解析为 `<em>` 标签。

### 检查原理
当使用错误的脚本（v1/v2）转换 Markdown 时：
- 公式中的 `_` 会被误解析为斜体标记
- 例如：`$\bar{E}_{\phi}$` → `$\bar{E}<em>{\phi}</em>$`（错误）
- v3 脚本通过公式保护机制避免这个问题

### 使用方式
```bash
python3 scripts/validate_formula_in_html.py <name>_with_images.html
```

### 输出示例

**正常情况**：
```
============================================================
✅ 验证通过：公式无误解析
```

**异常情况**：
```
⚠️ 发现 14 个 <em> 标签（可能是公式误解析）

问题示例（前 5 个）：

1. 位置 630914:
   在公式内 ⚠️
   上下文: ...ta_{\phi},E_{\phi}(x))-\text{sg}(\bar{E}<em 1="1">{\phi}(y))|</em>$

2. 位置 631024:
   在公式内 ⚠️
   上下文: ...- $\bar{E}<em _phi="\phi">{\phi}$：EMA 编码器...

❌ 确认发现公式误解析：10 个公式包含 <em> 标签

============================================================
❌ 验证失败：发现 3 处公式被误解析

解决方法：
  1. 确认是否使用了 md_to_feishu_html_v3.py
  2. 删除当前 HTML 文件
  3. 重新生成：
     python3 scripts/md_to_feishu_html_v3.py <name>.md <name>_with_images.html
```

### 返回值
- `0`: 公式正确，无误解析
- `1`: 发现公式被误解析

### 修复流程

**步骤 1：确认问题**
```bash
python3 scripts/validate_formula_in_html.py <name>_with_images.html
```

**步骤 2：删除错误文件**
```bash
rm <name>_with_images.html
```

**步骤 3：用 v3 脚本重新生成**
```bash
python3 scripts/md_to_feishu_html_v3.py <name>.md <name>_with_images.html
```

**步骤 4：重新验证**
```bash
python3 scripts/validate_formula_in_html.py <name>_with_images.html
# 应该输出：✅ 验证通过：公式无误解析
```

### 常见误解析模式

| 原始公式 | 误解析结果 | 正确结果（v3） |
|---------|----------|--------------|
| `$V_{\phi}$` | `$V<em>{\phi}</em>$` | `$V_{\phi}$` |
| `$\bar{E}_{\phi}$` | `$\bar{E}<em>{\phi}</em>$` | `$\bar{E}_{\phi}$` |
| `$a_{k}$` | `$a<em>{k}</em>$` | `$a_{k}$` |

### 为什么会误解析

**Markdown 解析器的行为**：
- Markdown 中 `_text_` 表示斜体，被转换为 `<em>text</em>`
- 如果公式中有 `_`，Markdown 会误将其识别为斜体标记
- v3 脚本在 Markdown 转换**前**保护公式，避免这个问题

**v3 脚本的工作流程**：
```
原始 MD → 保护公式（替换为占位符）→ Markdown 转 HTML → 恢复公式 → 最终 HTML
```

---

## 📋 Base Skill 2.6: 修复列表缩进（重要）⭐

### 工具
`scripts/fix_list_indentation.py`

### 问题描述

**症状**：HTML 中列表编号混乱，与 MD 源文件不一致

**例如**：
- **MD 源文件（正确）**：
  ```
  1. 数据扩展（Data Scaling）
      - 从 2M 视频扩展到 22M 视频
      - 效果：+1.0 点
  2. 模型扩展（Model Scaling）
      - 从 ViT-L 扩展到 ViT-g
      - 效果：+1.7 点
  ```

- **HTML 解析（错误）**：
  ```
  1. 数据扩展（Data Scaling）
  2. 从 2M 视频扩展到 22M 视频
  3. 效果：+1.0 点
  4. 模型扩展（Model Scaling）
  5. 从 ViT-L 扩展到 ViT-g
  6. 效果：+1.7 点
  ```

**根本原因**：
- 子列表缩进只有 **3 个空格**（不符合 Markdown 标准）
- Markdown 标准要求子列表至少 **4 个空格**缩进
- 缩进不足导致子项被解析为父列表的一级项

### 功能
自动将有序列表下的 3 空格无序子列表修改为 4 空格。

### 使用方式
```bash
python3 scripts/fix_list_indentation.py <name>.md
```

### 输出示例
```
📄 处理文件: V-JEPA 2.md
============================================================
✅ 已备份到: V-JEPA 2.md.backup_indent

🔧 修复列表缩进...

行 131: 修复缩进 (3→4空格)
  原始: '   - 从 2M 视频扩展到 22M 视频（VideoMix22M）'
  修正: '    - 从 2M 视频扩展到 22M 视频（VideoMix22M）'

行 132: 修复缩进 (3→4空格)
  原始: '   - 效果：+1.0 点平均准确率'
  修正: '    - 效果：+1.0 点平均准确率'

✅ 修复完成: V-JEPA 2.md
📊 共修改 19 行
```

### 何时使用

**必须使用的情况**：
- 发现 HTML 列表编号与 MD 不一致
- 生成的 `_with_images.html` 中列表编号混乱
- 检查 MD 文件发现子列表缩进只有 3 个空格

**使用时机**：
- 在生成 HTML **之前**修复 MD 源文件
- 修复后重新生成 HTML

### 完整修复流程
```bash
# 步骤 1：检查 MD 文件的缩进
sed -n '130,145p' <name>.md | grep -E "^   -"

# 步骤 2：如果发现 3 空格子列表，修复
python3 scripts/fix_list_indentation.py <name>.md

# 步骤 3：删除旧 HTML
rm <name>_with_images.html

# 步骤 4：重新生成 HTML
python3 scripts/md_to_feishu_html_v3.py <name>.md <name>_with_images.html

# 步骤 5：验证列表编号
# 在浏览器中打开，检查编号是否正确
```

### 预防措施

**生成 MD 时的规范**：
```markdown
✅ 正确格式（4 个空格）：
1. 父项
    - 子项 1
    - 子项 2

2. 父项 2
    - 子项 1

❌ 错误格式（3 个空格）：
1. 父项
   - 子项 1
   - 子项 2
```

**验证方法**：
```bash
# 检查 MD 文件中的缩进
grep -n "^   -" <name>.md

# 如果有输出，说明存在 3 空格子列表，需要修复
```

---

## 📋 Base Skill 3: 验证 figures 截图质量

### 工具
`scripts/validate_figure_quality.py`

### 功能
检查 figures/ 目录中的截图是否符合质量要求。

### 质量标准
1. ✅ **Figure 截图**：只包含图片+图注文字（不包含大段正文）
2. ✅ **Table 截图**：只包含表头+表格内容（不包含大段正文）
3. ✅ **不是整页截图**：单张 < 2MB，尺寸不是 1700x2200
4. ✅ **分辨率足够**：宽度 ≥ 300px
5. ✅ **宽高比正常**：0.3 < ratio < 3.0

### 使用方式
```bash
python3 scripts/validate_figure_quality.py <figures_dir>
```

### 输出示例
```
✅ figure1.png
   1101x721px, 0.20MB

✅ figure2.png
   1101x1102px, 0.40MB

✅ 所有 2 个截图质量合格
```

### 常见问题
- `⚠️ 尺寸过大` → 可能是整页截图，重新提取并提高分数
- `⚠️ 宽高比异常` → 可能截取位置不对
- `⚠️ 文件过大` → 包含过多内容，提高筛选分数到 25-30

### 重新提取流程
```bash
# 如果发现问题截图
rm -rf analysis/figures

# 重新提取，提高筛选分数
python3 scripts/extract_key_figures.py \
    论文.pdf \
    analysis/figures \
    200 \
    25  # 提高到25，只提取最关键的图
```

---

## 📋 Base Skill 3: 验证 figures 截图质量

### 工具
`scripts/validate_figure_quality.py`

### 功能
检查 figures/ 目录中的截图质量，确保符合标准。

### 质量要求（重要）

**Figure 截图标准**：
- ✅ **只包含**：图片内容 + 图注文字（"Figure X: ..."）
- ❌ **不包含**：图注下方的大段正文
- ❌ **不是整页截图**

**Table 截图标准**：
- ✅ **只包含**：表头文字（"Table X: ..."）+ 表格内容
- ❌ **不包含**：表格下方的大段正文
- ❌ **不是整页截图**

**技术指标**：
1. ✅ 单张 < 2MB（避免整页）
2. ✅ 尺寸不是 1700x2200（整页尺寸）
3. ✅ 宽高比 0.3-3.0（正常比例）
4. ✅ 宽度 ≥ 300px（清晰度）

### 使用方式
```bash
python3 scripts/validate_figure_quality.py <figures_dir>
```

### 输出示例
```
✅ figure1.png
   1101x721px, 0.20MB

⚠️ figure5.png
   1701x2201px, 3.50MB
   - 尺寸过大，可能是整页截图
   - 文件过大

✅ 1/2 个截图合格
```

### 如果验证失败
```bash
# 删除问题截图
rm -rf analysis/figures

# 重新提取，提高筛选分数（只要最关键的）
python3 scripts/extract_key_figures.py \
    论文.pdf \
    analysis/figures \
    200 \
    25  # 或 30（更严格）

# 重新验证
python3 scripts/validate_figure_quality.py analysis/figures
```

---

## 📋 Base Skill 4: 针对性修复单个图

### 工具
`scripts/fix_single_mermaid.py`

### 功能
只修复指定的问题图，完全不改动其他正常的图。

### 修复原则（关键）
1. **针对性修复**：一次只修复一个图
2. **个例处理**：每个图的问题独立处理
3. **保护正常部分**：已通过验证的图完全不动
4. **渐进式修复**：修复一个 → 验证一个 → 通过后才修复下一个
5. **备份机制**：每次修复前自动备份（`.backup_before_fix_N`）

### 修复策略
```python
# 移除危险的字体命令，保留内容
\mathcal{D} → D
\mathbb{I} → I
\mathbf{q} → q
\hat{p} → p̂ (Unicode)
\tilde{x} → x̃ (Unicode)

# 替换特殊符号
\oplus → +
\ominus → -
\bigcup → ∪

# 移除公式中的花括号
$V_{sim}$ → $V_sim$
$a^{B}$ → $a^B$
```

### 使用方式

```bash
# 修复特定图（从1开始）
python3 scripts/fix_single_mermaid.py <html_file> 2

# 修复后立即验证
python3 scripts/validate_single_mermaid.py <html_file> 2

# 如果通过，继续修复下一个
python3 scripts/fix_single_mermaid.py <html_file> 3
```

### 完整工作流程示例

```bash
# 步骤1: 检查所有图，找出问题图
python3 scripts/validate_single_mermaid.py analyse.html
# 输出: 图2, 3, 4有问题，图1, 5正常

# 步骤2: 逐个修复问题图
python3 scripts/fix_single_mermaid.py analyse.html 2
python3 scripts/validate_single_mermaid.py analyse.html 2
# 输出: ✅ 图2安全

# 步骤3: 确认图1没被破坏
python3 scripts/validate_single_mermaid.py analyse.html 1
# 输出: ✅ 图1安全（确认未被修改）

# 步骤4: 继续修复图3
python3 scripts/fix_single_mermaid.py analyse.html 3
python3 scripts/validate_single_mermaid.py analyse.html 3

# 步骤5: 修复图4
python3 scripts/fix_single_mermaid.py analyse.html 4
python3 scripts/validate_single_mermaid.py analyse.html 4

# 步骤6: 最终验证所有图
python3 scripts/validate_single_mermaid.py analyse.html
# 输出: ✅ 所有图表安全
```

### 批量修复脚本

```bash
#!/bin/bash
# 批量修复一个文件的所有问题图

HTML_FILE=$1

# 1. 检测所有问题图
problem_blocks=$(python3 scripts/validate_single_mermaid.py "$HTML_FILE" 2>&1 | \
    grep "❌ 图" | sed 's/.*图 \([0-9]*\).*/\1/' | tr '\n' ' ')

if [ -z "$problem_blocks" ]; then
    echo "✅ 无需修复"
    exit 0
fi

echo "需要修复的图: $problem_blocks"
echo ""

# 2. 逐个修复
for block in $problem_blocks; do
    echo "修复图 $block..."
    python3 scripts/fix_single_mermaid.py "$HTML_FILE" $block
    python3 scripts/validate_single_mermaid.py "$HTML_FILE" $block | grep "✅\|❌"
    echo ""
done

# 3. 最终验证
echo "最终验证:"
python3 scripts/validate_single_mermaid.py "$HTML_FILE" | tail -5
```

### 自动检查和修复流程（强制执行）

生成 `analyse.html` 后，**必须立即执行**以下检查和修复：

#### 步骤 1：运行自动检查脚本

```bash
# 使用自动检查工具
bash scripts/validate_html_mermaid.sh <项目>/analysis/analyse.html

# 或使用 Python 语法测试
python3 scripts/test_mermaid_syntax.py <项目>/analysis/analyse.html
```

#### 步骤 2：自动修复常见问题

```bash
#!/bin/bash
HTML_FILE="analyse.html"

# 1. 修复 Unicode 箭头（最高优先级）
sed -i '' 's/→/-->/g' "$HTML_FILE"
sed -i '' 's/←/<--/g' "$HTML_FILE"
sed -i '' 's/↓/-->/g' "$HTML_FILE"
sed -i '' 's/↑/-->/g' "$HTML_FILE"

# 2. 修复 $ 和 <br/> 冲突
python3 << 'PYEOF'
import re
with open("'"$HTML_FILE"'", 'r') as f:
    content = f.read()

# 修复 $公式$<br/> → $公式$ <br/>
content = re.sub(r'\$([^$]+)\$<br', r'$\1$ <br', content)
# 修复 <br/>$公式$ → <br/> $公式$
content = re.sub(r'<br/>\$', r'<br/> $', content)

with open("'"$HTML_FILE"'", 'w') as f:
    f.write(content)
PYEOF

echo "✅ 自动修复完成"
```

#### 步骤 3：验证修复效果

```bash
# 重新检查
python3 scripts/test_mermaid_syntax.py "$HTML_FILE"

if [ $? -eq 0 ]; then
    echo "✅ Mermaid 语法检查通过"
else
    echo "⚠️ 仍有警告，但可能不影响渲染"
fi
```

#### 步骤 4：浏览器验证（手动）

```bash
# 在浏览器中打开
open "$HTML_FILE"

# 检查点：
# - 所有流程图是否正常显示？
# - 是否有"Syntax error in text"炸弹图标？
# - 公式是否正常渲染？
```

### 必须避免的 Mermaid 写法

#### ❌ 错误写法 1：节点中混用公式和换行

```mermaid
<!-- ❌ 错误：$ 和 <br/> 冲突 -->
A[价值函数 $V_{sim}$<br/>引导探索]
B[计算 $\hat{p}(s'|s,a)$<br/>预测状态]

<!-- ✅ 正确：简化节点，详细信息放 description -->
A[价值函数引导<br/>使用 V_sim]
B[生成式模型<br/>状态预测]

<!-- 在 HTML description 中展示完整公式 -->
<div class="description">
    价值函数：$$V_{sim}(s)$$
    生成式模型：$$\hat{p}(s'|s,a)$$
</div>
```

#### ❌ 错误写法 2：复杂 LaTeX 命令

```mermaid
<!-- ❌ 错误：使用 \sum, \frac, \leftarrow -->
A[优化目标<br/>$\sum_{t=0}^H \gamma^t r_t$]
B[性能界<br/>$\frac{\alpha H}{1-\gamma}$]
C[模型更新<br/>$\hat{p}\leftarrow D$]

<!-- ✅ 正确：用文字描述 -->
A[优化H步累积奖励]
B[性能界定理]
C[训练生成式模型]
```

#### ❌ 错误写法 3：* 号乘法

```mermaid
<!-- ❌ 错误：* 号可能被解析为 Markdown -->
A[最终动作<br/>a = a_base + alpha * delta_a]

<!-- ✅ 正确：用 LaTeX 或 · 号 -->
A[最终动作<br/>$a=a_{base}+\alpha\cdot\Delta a$]
A[最终动作<br/>基础动作 + 修正量]
```

### 标准化的节点文本格式

**推荐格式**：
```mermaid
A[模块名称<br/>功能描述]
B[模块名称<br/>简单变量: $V$, $\pi$]  <!-- 只用简单变量 -->
C[模块名称<br/>详细信息在description]  <!-- 复杂内容外移 -->
```

**避免格式**：
```mermaid
A[模块名称<br/>$\sum_{i=1}^n x_i$]  <!-- 复杂公式 -->
B[名称: $V_{sim}$<br/>说明文字]  <!-- 公式和文字换行混合 -->
C[a = b * c<br/>计算]  <!-- * 号 -->
```

### 集成到 task_auto 工作流程

当生成 `analyse.html` 后：

```python
# 1. 生成 HTML
生成 analyse.html

# 2. 立即执行自动检查和修复
bash scripts/validate_html_mermaid.sh analyse.html

# 3. 修复问题
if [ 发现问题 ]; then
    # 自动修复
    sed -i '' 's/→/-->/g' analyse.html
    # 修复 $ <br/> 冲突
    python3 scripts/fix_latex_br.py analyse.html
fi

# 4. 重新验证
python3 scripts/test_mermaid_syntax.py analyse.html

# 5. 如果仍有错误，报告并重新生成
if [ $? -ne 0 ]; then
    echo "⚠️ 发现 Mermaid 语法问题，简化节点文本重新生成"
    # 重新生成（使用更简化的节点文本）
fi
```

### 检查工具清单

1. **scripts/validate_html_mermaid.sh** - 全面检查脚本
   - 检查 Unicode 箭头
   - 检查复杂 LaTeX
   - 检查 * 号
   - 检查 emoji

2. **scripts/test_mermaid_syntax.py** - 语法测试工具
   - 检查括号配对
   - 检查 $ 符号闭合
   - 检查 $ 和 <br/> 冲突
   - 检查箭头语法

3. **自动修复脚本** - 批量修复工具
   - 修复 Unicode 箭头
   - 修复 $ <br/> 冲突
   - 修复 * 号

### 质量标准

生成的 HTML 必须满足：
- ✅ 所有 Mermaid 图正常渲染（无炸弹图标）
- ✅ 无 Unicode 箭头
- ✅ 节点中无复杂 LaTeX 命令
- ✅ $ 和 <br/> 正确分隔
- ✅ 所有括号/引号闭合
- ✅ 无 emoji

### 完整的检查和修复工作流程（生成后强制执行）

```bash
#!/bin/bash
# 在生成 analyse.html 后立即执行

HTML_FILE="analyse.html"

echo "=========================================="
echo "自动检查和修复 HTML Mermaid"
echo "=========================================="

# 阶段 1：自动修复常见问题
echo "[1/4] 自动修复..."

# 修复 Unicode 箭头
sed -i '' 's/→/-->/g' "$HTML_FILE"
sed -i '' 's/←/<--/g' "$HTML_FILE"

# 修复 $ <br/> 冲突
python3 scripts/fix_mermaid_thoroughly.py "$HTML_FILE"

echo "✅ 自动修复完成"

# 阶段 2：语法测试
echo -e "\n[2/4] 语法测试..."
python3 scripts/test_mermaid_syntax.py "$HTML_FILE"

# 阶段 3：打开浏览器验证
echo -e "\n[3/4] 浏览器验证..."
open "$HTML_FILE"

echo "请在浏览器中检查："
echo "  1. 是否所有流程图正常显示？"
echo "  2. 是否有'Syntax error in text'炸弹图标？"
echo "  3. 公式是否正常渲染？"

# 阶段 4：等待用户确认
echo -e "\n[4/4] 等待确认..."
echo "如果发现渲染问题："
echo "  - 截图记录问题"
echo "  - 运行：bash scripts/validate_html_mermaid.sh $HTML_FILE"
echo "  - 根据报告手动修复问题节点"
echo "  - 重新验证"

echo "=========================================="
```

### 自动修复工具说明

**工具 1: validate_html_mermaid.sh** - 全面诊断
- 位置：`scripts/validate_html_mermaid.sh`
- 功能：检查 Unicode 箭头、复杂 LaTeX、* 号、emoji
- 用法：`bash scripts/validate_html_mermaid.sh analyse.html`

**工具 2: test_mermaid_syntax.py** - 语法测试
- 位置：`scripts/test_mermaid_syntax.py`
- 功能：检查括号配对、$ 符号、$ <br/> 冲突
- 用法：`python3 scripts/test_mermaid_syntax.py analyse.html`

**工具 3: fix_mermaid_thoroughly.py** - 彻底修复
- 位置：`scripts/fix_mermaid_thoroughly.py`
- 功能：修复 Unicode 箭头、简化复杂节点
- 用法：`python3 scripts/fix_mermaid_thoroughly.py analyse.html`
- 注意：会自动备份原文件到 `.before_fix`

### 集成到 Subagent 工作流

当使用 subagent 生成 analyse.html 后，主 Agent 必须：

```python
# 1. subagent 完成分析
result = call_subagent("生成 analyse.html")

# 2. 主 Agent 自动修复
run_command("python3 scripts/fix_mermaid_thoroughly.py analyse.html")

# 3. 主 Agent 验证
test_result = run_command("python3 scripts/test_mermaid_syntax.py analyse.html")

# 4. 主 Agent 打开浏览器
run_command("open analyse.html")

# 5. 等待用户确认或自动判断
if test_result.returncode != 0:
    print("⚠️ 发现语法警告，但已自动修复。请在浏览器中确认渲染是否正常。")
else:
    print("✅ Mermaid 语法检查通过")
```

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
