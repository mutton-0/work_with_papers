---
name: task_comp
description: 关键词技术对比：输入多个技术关键词，联网搜索并分析，生成方法描述和对比文档
---

# 技术关键词对比分析

基于联网搜索和现有知识库，对多个技术关键词进行深度对比分析，生成方法描述和对比文档。

## 功能

- 支持多个关键词输入（2-8个）
- 自动联网搜索每个关键词的技术资料
- 基于现有知识库（task_1_vla、task_2_encoder、task_3_train_process）进行补充分析
- 生成标准化的方法描述文档
- 生成横向对比分析文档
- 支持自定义输出目录

## 使用方式

### 方式 1: 简化参数格式（推荐）⭐

```bash
/task_comp {keyword1,keyword2,keyword3} -dir <output_dir>
```

**示例**：
```bash
/task_comp {Triplane,pixel-shuffle,flex} -dir token_deal_compress
```

### 方式 2: 交互式输入

```
用户: /task_comp

Claude: 请提供以下信息：
1. 技术关键词（2-8个，用逗号分隔）？
2. 输出目录名称？

用户: Triplane, pixel-shuffle, flex
      token_deal_compress

Claude: [执行分析流程]
```

## 执行步骤

### 1. 解析输入参数

- 提取关键词列表（去除空格，大小写保持）
- 验证关键词数量（2-8个）
- 确定输出目录路径

### 2. 创建目录结构

```
<output_dir>/
├── search_results/              # 搜索结果汇总
│   ├── keyword1_search.md
│   ├── keyword2_search.md
│   └── ...
├── methods/                     # 方法描述
│   ├── keyword1_method.md
│   ├── keyword2_method.md
│   └── ...
└── comparison.md                # 对比分析文档
```

### 3. 联网搜索每个关键词

**搜索策略**：
- 使用 WebSearch 联网搜索
- 搜索方向：论文、技术博客、GitHub 仓库、官方文档
- 搜索关键词组合：
  - `{keyword} vision model`
  - `{keyword} encoder architecture`
  - `{keyword} transformer`
  - `{keyword} neural network technique`
  - `{keyword} arxiv paper`

**保存搜索结果**：
- 每个关键词的搜索结果保存到 `search_results/{keyword}_search.md`
- 包含：论文链接、博客链接、代码仓库、官方文档

### 4. 基于知识库进行补充搜索

**知识库搜索**：
- 在 `task_1_vla/` 中搜索关键词
- 在 `task_2_encoder/` 中搜索关键词
- 在 `task_3_train_process/` 中搜索关键词
- 检查 `docs/references.yaml` 相关资源

**使用 Grep 工具**：
```bash
# 搜索关键词在已有分析中的出现
Grep pattern="{keyword}" path="task_1_vla" output_mode="files_with_matches"
Grep pattern="{keyword}" path="task_2_encoder" output_mode="files_with_matches"
Grep pattern="{keyword}" path="task_3_train_process" output_mode="files_with_matches"
```

### 5. 生成方法描述文档

为每个关键词生成 `methods/{keyword}_method.md`

**文档结构**（中文撰写）：
```markdown
# {关键词} 技术方法描述

## 1. 技术概述
- 定义和核心思想
- 技术类别（架构创新/训练技巧/优化方法）
- 适用领域

## 2. 技术原理
- 核心算法/架构
- 工作流程
- 数学原理（如适用）
- 关键参数和配置

## 3. 技术演进
- 首次提出（论文/时间）
- 重要改进版本
- 当前最新进展

## 4. 实际应用
- 代表性论文和项目
- 应用在哪些模型中
- 实际效果和性能

## 5. 实现细节
- 代码实现要点
- 常用框架支持
- 典型配置示例

## 6. 优势与局限
- 主要优势
- 已知问题和局限性
- 适用场景和不适用场景

## 7. 相关资源
- 重要论文（含 arXiv 链接）
- GitHub 代码仓库
- 技术博客和教程
- 官方文档

## 8. 知识库关联
- 在 task_1_vla 中的应用
- 在 task_2_encoder 中的应用
- 在 task_3_train_process 中的应用
```

### 6. 生成对比分析文档

生成 `comparison.md` 和 `comparison.html` - 横向对比分析

**文档结构**（中文撰写）：
```markdown
# {关键词列表} 技术对比分析

> 对比日期: {日期}
> 对比维度: {维度数量}
> 知识库版本: {当前日期}

## 1. 技术概览对比

| 技术 | 类别 | 首次提出 | 成熟度 | 流行度 |
|------|------|----------|--------|--------|
| keyword1 | ... | ... | ... | ... |
| keyword2 | ... | ... | ... | ... |

## 2. 核心原理对比

| 技术 | 核心思想 | 算法复杂度 | 关键创新 | 理论基础 |
|------|----------|-----------|---------|---------|
| keyword1 | ... | ... | ... | ... |
| keyword2 | ... | ... | ... | ... |

## 3. 架构设计对比

| 技术 | 架构类型 | 适用模型 | 输入输出 | 计算开销 |
|------|----------|----------|----------|---------|
| keyword1 | ... | ... | ... | ... |
| keyword2 | ... | ... | ... | ... |

## 4. 性能表现对比

| 技术 | 准确率提升 | 速度影响 | 内存占用 | 参数量影响 |
|------|-----------|---------|---------|-----------|
| keyword1 | ... | ... | ... | ... |
| keyword2 | ... | ... | ... | ... |

## 5. 实现难度对比

| 技术 | 实现复杂度 | 调参难度 | 框架支持 | 学习曲线 |
|------|-----------|---------|---------|---------|
| keyword1 | ... | ... | ... | ... |
| keyword2 | ... | ... | ... | ... |

## 6. 应用场景对比

| 技术 | 最佳场景 | 不适用场景 | 代表性应用 | 工业部署 |
|------|----------|-----------|-----------|---------|
| keyword1 | ... | ... | ... | ... |
| keyword2 | ... | ... | ... | ... |

## 7. 优势劣势分析

### 7.1 各技术的独特优势
- **{keyword1}**: ...
- **{keyword2}**: ...
- **{keyword3}**: ...

### 7.2 各技术的主要局限
- **{keyword1}**: ...
- **{keyword2}**: ...
- **{keyword3}**: ...

### 7.3 互补性分析
- 哪些技术可以组合使用
- 组合后的协同效果
- 实际组合案例

## 8. 技术演进趋势

### 8.1 历史发展脉络
- 技术演进时间线
- 重要里程碑

### 8.2 当前研究热点
- 最新改进方向
- 未解决的问题

### 8.3 未来发展预测
- 可能的改进方向
- 与其他技术的融合

## 9. 选型决策建议

### 9.1 根据任务类型选择
- **VLA 模型**: 推荐 {keyword}，理由：...
- **Encoder 架构**: 推荐 {keyword}，理由：...
- **训练优化**: 推荐 {keyword}，理由：...

### 9.2 根据资源约束选择
- **计算资源充足**: ...
- **计算资源受限**: ...
- **内存受限**: ...
- **延迟敏感**: ...

### 9.3 根据数据特点选择
- **大规模数据**: ...
- **小样本学习**: ...
- **多模态数据**: ...

## 10. 实践建议

### 10.1 实现路线图
- 快速原型实现建议
- 生产部署建议
- 性能调优建议

### 10.2 常见陷阱和解决方案
- 实现中的常见错误
- 调参注意事项
- 性能瓶颈和解决方案

### 10.3 代码示例
- 各技术的伪代码对比
- 关键代码片段
- 配置示例

## 11. 相关论文和资源

### 11.1 核心论文
- **{keyword1}**:
  - 原始论文: [标题](arXiv链接)
  - 改进版本: [标题](链接)
- **{keyword2}**: ...

### 11.2 代码实现
- **{keyword1}**: [GitHub仓库](链接)
- **{keyword2}**: ...

### 11.3 教程和博客
- [博客标题](链接)
- ...

## 12. 知识库关联分析

### 12.1 在 VLA 模型中的应用
- 从 task_1_vla 中发现的相关案例
- 各关键词在 VLA 中的使用频率
- 推荐的 VLA 参考论文

### 12.2 在 Encoder 架构中的应用
- 从 task_2_encoder 中发现的相关案例
- 各关键词在 Encoder 中的使用情况
- 推荐的 Encoder 参考论文

### 12.3 在训练流程中的应用
- 从 task_3_train_process 中发现的相关案例
- 各关键词在训练中的使用场景
- 推荐的训练流程参考

### 12.4 交叉引用资源
- docs/references.yaml 中的相关资源
- 知识库中已分析的相关论文
- 建议进一步研究的方向
```

## 质量标准

### 内容要求
- ✅ **全部中文撰写**（核心术语保留英文）
- ✅ **客观公正**：不偏袒任何技术
- ✅ **数据支撑**：所有结论基于实际数据或论文
- ✅ **结构清晰**：使用表格和列表组织对比信息
- ✅ **实用性强**：提供明确的选型建议
- ✅ **知识库整合**：充分利用已有分析成果

### 格式要求
- 不使用 emoji 表情符号
- 使用 markdown 表格进行对比
- 公式用 `$` 包裹且内部无空格（飞书格式）
- 所有链接必须有效
- 章节编号使用数字格式

## 执行脚本

使用专门的脚本执行对比分析：

```bash
bash scripts/run_task_comp.sh -keywords "{keyword1,keyword2,keyword3}" -dir <output_dir>
```

**脚本功能**：
1. 解析关键词列表
2. 为每个关键词启动搜索任务
3. 汇总搜索结果
4. 生成方法描述文档
5. 生成对比分析文档
6. 集成知识库资源

## 使用示例

### 示例 1: 对比 Token 压缩方法

```bash
/task_comp {Triplane,pixel-shuffle,flex} -dir token_deal_compress
```

**预期输出**：
```
token_deal_compress/
├── search_results/
│   ├── Triplane_search.md      # Triplane 搜索结果
│   ├── pixel-shuffle_search.md # pixel-shuffle 搜索结果
│   └── flex_search.md          # flex 搜索结果
├── methods/
│   ├── Triplane_method.md      # Triplane 方法描述（8章节）
│   ├── pixel-shuffle_method.md # pixel-shuffle 方法描述（8章节）
│   └── flex_method.md          # flex 方法描述（8章节）
├── comparison.md               # 横向对比分析（12章节，15,000字）
├── comparison.html             # 交互式对比可视化（8个图表）⭐
└── README.md                   # 概览文档
```

**comparison.html 包含**：
- 技术概览对比表格
- 架构对比流程图（Mermaid）
- 性能对比柱状图（Chart.js）
- 实现难度堆叠图（Chart.js）
- 性能雷达对比图（Chart.js）⭐
- 技术演进时间线（Mermaid）
- 选型决策树（Mermaid）
- 应用场景矩阵（HTML 表格）

### 示例 2: 对比 Attention 机制

```bash
/task_comp {cross-attention,self-attention,sparse-attention,linear-attention} -dir attention_compare
```

### 示例 3: 对比训练策略

```bash
/task_comp {LoRA,QLoRA,Adapter,Prefix-tuning} -dir finetuning_methods
```

## 搜索策略

### 联网搜索

为每个关键词执行以下搜索：

**搜索查询组合**：
1. `{keyword} paper arxiv 2024 2025 2026`
2. `{keyword} vision transformer architecture`
3. `{keyword} VLA embodied AI`
4. `{keyword} encoder implementation`
5. `{keyword} GitHub repository`
6. `{keyword} tutorial explanation`

**搜索结果处理**：
- 筛选高质量来源（arXiv、顶会、知名博客）
- 优先考虑最新论文（2024-2026）
- 记录论文标题、链接、发布时间
- 提取关键技术描述

### 知识库搜索

**本地搜索**：
```bash
# 搜索已有分析中的关键词
grep -r "{keyword}" task_1_vla/*/analysis/
grep -r "{keyword}" task_2_encoder/*/analysis/
grep -r "{keyword}" task_3_train_process/*/analysis/

# 搜索知识库资源
grep "{keyword}" docs/references.yaml
```

**关联分析**：
- 识别已分析论文中使用该技术的案例
- 提取相关章节和技术细节
- 创建交叉引用

## 方法描述生成

为每个关键词生成 `methods/{keyword}_method.md`

**内容来源**：
- 联网搜索的论文和文档
- 知识库中的相关分析
- docs/references.yaml 资源

**撰写原则**：
- 技术定义准确清晰
- 提供具体的算法/架构描述
- 包含数学原理（如适用）
- 列举代表性论文和应用
- 提供代码示例或伪代码
- 分析优势和局限性

**质量要求**：
- 全部中文撰写（核心术语保留英文）
- 技术参数准确
- 引用来源明确
- 包含实际案例

## 对比分析生成

生成 `comparison.md` - 横向对比分析

**对比维度**：
1. **技术定位**：各技术在技术栈中的位置
2. **核心原理**：算法和架构的本质差异
3. **性能表现**：准确率、速度、资源占用
4. **实现复杂度**：开发难度、调参难度
5. **应用广度**：在哪些模型/任务中被使用
6. **成熟度**：论文数量、工业应用、社区支持
7. **互补性**：技术之间的组合潜力
8. **演进方向**：当前研究热点和未来趋势

**分析方法**：
- 客观数据对比（引用具体数字）
- 不同场景的适用性分析
- 技术组合的可能性探讨
- 基于实际案例的推荐

**知识库整合**：
- 在第 12 章"知识库关联分析"中：
  - 引用 task_1_vla 中的相关 VLA 模型
  - 引用 task_2_encoder 中的相关 Encoder
  - 引用 task_3_train_process 中的相关训练方法
  - 提供交叉引用链接

## 特殊处理

### 关键词标准化

**自动处理**：
- 去除空格：`pixel shuffle` → `pixel-shuffle`
- 统一大小写：保持用户输入
- 处理特殊字符：确保文件名合法
- 别名识别：
  - `ViT` = `Vision Transformer`
  - `LoRA` = `Low-Rank Adaptation`
  - `PEFT` = `Parameter Efficient Fine-Tuning`

### 冲突检测

**目录冲突**：
- 如果输出目录已存在，在目录名后添加时间戳
- 示例：`token_deal_compress_20260227_143022`

**重复关键词**：
- 自动去重
- 提示用户输入了重复关键词

### 失败处理

**搜索失败**：
- 单个关键词搜索失败不影响其他关键词
- 记录失败的关键词和原因
- 在最终报告中说明

**分析失败**：
- 如果某个关键词无法生成方法描述，标记为"需要更多信息"
- 提供建议的搜索方向
- 在对比文档中注明该技术的分析不完整

## 生成对比 HTML

### comparison.html - 交互式对比可视化 ⭐

在生成 `comparison.md` 的同时，自动生成 `comparison.html` 提供交互式可视化对比。

#### HTML 页面结构

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>{关键词列表} 技术对比分析</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4/dist/chart.umd.js"></script>
    <script src="https://polyfill.io/v3/polyfill.min.js?features=es6"></script>
    <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    <style>
        body {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }
        .toc {
            background: white;
            padding: 40px;
            border-radius: 20px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .section {
            background: white;
            padding: 50px;
            border-radius: 20px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .tech-card {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 30px;
            border-radius: 15px;
            margin: 20px 0;
            border-left: 6px solid #667eea;
        }
        .comparison-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        .comparison-table th, .comparison-table td {
            border: 1px solid #ddd;
            padding: 15px;
            text-align: left;
        }
        .comparison-table th {
            background: #667eea;
            color: white;
        }
        .badge {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 8px 18px;
            border-radius: 25px;
            font-size: 14px;
            margin-right: 10px;
        }
        .chart-container {
            position: relative;
            height: 400px;
            margin: 30px 0;
        }
    </style>
</head>
```

#### 必须包含的章节

##### 1. TOC 导航目录

```html
<div class="toc">
    <h1>{关键词列表} 技术对比分析</h1>
    <p style="color: #666; margin: 20px 0;">
        生成时间: {日期}<br/>
        对比维度: 12个<br/>
        关键词数量: {N}个
    </p>
    <h2>目录</h2>
    <ul>
        <li><a href="#overview">技术概览对比</a></li>
        <li><a href="#architecture">架构对比流程图</a></li>
        <li><a href="#performance">性能对比图表</a></li>
        <li><a href="#timeline">技术演进时间线</a></li>
        <li><a href="#decision">选型决策树</a></li>
        <li><a href="#radar">性能雷达对比</a></li>
        <li><a href="#scenarios">应用场景矩阵</a></li>
        <li><a href="#implementation">实现难度分析</a></li>
    </ul>
</div>
```

##### 2. 技术概览对比（表格）

```html
<section id="overview" class="section">
    <h2>技术概览对比</h2>
    <table class="comparison-table">
        <thead>
            <tr>
                <th>技术</th>
                <th>提出时间</th>
                <th>核心思想</th>
                <th>应用阶段</th>
                <th>典型压缩比</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><strong>{keyword1}</strong></td>
                <td>{时间}</td>
                <td>{核心思想}</td>
                <td>{阶段}</td>
                <td>{压缩比}</td>
            </tr>
            <!-- 更多行 -->
        </tbody>
    </table>
</section>
```

##### 3. 架构对比流程图 ⭐

**关键要求**：并排展示多个技术的架构

```html
<section id="architecture" class="section">
    <h2>架构对比流程图</h2>

    <h3>整体架构对比</h3>
    <div class="mermaid">
    graph TB
        subgraph "{keyword1}"
            Input1["输入<br/>(B,H,W,C)"] --> Op1["{操作描述}<br/>━━━━━━<br/>输出: (B,N1,D1)"]
            Op1 --> Output1["输出<br/>(B,N1,D1)<br/>━━━━━━<br/>压缩: {ratio}"]
        end

        subgraph "{keyword2}"
            Input2["输入<br/>(B,H,W,C)"] --> Op2["{操作描述}<br/>━━━━━━<br/>输出: (B,N2,D2)"]
            Op2 --> Output2["输出<br/>(B,N2,D2)<br/>━━━━━━<br/>压缩: {ratio}"]
        end

        subgraph "{keyword3}"
            Input3["输入<br/>(B,H,W,C)"] --> Op3["{操作描述}<br/>━━━━━━<br/>输出: (B,N3,D3)"]
            Op3 --> Output3["输出<br/>(B,N3,D3)<br/>━━━━━━<br/>压缩: {ratio}"]
        end

        style Input1 fill:#e3f2fd
        style Input2 fill:#e3f2fd
        style Input3 fill:#e3f2fd
        style Output1 fill:#c8e6c9
        style Output2 fill:#c8e6c9
        style Output3 fill:#c8e6c9
    </div>

    <h3>在MLLM中的位置</h3>
    <div class="mermaid">
    graph TB
        Image["输入图像"] --> VisionEnc["Vision Encoder"]
        VisionEnc --> Projector["Projector"]
        Projector --> LLM["LLM Backbone"]

        Tech1["{keyword1}<br/>应用位置"] -.->|"{说明}"| VisionEnc
        Tech2["{keyword2}<br/>应用位置"] -.->|"{说明}"| Projector
        Tech3["{keyword3}<br/>应用位置"] -.->|"{说明}"| LLM
    </div>
</section>
```

##### 4. 性能对比图表 ⭐

**使用 Chart.js 生成多个对比图表**：

```html
<section id="performance" class="section">
    <h2>性能对比图表</h2>

    <h3>计算效率对比</h3>
    <div class="chart-container">
        <canvas id="efficiencyChart"></canvas>
    </div>

    <h3>压缩比对比</h3>
    <div class="chart-container">
        <canvas id="compressionChart"></canvas>
    </div>

    <h3>实现难度对比</h3>
    <div class="chart-container">
        <canvas id="complexityChart"></canvas>
    </div>
</section>
```

##### 5. 性能雷达对比图 ⭐

```html
<section id="radar" class="section">
    <h2>综合性能雷达对比</h2>

    <div class="chart-container">
        <canvas id="radarChart"></canvas>
    </div>

    <p style="margin-top: 20px; color: #666;">
        <strong>评分维度</strong>：计算效率、内存占用、实现难度、精度保持、适用性、成熟度
    </p>
</section>
```

##### 6. 技术演进时间线

```html
<section id="timeline" class="section">
    <h2>技术演进时间线</h2>

    <div class="mermaid">
    timeline
        title 技术演进时间线
        2016 : Pixel-Shuffle (ESPCN)<br/>CVPR 2016<br/>超分辨率
        2022 : Triplane (EG3D)<br/>CVPR 2022<br/>3D生成
        2023 : Token Merging<br/>ICLR 2023<br/>ViT加速
        2024 : FlexAttention<br/>PyTorch 2.5<br/>稀疏注意力
        2025 : Alpamayo-R1<br/>Waabi<br/>VLA应用
             : InternVL-X<br/>Baidu<br/>Token压缩
    </div>
</section>
```

##### 7. 选型决策树

```html
<section id="decision" class="section">
    <h2>选型决策树</h2>

    <div class="mermaid">
    graph TD
        Start["开始选型"] --> Q1{是否有<br/>多摄像头？}

        Q1 -->|是| Q2{是否需要<br/>3D理解？}
        Q1 -->|否| Q3{是否长序列<br/>>4K tokens？}

        Q2 -->|是| R1["{keyword1}<br/>优先"]
        Q2 -->|否| R2["{keyword2}<br/>+ ToMe"]

        Q3 -->|是| R3["{keyword3}<br/>主要"]
        Q3 -->|否| Q4{是否高分辨率<br/>图像？}

        Q4 -->|是| R4["{keyword2}<br/>+ RVTC"]
        Q4 -->|否| R5["Token Merging<br/>通用"]

        style Start fill:#667eea,color:#fff
        style R1 fill:#4caf50,color:#fff
        style R2 fill:#4caf50,color:#fff
        style R3 fill:#4caf50,color:#fff
        style R4 fill:#4caf50,color:#fff
        style R5 fill:#4caf50,color:#fff
    </div>
</section>
```

##### 8. 应用场景矩阵

```html
<section id="scenarios" class="section">
    <h2>应用场景适配矩阵</h2>

    <table class="comparison-table">
        <thead>
            <tr>
                <th>应用场景</th>
                <th>{keyword1}</th>
                <th>{keyword2}</th>
                <th>{keyword3}</th>
                <th>推荐组合</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>多摄像头VLA</td>
                <td style="background: #c8e6c9;">✅ 优秀</td>
                <td style="background: #fff9c4;">⚠️ 可用</td>
                <td style="background: #c8e6c9;">✅ 适合</td>
                <td>{keyword1} + {keyword3}</td>
            </tr>
            <!-- 更多场景 -->
        </tbody>
    </table>

    <div style="margin-top: 20px;">
        <span class="badge" style="background: #4caf50;">✅ 推荐</span>
        <span class="badge" style="background: #ffc107;">⚠️ 谨慎使用</span>
        <span class="badge" style="background: #f44336;">❌ 不推荐</span>
    </div>
</section>
```

#### JavaScript 配置

**页面末尾必须包含**：

```html
<script>
    // 初始化 MathJax
    MathJax = {
        tex: {
            inlineMath: [['$', '$'], ['\\(', '\\)']],
            displayMath: [['$$', '$$'], ['\\[', '\\]']]
        }
    };

    // 初始化 Mermaid
    mermaid.initialize({
        startOnLoad: true,
        theme: 'default',
        flowchart: {
            useMaxWidth: true,
            htmlLabels: true,
            curve: 'basis'
        }
    });

    // 1. 计算效率对比图
    new Chart(document.getElementById('efficiencyChart'), {
        type: 'bar',
        data: {
            labels: [{keyword1}, {keyword2}, {keyword3}],
            datasets: [{
                label: '加速比',
                data: [3.9, 4.0, 2.3],  // 实际数据
                backgroundColor: ['rgba(102,126,234,0.5)', 'rgba(76,175,80,0.5)', 'rgba(255,152,0,0.5)'],
                borderColor: ['rgb(102,126,234)', 'rgb(76,175,80)', 'rgb(255,152,0)'],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: { y: { beginAtZero: true } }
        }
    });

    // 2. 压缩比对比图
    new Chart(document.getElementById('compressionChart'), {
        type: 'bar',
        data: {
            labels: [{keyword1}, {keyword2}, {keyword3}],
            datasets: [{
                label: 'Token压缩比',
                data: [3.9, 4.0, 2.5],  // 实际数据
                backgroundColor: 'rgba(118,75,162,0.5)',
                borderColor: 'rgb(118,75,162)',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: { y: { beginAtZero: true } }
        }
    });

    // 3. 实现难度对比图（堆叠柱状图）
    new Chart(document.getElementById('complexityChart'), {
        type: 'bar',
        data: {
            labels: [{keyword1}, {keyword2}, {keyword3}],
            datasets: [
                {
                    label: '集成难度',
                    data: [8, 3, 5],  // 1-10分
                    backgroundColor: 'rgba(244,67,54,0.5)'
                },
                {
                    label: '调参难度',
                    data: [7, 2, 6],
                    backgroundColor: 'rgba(255,152,0,0.5)'
                },
                {
                    label: '维护成本',
                    data: [6, 2, 4],
                    backgroundColor: 'rgba(156,39,176,0.5)'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: { x: { stacked: true }, y: { stacked: true, max: 30 } }
        }
    });

    // 4. 性能雷达对比图 ⭐
    new Chart(document.getElementById('radarChart'), {
        type: 'radar',
        data: {
            labels: ['计算效率', '内存占用', '实现难度', '精度保持', '适用性', '成熟度'],
            datasets: [
                {
                    label: '{keyword1}',
                    data: [8, 7, 4, 9, 7, 8],  // 实际评分 1-10
                    borderColor: 'rgb(102,126,234)',
                    backgroundColor: 'rgba(102,126,234,0.2)',
                    pointBackgroundColor: 'rgb(102,126,234)'
                },
                {
                    label: '{keyword2}',
                    data: [9, 9, 9, 10, 8, 10],
                    borderColor: 'rgb(76,175,80)',
                    backgroundColor: 'rgba(76,175,80,0.2)',
                    pointBackgroundColor: 'rgb(76,175,80)'
                },
                {
                    label: '{keyword3}',
                    data: [9, 10, 7, 9, 9, 8],
                    borderColor: 'rgb(255,152,0)',
                    backgroundColor: 'rgba(255,152,0,0.2)',
                    pointBackgroundColor: 'rgb(255,152,0)'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 10,
                    ticks: { stepSize: 2 }
                }
            }
        }
    });
</script>
</html>
```

#### HTML 生成要求

**必须包含的 8 个可视化元素**：

1. **技术概览对比表格** - 基本信息横向对比
2. **架构对比流程图** - 并排展示多个技术的架构（Mermaid subgraph）
3. **性能对比柱状图** - 加速比、压缩比、精度保持（Chart.js）
4. **实现难度堆叠图** - 集成/调参/维护难度（Chart.js）
5. **性能雷达对比图** ⭐ - 6个维度综合评分（Chart.js）
6. **技术演进时间线** - 历史发展脉络（Mermaid timeline）
7. **选型决策树** - 交互式决策流程（Mermaid）
8. **应用场景矩阵** - 场景适配性表格（HTML table）

#### 质量标准

**中文化要求**：
- ✅ 页面标题、章节标题使用中文
- ✅ 流程图节点标签使用中文
- ✅ 图表标签和说明使用中文
- ✅ 核心技术术语保留英文
- ✅ 变量和维度标注使用数学符号

**视觉要求**：
- ✅ 渐变背景（#667eea → #764ba2）
- ✅ 白色卡片+阴影
- ✅ 圆角设计（border-radius: 15-20px）
- ✅ 色彩区分不同技术
- ✅ 交互式图表（Chart.js）
- ✅ 响应式布局

**内容要求**：
- ✅ 所有维度标注准确
- ✅ 所有数据基于实际论文
- ✅ 包含论文引用和页码
- ✅ 提供代码示例
- ✅ 不使用 emoji 表情符号

#### 与 comparison.md 的关系

**互补关系**：
- `comparison.md`: 详细的文字分析（12章节，~15,000字）
- `comparison.html`: 可视化呈现和交互式对比（8个图表）

**内容一致性**：
- HTML 中的所有数据必须与 Markdown 一致
- HTML 提供视觉化的快速理解
- Markdown 提供深度的文字分析

**使用场景**：
- 快速了解 → 先看 HTML（5-10分钟）
- 深度研究 → 再读 Markdown（30-60分钟）
- 技术选型 → HTML 决策树 + Markdown 选型建议

## 输出格式

### README.md - 概览文档

生成 `<output_dir>/README.md`：

```markdown
# {关键词列表} 技术对比分析

> 生成时间: {日期时间}
> 对比关键词: {keyword1}, {keyword2}, {keyword3}

## 快速导航

### 方法描述
- [{keyword1} 方法描述](methods/{keyword1}_method.md)
- [{keyword2} 方法描述](methods/{keyword2}_method.md)
- [{keyword3} 方法描述](methods/{keyword3}_method.md)

### 对比分析
- [横向对比分析 (Markdown)](comparison.md) ⭐ 详细文字分析
- [交互式对比可视化 (HTML)](comparison.html) ⭐ 图表和流程图

### 搜索结果
- [{keyword1} 搜索结果](search_results/{keyword1}_search.md)
- [{keyword2} 搜索结果](search_results/{keyword2}_search.md)
- [{keyword3} 搜索结果](search_results/{keyword3}_search.md)

## 核心发现

### 技术分类
- **类别 A**: {keywords}
- **类别 B**: {keywords}

### 主要差异
1. ...
2. ...
3. ...

### 选型建议速览
- **场景 1**: 推荐 {keyword}
- **场景 2**: 推荐 {keyword}
- **场景 3**: 推荐 {keyword}

## 知识库关联

### 相关 VLA 模型（task_1_vla）
- [模型名称](../task_1_vla/模型目录/)

### 相关 Encoder（task_2_encoder）
- [Encoder名称](../task_2_encoder/Encoder目录/)

### 相关训练方法（task_3_train_process）
- [方法名称](../task_3_train_process/方法目录/)

## 参考资源

### 核心论文
1. [{keyword1} 原始论文](arXiv链接)
2. [{keyword2} 原始论文](arXiv链接)
3. ...

### 代码仓库
1. [{keyword1} 实现](GitHub链接)
2. [{keyword2} 实现](GitHub链接)
3. ...

### 扩展阅读
- [资源标题](链接)
- ...
```

## 预计时间

- **2-3个关键词**: 5-10分钟（含 HTML 生成）
- **4-6个关键词**: 10-20分钟（含 HTML 生成）
- **7-8个关键词**: 20-30分钟（含 HTML 生成）

**时间分配**：
- 联网搜索: 20%
- 知识库搜索: 10%
- 方法描述生成: 30%
- 对比分析生成: 25%
- HTML 可视化生成: 15%

## 注意事项

### 搜索质量
- 优先搜索学术论文（arXiv、顶会）
- 验证信息来源的可靠性
- 避免过时的技术信息（优先 2024-2026）
- 交叉验证多个来源的信息

### 对比公平性
- 确保对比维度一致
- 使用相同的评测标准
- 避免主观臆断
- 基于实际数据和论文

### 知识库整合
- 充分利用已有分析成果
- 创建双向链接（对比文档 ↔ 已有分析）
- 发现新资源时更新 docs/references.yaml
- 保持知识库的一致性

### 文档质量
- 技术描述准确严谨
- 避免模糊表述
- 提供具体数字和案例
- 包含可操作的建议

## 适用场景

### ✅ 推荐使用

- 对比相似功能的不同实现（如多种压缩方法）
- 对比同一问题的不同解决方案
- 技术选型决策
- 文献调研
- 了解技术演进
- 学习新技术

### ❌ 不推荐使用

- 关键词过于宽泛（如"深度学习"）
- 关键词无关联性（如对比"ViT"和"LoRA"）
- 只需要单个技术的详细介绍（使用 /task_auto 分析相关论文）
- 关键词数量少于 2 个

## 后续扩展

### 已完成的功能 ✅
- ✅ 生成 `comparison.html` - 交互式对比图表
- ✅ 包含技术演进时间线（Mermaid）
- ✅ 性能对比雷达图（Chart.js）
- ✅ 架构对比流程图（Mermaid subgraph）
- ✅ 8 个完整的可视化元素

### 未来扩展方向

### 深度分析
- 支持 `-deep` 参数进行更深入的分析
- 自动下载关键词相关的核心论文
- 使用 /task_auto 分析论文并整合到对比中

### 持续更新
- 支持 `-update` 参数更新已有对比
- 检测新论文和新应用
- 更新性能数据和排名

## 输出文件说明

### comparison.md - 文字对比分析（必需）

**内容**: 12章节详细对比分析
**字数**: 15,000-20,000字
**格式**: Markdown
**用途**: 深度研究和文献综述

### comparison.html - 交互式可视化（必需）⭐

**内容**: 8个可视化元素
**格式**: HTML + Mermaid + Chart.js
**用途**: 快速了解和选型决策

**包含的可视化**：
1. ✅ 技术概览对比表格
2. ✅ 架构对比流程图（Mermaid subgraph）
3. ✅ 性能对比柱状图（加速比、压缩比）
4. ✅ 实现难度堆叠图（集成/调参/维护）
5. ✅ 性能雷达对比图（6维度评分）⭐
6. ✅ 技术演进时间线（Mermaid timeline）
7. ✅ 选型决策树（Mermaid 决策图）
8. ✅ 应用场景矩阵（适配性表格）

**交互特性**：
- 可点击 TOC 跳转章节
- Chart.js 图表可悬停查看数据
- Mermaid 流程图可缩放
- MathJax 渲染数学公式

### methods/*.md - 方法详解（每个关键词）

**内容**: 8章节技术详解
**字数**: 每个5,000-8,000字
**格式**: Markdown
**用途**: 深入了解单个技术

### search_results/*.md - 搜索结果（每个关键词）

**内容**: 搜索结果汇总
**格式**: Markdown
**用途**: 资源链接和进一步研究

## 相关文件

- 执行脚本: `scripts/run_task_comp.sh`
- 输出目录: `<output_dir>/`
- 知识库: `docs/references.yaml`
- 对比文档: `comparison.md` + `comparison.html` ⭐
- 方法描述: `methods/{keyword}_method.md`
- 搜索结果: `search_results/{keyword}_search.md`
