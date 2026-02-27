# Draw Paper Flowchart - Enhanced Edition

## 功能增强版本

生成详尽的论文架构分析 HTML，参考 analyse_optimized.html 格式，包含：
- ✅ TOC 导航目录（可跳转章节）
- ✅ 多个详细流程图（整体 + 局部）
- ✅ 关键技术数学公式推导
- ✅ 算法伪代码和实现细节
- ✅ 模块功能、原理、数据流、设计原因详解
- ✅ 性能分析和消融实验
- ✅ 交互式图表（Chart.js）
- ✅ 中文化标签和说明（核心术语保留英文）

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

### 4. 核心模块详解章节

**每个核心模块必须包含**：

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

        <!-- 3. 数据流与维度变化 -->
        <h3>数据流与维度变化</h3>
        <div class="info-box dataflow-box">
            <code>
                输入 (shape) → 操作1 → 中间结果 (shape)<br/>
                → 操作2 → 输出 (shape)
            </code>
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

    <!-- 模块详细流程图 -->
    <h3>详细流程图</h3>
    <div class="mermaid">
    graph TB
        [详细的模块内部流程图]
    </div>
</section>
```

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

## ⭐ 维度变化标注要求（重要）

### 流程图中必须包含的维度信息

每个模块节点必须明确标注输入输出维度，格式如下：

**标准节点格式**：
```
模块名称 [英文名称]
━━━━━━━━━━
输入: (维度信息)
输出: (维度信息)
━━━━━━━━━━
关键参数
━━━━━━━━━━
压缩比/操作说明
```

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
