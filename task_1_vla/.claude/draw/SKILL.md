# Draw Paper Flowchart - Enhanced Edition v2.0

## 功能增强版本（2026-03-05 最新）

生成详尽的论文架构分析 HTML，结合 origin 版本和现有版本的优势：

**标准功能（保留）**：
- ✅ TOC 导航目录（可跳转章节）
- ✅ 多个详细流程图（整体 + 局部）
- ✅ 关键技术数学公式推导
- ✅ 算法伪代码和实现细节
- ✅ 性能分析和消融实验
- ✅ 交互式图表（Chart.js）
- ✅ 中文化标签和说明（核心术语保留英文）

**新增功能（origin 优势）**：
- ✅ **预测器时间建模详解**（时序处理机制）
- ✅ **探针模块详细说明**（分类探针、动作预测探针、问答探针）
- ✅ **数据流与维度变化**（每个模块的输入输出维度标注）
- ✅ **模块参数配置**（层数、隐藏维度、注意力头数）
- ✅ **模块训练流程图**（新增，模块级颗粒度）：
  - 单独训练的关键模块（如预测器）的训练策略流程
  - 每一步的维度变化
  - 预测地平线分支（短期/长期预测）
  - 损失计算方式

**严谨性保证（不可丢失）**：
- ✅ **Mermaid 节点不使用下标上标**（_ ^ {}）
- ✅ **公式检查**（validate_single_mermaid.py）
- ✅ **Figure 显示检查**（validate_with_images_html.py）
- ✅ **MathJax 支持**（公式在 description 中正常渲染）

## 使用方式

直接在 VLA 目录中调用，传入论文文件夹或 PDF 路径。

根据论文内容生成详细的架构流程图和技术分析。

## HTML 结构要求

### 1. 页面头部

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>[论文名称] 架构深度解析</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4/dist/chart.umd.js"></script>
    <script src="https://polyfill.io/v3/polyfill.min.js?features=es6"></script>
    <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    <style>
        /* 渐变背景 */
        body {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
        }
        /* TOC 样式 */
        .toc {
            background: white;
            padding: 40px;
            border-radius: 20px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .toc a { color: #667eea; text-decoration: none; }
        /* 章节样式 */
        .section {
            background: white;
            padding: 50px;
            border-radius: 20px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        /* 模块卡片 */
        .module-card {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 30px;
            border-radius: 15px;
            margin: 30px 0;
            border-left: 6px solid #667eea;
        }
        /* 信息框 */
        .function-box { background: #e8f5e9; border-left: 5px solid #4caf50; }
        .principle-box { background: #e3f2fd; border-left: 5px solid #2196f3; }
        .dataflow-box { background: #fff3e0; border-left: 5px solid #ff9800; }
        .rationale-box { background: #f3e5f5; border-left: 5px solid #9c27b0; }
        .performance-box { background: #fff9c4; border-left: 5px solid #ffc107; }
        /* Badge 标签 */
        .badge {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 8px 18px;
            border-radius: 25px;
            font-size: 14px;
            margin-right: 10px;
            font-weight: 600;
        }
        .page-badge { background: #764ba2; }
        .formula-badge { background: #f093fb; }
        /* 公式卡片 */
        .formula-card {
            background: white;
            padding: 30px;
            border-radius: 15px;
            margin: 30px 0;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        .formula-display {
            text-align: center;
            font-size: 1.2em;
            margin: 25px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
        }
        /* 变量列表 */
        .variable-list {
            list-style: none;
            padding: 0;
        }
        .variable-list li {
            margin: 15px 0;
            padding: 15px;
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            border-radius: 8px;
        }
        .var-name {
            font-family: 'Courier New', monospace;
            color: #e74c3c;
            font-weight: bold;
            font-size: 1.1em;
        }
    </style>
</head>
```

### 2. TOC 导航目录

**必须包含的 TOC 结构**：

```html
<div class="toc">
    <h2>目录</h2>
    <ul>
        <li><a href="#overview">整体架构概览</a></li>
        <li><a href="#module1">[核心模块1名称]</a></li>
        <li><a href="#module2">[核心模块2名称]</a></li>
        <li><a href="#module3">[核心模块3名称]</a></li>
        <li><a href="#formulas">关键公式详解</a></li>
        <li><a href="#algorithms">算法实现</a></li>
        <li><a href="#performance">性能分析</a></li>
    </ul>
</div>
```

### 3. 整体架构章节

**必须包含**：
- 章节 id 属性（用于跳转）
- 模块卡片说明
- 整体架构 Mermaid 流程图

```html
<section id="overview" class="section">
    <h2>整体架构概览</h2>

    <div class="module-card">
        <p style="font-size: 1.2em; line-height: 2;">
            [论文核心理念和整体架构简介]
        </p>
    </div>

    <div class="mermaid">
    graph TB
        Input["输入<br/>详细维度"] --> Module1["模块1<br/>━━━━━━━━━━<br/>输入: shape<br/>输出: shape<br/>━━━━━━━━━━<br/>关键参数"]
        Module1 --> Module2["模块2<br/>..."]
        Module2 --> Output["输出"]

        style Input fill:#e3f2fd
        style Module1 fill:#fff3e0
        style Module2 fill:#e8f5e9
        style Output fill:#a5d6a7
    </div>
</section>
```

### 4. 核心模块详解章节（2026-03-05 增强）

**每个核心模块必须包含**（结合 origin 优势）：

```html
<section id="module1" class="section">
    <h2>[模块名称]</h2>

    <!-- 章节引用 -->
    <div class="chapter-ref">
        <span class="badge">论文X.X节</span>
        <span class="badge page-badge">第X-X页</span>
        <span class="badge formula-badge">公式(X)-(X)</span>
    </div>

    <div class="module-card">
        <!-- 1. 模块功能 -->
        <h3>模块功能</h3>
        <div class="info-box function-box">
            <p>[模块要解决的核心问题和功能]</p>
        </div>

        <!-- 2. 技术原理 -->
        <h3>技术原理</h3>
        <div class="info-box principle-box">
            <p>[模块的技术实现原理]</p>
            <ul style="margin-left: 20px; margin-top: 10px;">
                <li><strong>原理点1</strong>：详细说明</li>
                <li><strong>原理点2</strong>：详细说明</li>
            </ul>
        </div>

        <!-- 3. 数据流与维度变化（增强版，origin 风格）⭐ -->
        <h3>数据流与维度变化</h3>
        <div class="info-box dataflow-box">
            <h4>输入输出维度</h4>
            <code>
                输入: (B, N, D) 批次×序列×特征<br/>
                ↓ 操作1: 投影层<br/>
                中间: (B, N, D') 维度变换<br/>
                ↓ 操作2: 注意力机制<br/>
                输出: (B, M, D') 序列压缩<br/>
            </code>

            <h4>参数配置（origin 风格）⭐</h4>
            <ul style="margin-left: 20px;">
                <li><strong>层数</strong>: 24层 Transformer</li>
                <li><strong>隐藏维度</strong>: 768</li>
                <li><strong>注意力头数</strong>: 12头</li>
                <li><strong>参数量</strong>: 300M</li>
                <li><strong>帧数配置</strong>: 8-32帧可配置</li>
                <li><strong>序列长度</strong>: 1920 tokens</li>
            </ul>

            <h4>处理流程（带维度）</h4>
            <ol style="margin-left: 20px;">
                <li>输入视频: (B, 8帧, 384×384, 3通道)</li>
                <li>Patch化: (B, 8, 576patches, 768维)</li>
                <li>位置编码: 添加可学习位置嵌入</li>
                <li>Transformer: 24层自注意力</li>
                <li>输出特征: (B, 8, 576, 768)</li>
            </ol>
        </div>

        <!-- 4. 设计原因 -->
        <h3>设计原因</h3>
        <div class="info-box rationale-box">
            <h4>为什么采用这种设计？</h4>
            <p><strong>问题背景</strong>：[现有方法的问题]</p>
            <ul style="margin-left: 20px;">
                <li>问题1：说明</li>
                <li>问题2：说明</li>
            </ul>
            <p style="margin-top: 10px;"><strong>本文解决方案</strong>：</p>
            <ul style="margin-left: 20px;">
                <li>创新点1：说明</li>
                <li>创新点2：说明</li>
                <li>实验证明：提升X%</li>
            </ul>
        </div>

        <!-- 5. 性能影响 -->
        <h3>性能影响</h3>
        <div class="info-box performance-box">
            <ul style="margin-left: 20px;">
                <li><strong>速度</strong>：相比基线加速X倍</li>
                <li><strong>精度</strong>：性能提升X%</li>
                <li><strong>内存</strong>：减少X%显存占用</li>
            </ul>
        </div>
    </div>

    <!-- 模块详细流程图（增强维度标注）⭐ -->
    <h3>详细流程图</h3>
    <div class="mermaid">
    graph TB
        Input["输入<br/>━━━<br/>(B, 8, 384×384, 3)"]
        --> Patch["Patch化<br/>━━━<br/>块大小: 16px<br/>(B, 8, 576, 768)"]
        --> Encoder["编码器<br/>━━━<br/>24层 Transformer<br/>12个注意力头"]
        --> Output["输出<br/>━━━<br/>(B, 8, 576, 768)"]
    </div>
</section>
```

**新增的 origin 风格元素**：
1. ✅ **参数配置列表**：层数、维度、头数、参数量
2. ✅ **帧数配置说明**：8-32帧、序列长度
3. ✅ **处理流程带维度**：每一步标注维度变化
4. ✅ **Mermaid 图中维度标注**：使用文字格式 `(B, 8, 576, 768)`

### 5. 关键公式详解章节

**必须包含**：

```html
<section id="formulas" class="section">
    <h2>关键公式详解</h2>

    <!-- 公式1 -->
    <div class="formula-card">
        <h3>公式1：[公式名称]</h3>

        <div class="chapter-ref">
            <span class="badge page-badge">第X页</span>
            <span class="badge formula-badge">公式(X)</span>
        </div>

        <!-- 公式展示 -->
        <div class="formula-display">
            $$[LaTeX 公式]$$
        </div>

        <!-- 变量详细解释 -->
        <h4>变量详细解释</h4>
        <ul class="variable-list">
            <li>
                <span class="var-name">$变量名 \in \mathbb{R}^{维度}$</span><br/>
                <strong>含义</strong>：变量的物理意义<br/>
                <strong>维度解析</strong>：<br/>
                &nbsp;&nbsp;• 维度1：说明<br/>
                &nbsp;&nbsp;• 维度2：说明<br/>
                <strong>来源</strong>：数据来源或计算方式
            </li>
            <!-- 更多变量 -->
        </ul>

        <!-- 推导过程 -->
        <h4>推导过程</h4>
        <ol style="margin-left: 20px; margin-top: 10px;">
            <li><strong>步骤1</strong>：详细说明</li>
            <li><strong>步骤2</strong>：详细说明</li>
            <li><strong>步骤3</strong>：详细说明</li>
        </ol>

        <!-- 实现要点 -->
        <h4>实现要点</h4>
        <ul style="margin-left: 20px; margin-top: 10px;">
            <li><strong>初始化</strong>：参数初始化方法</li>
            <li><strong>数值稳定</strong>：数值稳定性技巧</li>
            <li><strong>优化</strong>：计算优化方法</li>
        </ul>
    </div>

    <!-- 公式2、3... -->
</section>
```

### 6. 算法实现章节

```html
<section id="algorithms" class="section">
    <h2>算法实现</h2>

    <div class="algorithm">
        <h3>算法1：[算法名称]</h3>
        <pre><code class="language-python">
def algorithm_name(inputs):
    """
    算法功能说明

    输入:
        参数1: 说明, shape (维度)
        参数2: 说明, shape (维度)
    输出:
        结果: 说明, shape (维度)
    """
    # 步骤1: 详细注释
    step1_result = operation1(inputs)

    # 步骤2: 详细注释
    step2_result = operation2(step1_result)

    return final_result
        </code></pre>
    </div>

    <!-- 算法2、3... -->
</section>
```

### 7. 性能分析章节

```html
<section id="performance" class="section">
    <h2>性能分析与消融实验</h2>

    <!-- 性能对比图表 -->
    <div class="chart-container">
        <canvas id="performanceChart"></canvas>
    </div>

    <!-- 对比表格 -->
    <table class="comparison-table">
        <thead>
            <tr>
                <th>配置</th>
                <th>Token数</th>
                <th>训练时间</th>
                <th>指标1</th>
                <th>指标2</th>
                <th>加速比</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>基线</td>
                <td>1024</td>
                <td>10.0h</td>
                <td>80.0%</td>
                <td>70.0%</td>
                <td>1.0×</td>
            </tr>
            <!-- 更多配置 -->
        </tbody>
    </table>

    <!-- 消融实验分析 -->
    <div class="module-card">
        <h3>消融实验分析</h3>
        <div class="info-box performance-box">
            <h4>模块独立贡献</h4>
            <ul style="margin-left: 20px;">
                <li><strong>模块1</strong>：性能提升X%</li>
                <li><strong>模块2</strong>：性能提升X%</li>
                <li><strong>组合效果</strong>：性能提升X%（超过独立相加）</li>
            </ul>
        </div>
    </div>
</section>
```

### 8. Chart.js 配置

**页面末尾加入 JavaScript**：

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

    // 性能对比图表
    const ctx = document.getElementById('performanceChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['配置1', '配置2', '配置3', '配置4'],
            datasets: [{
                label: '性能指标1',
                data: [80.0, 82.5, 84.0, 85.0],
                backgroundColor: 'rgba(102, 126, 234, 0.5)',
                borderColor: 'rgb(102, 126, 234)',
                borderWidth: 2
            }, {
                label: '性能指标2',
                data: [70.0, 72.0, 73.5, 75.0],
                backgroundColor: 'rgba(118, 75, 162, 0.5)',
                borderColor: 'rgb(118, 75, 162)',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
</script>
```

## 质量要求

### 必须遵守的原则

1. **不使用 emoji**：保持学术严谨性
2. **中文化标签**：所有标题、说明使用中文，核心术语保留英文
3. **维度标注精确**：所有 shape 信息必须准确
4. **公式正确渲染**：MathJax 公式内部无空格
5. **流程图详细**：每个模块标注输入输出和关键参数
6. **章节可跳转**：TOC 链接必须正确对应 section id

### 内容完整性

每个核心模块必须包含：
- [ ] 模块功能说明
- [ ] 技术原理详解
- [ ] 数据流和维度变化
- [ ] 设计原因分析
- [ ] 性能影响评估
- [ ] 详细流程图

每个关键公式必须包含：
- [ ] 公式 LaTeX 展示
- [ ] 变量详细解释（含义、维度、来源）
- [ ] 推导过程
- [ ] 实现要点

性能分析必须包含：
- [ ] 交互式图表（Chart.js）
- [ ] 对比表格
- [ ] 消融实验分析
- [ ] 定量性能数据

### 流程图要求

**整体架构图**：
- 包含主要数据流
- 标注关键维度变化
- 使用颜色区分模块类型

**模块详细图**：
- 展示模块内部结构
- 标注子模块之间的连接
- 注明关键操作和参数

**最少流程图数量**：
- 1个整体架构图
- 每个核心模块1个详细流程图
- 至少3-5个流程图

## 示例参考

完整示例参考：`task_1_vla/No1_InternVL3-78B/analysis/analyse_optimized.html`

关键特点：
- TOC 导航清晰
- 多个详细流程图
- 公式推导完整
- 模块卡片结构化
- 性能分析可视化

## 生成步骤

1. 读取论文 PDF 或阅读笔记
2. 提取核心模块列表
3. 生成 TOC 目录结构
4. 为每个核心模块生成完整章节
5. 提取关键公式并详细解释
6. 编写算法伪代码
7. 准备性能对比数据
8. 生成 Chart.js 配置
9. 使用 Write 工具保存 HTML
10. 验证所有链接和流程图正确渲染

---

## ⭐ 维度变化标注要求（重要，2026-03-05增强）

### 流程图中必须包含的维度信息

每个模块节点必须明确标注输入输出维度，参考 origin 版本的详细风格。

**标准节点格式（增强版）**：
```
模块名称
━━━━━━━━━━
输入: (B, N, D)
输出: (B, M, D')
━━━━━━━━━━
参数: 24层, 768维
━━━━━━━━━━
操作: 注意力机制
```

**示例（数据流详细标注）**：
```mermaid
<!-- origin 风格：详细的维度变化 -->
A[冻结编码器输出<br/>━━━━━━<br/>h_t ∈ (B, 1024, D)]

A --> B[分类探针路径<br/>━━━━━━<br/>投影: (B, 1024, D) → (B, 1024, 4096)<br/>6层Transformer: 自注意力 + 交叉注意力<br/>可学习查询令: (1, 256, 4096)]

A --> C[动作预测路径<br/>━━━━━━<br/>预测器: 8帧 h_1...h_8<br/>历史窗口: 8帧<br/>焦点探针: α=0.25, γ=2.0<br/>多分类: EK100有600个动词, ~300个名词]

A --> D[视频问答探针路径<br/>━━━━━━<br/>视觉投影: (B, 1024, D) → (B, 1024, 4096)<br/>输入语言模型: 输入文本编码器输出<br/>端到端微调: 或采用编码器冻结策略]
```

**关键改进**：
1. ✅ 保持不使用下标上标（规避 Mermaid 炸弹）
2. ✅ 使用文字描述代替数学符号：`h_t` 写为 `h_t`（无下标）
3. ✅ 维度用文字格式：`(B, 1024, D)` 而非 `$\mathbb{R}^{B×1024×D}$`
4. ✅ 参数用自然语言：`8帧` 而非 `T=8`

### Mermaid 节点标注示例

#### 示例 1: 完整的维度标注

```mermaid
graph TB
    Input["输入图像<br/>━━━━━━━━━━<br/>输入: -<br/>输出: (B, 448, 448, 3)<br/>━━━━━━━━━━<br/>分辨率: 448×448<br/>通道: RGB"]

    Encoder["视觉编码器<br/>InternViT-300M-448px<br/>━━━━━━━━━━<br/>输入: (B, 448, 448, 3)<br/>输出: (B, 1024, 768)<br/>━━━━━━━━━━<br/>Patch size: 14×14<br/>Token数: 32×32=1024<br/>特征维度: 768"]

    PVTC["PVTC压缩<br/>Pixel-shuffle双查询<br/>━━━━━━━━━━<br/>输入: (B, 1024, 768)<br/>输出: (B, 256, 2048)<br/>━━━━━━━━━━<br/>压缩比: 4:1<br/>窗口: 2×2→1<br/>━━━━━━━━━━<br/>维度映射: 768→2048"]

    LLM["大语言模型<br/>InternLM2-1.8B<br/>━━━━━━━━━━<br/>输入: (B, 256, 2048)<br/>输出: (B, 256, 2048)<br/>━━━━━━━━━━<br/>层数: 23层<br/>注意力头数: 16"]

    Input -->|"Reshape<br/>(448,448,3)→(B,448,448,3)"| Encoder
    Encoder -->|"Token压缩<br/>(B,1024,768)→(B,256,2048)"| PVTC
    PVTC -->|"特征传递<br/>(B,256,2048)"| LLM
```

#### 示例 2: Token 压缩技术对比

```mermaid
graph LR
    Input["输入<br/>(B,1024,768)"]

    PS["Pixel-shuffle<br/>━━━━━━<br/>输出: (B,256,2048)<br/>压缩: 4:1"]

    TP["Triplane<br/>━━━━━━<br/>输出: (B,284,D)<br/>压缩: 3.6:1"]

    Flex["Flex<br/>━━━━━━<br/>输出: (B,51,D)<br/>压缩: 20:1"]

    Input --> PS
    Input --> TP
    Input --> Flex
```

### 连接线上的维度标注

在关键的数据流连接线上标注维度变化：

```mermaid
A -->|"维度变化说明<br/>(B,N1,D1)→(B,N2,D2)"| B
A -->|"Reshape<br/>(B,H,W,C)→(B,N,D)"| B
A -->|"压缩 4:1<br/>(B,1024,768)→(B,256,2048)"| B
```

### 必须标注的关键信息

**1. 输入维度**：
- 图像输入: (B, H, W, 3) 或 (B, C, H, W)
- 视频输入: (B, T, H, W, 3)
- Token序列: (B, N, D)
- 多摄像头: (B, C_cam, H, W, 3)

**2. 输出维度**：
- 压缩后Token: (B, N', D')
- 明确压缩比: N → N' (如 1024 → 256)

**3. 关键参数**：
- Patch size: P×P
- Token数量: N = (H/P) × (W/P)
- 特征维度: D
- 压缩比: ratio

**4. 操作说明**：
- Reshape: 维度重组
- Pooling: 池化操作
- Attention: 注意力压缩
- Pixel-shuffle: 像素重排

### Token 压缩模块特殊要求

**必须额外标注**：
- ✅ 压缩前Token数
- ✅ 压缩后Token数
- ✅ 压缩比（如 4:1、3.6:1、20:1）
- ✅ 压缩方法（Pixel-shuffle、Pooling、Attention、Triplane、Flex）
- ✅ 参数增量（如 +6.3M、+25M）

**完整示例**：
```mermaid
RVTC["RVTC动态切片<br/>━━━━━━━━━━<br/>输入: (B, H, W, 3)<br/>输出: (B, R, 448, 448, 3)<br/>━━━━━━━━━━<br/>R∈[1,6] (动态)<br/>切片策略: 边长匹配<br/>━━━━━━━━━━<br/>效果: Token数减少<br/>1792×448 → 2 slices<br/>━━━━━━━━━━<br/>参数量: 0 (零参数)"]
```

### 质量检查清单（新增维度标注项）

生成 HTML 后必须检查：
- [ ] ✅ 所有模块节点包含输入维度
- [ ] ✅ 所有模块节点包含输出维度
- [ ] ✅ Token 压缩模块标注压缩比
- [ ] ✅ 连接线上标注关键维度变化
- [ ] ✅ 维度标注格式统一（使用 (B, N, D) 格式）
- [ ] ✅ 压缩技术标注参数增量
- [ ] 所有维度标注清晰且准确
- [ ] 未知信息使用变量名而非编造数值
- [ ] 层数和 Head 数等关键参数已标注
- [ ] 没有任何 emoji 符号
- [ ] 流程图可以正确渲染
- [ ] 模型规格表信息完整
- [ ] 数据流说明清晰
- [ ] ⚠️ Mermaid 节点中避免复杂 LaTeX 命令（见下方规则）

## ⚠️ Mermaid 中的 LaTeX 使用规范（重要）

### 问题说明

Mermaid 流程图节点中的 LaTeX 公式可能导致渲染失败。某些复杂的 LaTeX 命令在 Mermaid 中兼容性差。

### 必须避免的 LaTeX 命令

**在 Mermaid 节点标签中，禁止使用以下 LaTeX 命令**：

#### 1. 箭头命令
- ❌ `\leftarrow`
- ❌ `\rightarrow`
- ❌ `\uparrow`
- ❌ `\downarrow`
- ❌ `\Leftarrow`
- ❌ `\Rightarrow`

**替代方案**：
- ✅ 用文字描述："赋值为"、"更新为"、"趋向于"
- ✅ 或使用简单符号：`=`、`:=`
- ✅ 示例：`$\hat{p}\leftarrow D$` → `$\hat{p}=D$` 或文字 "训练模型 $\hat{p}$"

#### 2. 求和/积分命令
- ❌ `\sum_{lower}^{upper}`
- ❌ `\prod_{lower}^{upper}`
- ❌ `\int_{lower}^{upper}`

**替代方案**：
- ✅ 用文字描述："累加"、"求和"
- ✅ 示例：`$\sum_{t=0}^{H-1}\gamma^t r_t$` → 文字 "累积奖励 $r$"

#### 3. 最值命令
- ❌ `\max_{subscript}`
- ❌ `\min_{subscript}`
- ❌ `\arg\max`
- ❌ `\arg\min`

**替代方案**：
- ✅ 用文字描述："最大化"、"选择最优"
- ✅ 示例：`$\max_a Q(s,a)$` → 文字 "选择最优动作"

#### 4. 分数命令
- ❌ `\frac{numerator}{denominator}`

**替代方案**：
- ✅ 使用斜线：`$a/b$`
- ✅ 或用文字："比值"、"除以"
- ✅ 示例：`$\frac{\alpha H}{1-\gamma}$` → `$\alpha H/(1-\gamma)$` 或文字 "误差项"

#### 5. 复杂符号
- ❌ `\cup`（并集）
- ❌ `\cap`（交集）
- ❌ `||x||`（双竖线范数）
- ❌ `\mathbb{E}`（期望）

**替代方案**：
- ✅ `\cup` → 用文字 "合并"、"加入"
- ✅ `||x||` → `\|x\|` 或文字 "范数"
- ✅ `\mathbb{E}` → 用文字 "期望"

### 推荐的安全 LaTeX 使用

**在 Mermaid 节点中，以下是安全的**：

✅ **简单变量和下标**：
- `$x$`、`$y_i$`、`$z^2$`
- `$V_{sim}$`、`$\pi_{real}$`、`$D_{train}$`

✅ **简单运算符**：
- `$a+b$`、`$x-y$`、`$xy$`（乘法用紧邻）
- `$a=b$`、`$x<y$`、`$a>b$`

✅ **简单希腊字母**：
- `$\alpha$`、`$\beta$`、`$\gamma$`、`$\epsilon$`
- `$\theta$`、`$\lambda$`、`$\mu$`、`$\sigma$`

✅ **简单帽子/波浪符号**：
- `$\hat{x}$`、`$\tilde{y}$`
- `$\bar{z}$`、`$\vec{v}$`

### 复杂公式的正确处理

**方案 1：移到 HTML description 部分**

```html
<!-- Mermaid 节点中简化 -->
<div class="mermaid">
    A[计算重塑奖励] --> B[更新策略]
</div>

<!-- 在 description 中展示完整公式 -->
<div class="description">
    <h3>重塑奖励公式</h3>
    <p>完整公式如下：</p>
    <div class="formula-display">
        $$\tilde{r}(s_t,a_t)=r_{real}(s_t)+\gamma V_{sim}(s_{t+1})-V_{sim}(s_t)$$
    </div>
</div>
```

**方案 2：用文字描述代替**

```mermaid
<!-- 原始（可能失败） -->
A[优化目标<br/>$\gamma^HV_{sim}(s_H)+\sum_{t=0}^{H-1}\gamma^tr(s_t)$]

<!-- 改为（安全） -->
A[优化H步目标<br/>终点价值 + 累积奖励]
```

### 自动检查脚本（生成后强制执行）

生成 HTML 后，**必须立即执行**以下检查和修复：

```bash
#!/bin/bash
# 文件路径
HTML_FILE="analyse.html"

echo "=========================================="
echo "🔍 开始检查 HTML 文件: $HTML_FILE"
echo "=========================================="

# 1. 检查 Unicode 箭头（优先修复）
echo -e "\n[1/4] 检查 Unicode 箭头..."
UNICODE_COUNT=$(grep -cE '→|←|↓|↑' "$HTML_FILE" 2>/dev/null || echo "0")

if [ "$UNICODE_COUNT" -gt 0 ]; then
    echo "⚠️ 发现 $UNICODE_COUNT 个 Unicode 箭头，自动修复中..."
    sed -i '' 's/→/-->/g' "$HTML_FILE"
    sed -i '' 's/←/<--/g' "$HTML_FILE"
    sed -i '' 's/↓/-->/g' "$HTML_FILE"
    sed -i '' 's/↑/-->/g' "$HTML_FILE"

    # 验证修复
    REMAINING=$(grep -cE '→|←|↓|↑' "$HTML_FILE" 2>/dev/null || echo "0")
    if [ "$REMAINING" -eq 0 ]; then
        echo "✅ Unicode 箭头已修复"
    else
        echo "❌ 仍有 $REMAINING 个 Unicode 箭头未修复"
    fi
else
    echo "✅ 无 Unicode 箭头"
fi

# 2. 检查复杂 LaTeX 命令
echo -e "\n[2/4] 检查复杂 LaTeX 命令..."
LATEX_ISSUES=$(grep -nE '\\(leftarrow|rightarrow|sum_|max_|min_|frac\{|\\cup|\\cap|mathbb\{E\}|\\int)' "$HTML_FILE" 2>/dev/null | grep -v "class=\"description\"" | grep -v "<li>" | grep -v "<p>")

if [ -n "$LATEX_ISSUES" ]; then
    echo "⚠️ 警告：Mermaid 节点中包含复杂 LaTeX 命令"
    echo "$LATEX_ISSUES" | head -10
    echo ""
    echo "建议修复："
    echo "  - 将复杂公式移到 <description> 部分"
    echo "  - 或用文字描述代替"
else
    echo "✅ Mermaid 节点中无复杂 LaTeX"
fi

# 3. 检查 * 号（乘法符号）
echo -e "\n[3/4] 检查乘法符号..."
STAR_IN_NODE=$(grep -n "graph \|subgraph \|-->" "$HTML_FILE" -A1 | grep "\*" | grep -v "\.js\|\.css\|/\*" | head -5)

if [ -n "$STAR_IN_NODE" ]; then
    echo "⚠️ 警告：节点中包含 * 符号（可能导致解析问题）"
    echo "$STAR_IN_NODE"
    echo ""
    echo "建议修复："
    echo "  - 用文字替代：'alpha * x' → '权重乘以 x'"
    echo "  - 或用 LaTeX：'\$\\alpha x\$'（紧邻表示乘法）"
else
    echo "✅ 节点中无 * 符号"
fi

# 4. 检查 emoji
echo -e "\n[4/4] 检查 emoji..."
if grep -qE '😀|📊|✅|❌|⚠️|🔥|💡|🚀' "$HTML_FILE"; then
    echo "⚠️ 发现 emoji 符号"
    grep -nE '😀|📊|✅|❌|⚠️|🔥|💡|🚀' "$HTML_FILE" | head -5
    echo "请移除 emoji 保持学术严谨性"
else
    echo "✅ 无 emoji 符号"
fi

echo ""
echo "=========================================="
echo "✅ 检查完成"
echo "=========================================="
echo ""
echo "📝 下一步："
echo "  1. 如有警告，手动修复问题行"
echo "  2. 在浏览器中打开验证渲染效果"
echo "  3. 确认所有 Mermaid 图正常显示"
```

### 快速修复命令

如果检查发现问题，可快速执行：

```bash
# 修复 Unicode 箭头
sed -i '' 's/→/-->/g' analyse.html
sed -i '' 's/←/<--/g' analyse.html
sed -i '' 's/↓/-->/g' analyse.html
sed -i '' 's/↑/-->/g' analyse.html

# 验证修复
echo "剩余 Unicode 箭头数量："
grep -cE '→|←|↓|↑' analyse.html || echo "0"
```

### 生成后验证流程（强制执行）

**步骤 1：自动检查和修复**
```bash
# 修复 Unicode 箭头
sed -i '' 's/→/-->/g' analyse.html
sed -i '' 's/←/<--/g' analyse.html

# 检查复杂 LaTeX
grep -E '\\(leftarrow|rightarrow|sum|frac|max|min)' analyse.html
```

**步骤 2：手动验证**
- 在浏览器中打开 `analyse.html`
- 检查所有 Mermaid 图是否正确渲染
- 如有渲染失败，简化节点中的公式

**步骤 3：问题修复**

如果发现渲染问题：
1. 定位包含复杂公式的节点
2. 将复杂公式移到 description 部分
3. 节点中只保留简单的文字描述
4. 重新验证

### 常见错误示例

#### 错误示例 1：复杂求和公式

```mermaid
<!-- ❌ 错误：复杂求和 -->
A[优化目标<br/>$\sum_{t=0}^{H-1}\gamma^t r(s_t,a_t)$]

<!-- ✅ 正确：简化描述 -->
A[优化H步累积奖励]

<!-- 公式移到 HTML -->
<p>优化目标：$$\sum_{t=0}^{H-1}\gamma^t r(s_t,a_t)$$</p>
```

#### 错误示例 2：箭头赋值

```mermaid
<!-- ❌ 错误：使用 \leftarrow -->
A[训练模型<br/>$\hat{p}\leftarrow D_{real}$]

<!-- ✅ 正确：简化 -->
A[训练生成式模型<br/>基于真实数据 $D_{real}$]
```

#### 错误示例 3：分数公式

```mermaid
<!-- ❌ 错误：使用 \frac -->
A[性能界<br/>$O(\frac{\alpha H}{1-\gamma}+\gamma^H\epsilon)$]

<!-- ✅ 正确：简化 -->
A[性能界<br/>误差项 + 价值差距项]

<!-- 公式移到 HTML -->
<p>性能界：$$O\left(\frac{\alpha H}{1-\gamma}+\gamma^H\epsilon\right)$$</p>
```

### 总结：Mermaid 节点 LaTeX 黄金法则

**DO**（推荐使用）：
- ✅ 简单变量：`$x$`、`$V_{sim}$`、`$\pi_k$`
- ✅ 简单运算：`$a+b$`、`$x=y$`
- ✅ 希腊字母：`$\alpha$`、`$\gamma$`
- ✅ 简单符号：`$\hat{p}$`、`$\tilde{r}$`

**DON'T**（避免使用）：
- ❌ 复杂命令：`\sum`、`\max`、`\frac`、`\int`
- ❌ LaTeX 箭头：`\leftarrow`、`\rightarrow`
- ❌ 集合运算：`\cup`、`\cap`、`\subset`
- ❌ 复杂符号：`\mathbb{E}`、`||x||`、`\arg\max`

**原则**：
- 🎯 Mermaid 节点 = 简洁的文字描述 + 简单变量
- 🎯 复杂公式 = 移到 HTML description 部分用 MathJax 渲染
- 🎯 当不确定时 = 优先用文字描述
