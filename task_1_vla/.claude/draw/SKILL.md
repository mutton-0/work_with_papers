# Draw Paper Flowchart

根据论文内容生成Mermaid流程图，展示方法架构和流程。

## 使用方式

目标文件: `{args}`

## 重要要求

1. **不使用emoji**: 流程图和HTML中不得出现任何emoji表情符号
2. **详细描述**: 标注模型层数、输入输出张量维度、位置编码信息
3. **维度准确性**: 如论文未明确说明具体数值，使用变量名(如B, T, C, H, W)或字母(M, N)代替，不要编造数值
4. **公式渲染**: 如需在流程图中使用数学符号，遵循Mermaid语法限制，避免LaTeX

## 任务步骤

### 1. 定位并分析PDF
- 如果输入是文件夹名，在该文件夹中找到PDF文件
- 如果输入是PDF路径，直接使用该文件
- **重点阅读Method/Approach/Architecture章节**
- **提取关键信息**: 层数、维度、参数量、位置编码方式

### 2. 理解论文方法

**必须提取的信息:**

1. **输入维度**
   - 图像尺寸: H x W
   - 相机数量: C
   - 时间步: T
   - Batch size: B
   - 输入格式: (B, T, C, H, W, 3)

2. **网络层数**
   - Encoder层数
   - Decoder层数
   - Transformer层数
   - 注意力Head数量

3. **特征维度**
   - 隐藏层维度: D或dim
   - 特征图尺寸: H' x W'
   - Token数量: N
   - 输出维度

4. **位置编码**
   - 空间位置编码: 2D/3D, 维度
   - 时间位置编码: learnable/sinusoidal, 维度
   - 相机位置编码: 方式, 维度

5. **数据流**
   - 每个模块的输入输出维度
   - 维度变换方式(reshape, flatten, etc.)

### 3. 绘制Mermaid流程图

**流程图必须包含的信息:**

每个模块标注格式:
```
模块名称
输入: (维度)
输出: (维度)
层数: X layers
其他关键参数
```

**示例流程图（包含详细维度信息）:**

```mermaid
graph TB
    subgraph Input["Input Layer"]
        A["Multi-Camera Images<br/>Shape: (B, T, C, H, W, 3)<br/>B=batch, T=4, C=6<br/>H=W=224"]
    end

    subgraph Encoder["Vision Encoder"]
        B["Vision Transformer (ViT)<br/>Input: (B*T*C, 3, 224, 224)<br/>Patch size: 16x16<br/>Layers: L=12<br/>Hidden dim: D=768<br/>Heads: 12<br/>Output: (B*T*C, N, D)<br/>N=196 patches"]
    end

    subgraph PosEnc["Position Encoding"]
        C1["Spatial PE: 2D Sinusoidal<br/>Dim: D=768"]
        C2["Temporal PE: Learnable<br/>Embedding(T=4, D=768)"]
        C3["Camera PE: Learnable<br/>Embedding(C=6, D=768)"]
    end

    subgraph Fusion["Multi-Modal Fusion"]
        D["Transformer Decoder<br/>Input: (B, T*C*N, D)<br/>Layers: L'=6<br/>Heads: 8<br/>Query tokens: Q=100<br/>Output: (B, Q, D)"]
    end

    subgraph Tasks["Task Heads"]
        E1["Detection Head<br/>Input: (B, Q, D)<br/>Output: (B, Q, 10)<br/>10=class+box"]
        E2["Planning Head<br/>Input: (B, Q, D)<br/>MLP layers: 3<br/>Output: (B, T_future, 2)<br/>T_future=6, 2=xy"]
    end

    subgraph Output["Output"]
        F1["Detection Results<br/>(B, N_det, 10)"]
        F2["Trajectory Waypoints<br/>(B, 6, 2)"]
    end

    A --> B
    B --> C1
    B --> C2
    B --> C3
    C1 --> D
    C2 --> D
    C3 --> D
    D --> E1
    D --> E2
    E1 --> F1
    E2 --> F2

    style Input fill:#e3f2fd
    style Encoder fill:#fff3e0
    style PosEnc fill:#f3e5f5
    style Fusion fill:#e8f5e9
    style Tasks fill:#ffe0b2
    style Output fill:#fce4ec
```

**关键要求:**

1. **维度标注规范**:
   - 使用标准张量表示: (B, T, C, H, W)
   - 明确说明每个字母的含义
   - 如果论文给出具体数值，标注出来: T=4, C=6
   - 如果未说明，使用变量: N_queries, D_hidden

2. **层数信息**:
   - Transformer layers: L=12
   - MLP layers: 3
   - Attention heads: 12

3. **位置编码详情**:
   - 类型: Learnable / Sinusoidal / Rotary
   - 维度: D=768
   - 实现方式: Embedding(vocab_size, dim)

4. **不要编造数据**:
   - 如果论文说"multi-layer"但未说明层数，标注为"L layers"
   - 如果说"high-dimensional"但未说明维度，标注为"D dim"
   - 如果说"multiple queries"但未说明数量，标注为"N queries"

### 4. 生成HTML文件

**HTML模板（不含emoji，支持数学符号）:**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>论文标题 - 方法流程图</title>

    <!-- Mermaid -->
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>

    <!-- 如果流程图外需要渲染公式，引入MathJax -->
    <script>
    MathJax = {
      tex: {
        inlineMath: [['$', '$'], ['\\(', '\\)']],
        displayMath: [['$$', '$$'], ['\\[', '\\]']]
      }
    };
    </script>
    <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>

    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif;
            margin: 0;
            padding: 20px;
            background: #f5f5f5;
            color: #333;
        }
        .container {
            max-width: 1600px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 30px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
            border-left: 4px solid #3498db;
            padding-left: 15px;
        }
        .description {
            margin: 20px 0;
            padding: 20px;
            background: #f8f9fa;
            border-left: 4px solid #3498db;
            border-radius: 4px;
        }
        .description h3 {
            margin-top: 0;
            color: #2c3e50;
        }
        .description ul {
            margin: 10px 0;
            padding-left: 20px;
        }
        .description li {
            margin: 8px 0;
            line-height: 1.6;
        }
        .mermaid {
            text-align: center;
            margin: 40px 0;
            background: white;
        }
        .specs {
            margin: 30px 0;
            padding: 20px;
            background: #fff3e0;
            border-radius: 4px;
        }
        .specs h3 {
            margin-top: 0;
            color: #e65100;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #f5f5f5;
            font-weight: 600;
            color: #2c3e50;
        }
        code {
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: "Courier New", monospace;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>论文标题 - 方法流程图</h1>

        <div class="description">
            <h3>核心创新点</h3>
            <ul>
                <li>创新点1: 具体描述</li>
                <li>创新点2: 具体描述</li>
                <li>创新点3: 具体描述</li>
            </ul>
        </div>

        <div class="specs">
            <h3>模型规格</h3>
            <table>
                <tr>
                    <th>组件</th>
                    <th>配置</th>
                    <th>维度/参数</th>
                </tr>
                <tr>
                    <td>输入</td>
                    <td>多相机图像序列</td>
                    <td><code>(B, T=4, C=6, 224, 224, 3)</code></td>
                </tr>
                <tr>
                    <td>Vision Encoder</td>
                    <td>ViT-B/16</td>
                    <td>L=12层, D=768, Heads=12</td>
                </tr>
                <tr>
                    <td>位置编码</td>
                    <td>Spatial + Temporal + Camera</td>
                    <td>每个维度: 768</td>
                </tr>
                <tr>
                    <td>Transformer Decoder</td>
                    <td>多层注意力</td>
                    <td>L=6层, Q=100 queries, D=768</td>
                </tr>
                <tr>
                    <td>Detection Head</td>
                    <td>分类 + 回归</td>
                    <td><code>(B, N, 10)</code></td>
                </tr>
                <tr>
                    <td>Planning Head</td>
                    <td>轨迹预测</td>
                    <td><code>(B, T_future=6, 2)</code></td>
                </tr>
            </table>
        </div>

        <h2>方法流程图</h2>
        <div class="mermaid">
graph TB
    subgraph Input["Input Layer"]
        A["Multi-Camera Images<br/>Shape: (B, T, C, H, W, 3)<br/>B=batch, T=4, C=6<br/>H=W=224"]
    end

    subgraph Encoder["Vision Encoder"]
        B["Vision Transformer (ViT)<br/>Input: (B*T*C, 3, 224, 224)<br/>Patch size: 16x16<br/>Layers: L=12<br/>Hidden dim: D=768<br/>Heads: 12<br/>Output: (B*T*C, N, D)<br/>N=196 patches"]
    end

    subgraph PosEnc["Position Encoding"]
        C1["Spatial PE: 2D Sinusoidal<br/>Dim: D=768"]
        C2["Temporal PE: Learnable<br/>Embedding(T=4, D=768)"]
        C3["Camera PE: Learnable<br/>Embedding(C=6, D=768)"]
    end

    subgraph Fusion["Multi-Modal Fusion"]
        D["Transformer Decoder<br/>Input: (B, T*C*N, D)<br/>Layers: L'=6<br/>Heads: 8<br/>Query tokens: Q=100<br/>Output: (B, Q, D)"]
    end

    subgraph Tasks["Task Heads"]
        E1["Detection Head<br/>Input: (B, Q, D)<br/>Output: (B, Q, 10)"]
        E2["Planning Head<br/>Input: (B, Q, D)<br/>MLP layers: 3<br/>Output: (B, T_future, 2)"]
    end

    A --> B
    B --> C1
    B --> C2
    B --> C3
    C1 --> D
    C2 --> D
    C3 --> D
    D --> E1
    D --> E2

    style Input fill:#e3f2fd
    style Encoder fill:#fff3e0
    style PosEnc fill:#f3e5f5
    style Fusion fill:#e8f5e9
    style Tasks fill:#ffe0b2
        </div>

        <div class="description">
            <h3>数据流说明</h3>
            <ul>
                <li>输入: 多相机图像经过预处理后输入网络</li>
                <li>编码: Vision Encoder提取每个图像的patch特征</li>
                <li>位置编码: 添加空间、时间和相机位置信息</li>
                <li>融合: Transformer Decoder融合多视角时序特征</li>
                <li>输出: 多任务头并行输出检测和规划结果</li>
            </ul>
        </div>
    </div>

    <script>
        mermaid.initialize({
            startOnLoad: true,
            theme: 'default',
            flowchart: {
                useMaxWidth: true,
                htmlLabels: true,
                curve: 'basis'
            }
        });
    </script>
</body>
</html>
```

**保存位置:**
- 保存为 `{folder_name}/flowchart.html`

## 绘图原则

1. **详细标注**: 每个模块必须包含输入输出维度、层数等关键信息
2. **清晰层次**: 使用subgraph组织不同层次的模块
3. **颜色区分**: 用不同颜色标识不同功能模块
4. **准确性**: 不编造数据，未知信息使用变量名
5. **专业术语**: 保持英文或使用中英对照
6. **禁止emoji**: 任何地方都不使用emoji表情符号

## 维度表示规范

**推荐的变量命名:**
- B: Batch size
- T: Time steps (时间步)
- C: Camera count (相机数量)
- H, W: Height, Width (高度、宽度)
- N: Number of tokens/patches
- D: Hidden dimension (隐藏层维度)
- L: Number of layers (层数)
- Q: Number of queries
- M: Arbitrary dimension (任意维度)

**示例标注:**
```
正确: "Input: (B, T=4, C=6, H, W, 3)"
正确: "Layers: L=12"
正确: "Output: (B, N, D=768)"
正确: "Queries: Q queries" (论文未说明具体数量)
正确: "MLP: M layers" (论文未说明具体层数)

错误: "Input: (32, 4, 6, 224, 224, 3)" (不要假设batch size)
错误: "Layers: 大约10层" (不准确)
错误: "Output: 高维特征" (太模糊)
```

## 公式处理

**注意**: Mermaid流程图内部不支持LaTeX渲染。

**解决方案:**
1. 在流程图节点中，避免使用复杂公式
2. 简单符号可以用文本: "dim=D", "size=NxN"
3. 复杂公式放在HTML的文字说明区域，使用MathJax渲染

**示例:**
```
流程图内: "Linear: D -> D/2"
说明区域: 线性变换将维度从 $D$ 降至 $D/2$，计算公式为 $y = Wx + b$
```

## 注意事项

1. **维度准确性最重要**
   - 从论文中提取准确的维度信息
   - 不确定的地方使用变量名
   - 在规格表中列出所有关键维度

2. **层数和参数**
   - 明确标注Transformer层数
   - 标注注意力Head数量
   - 标注隐藏层维度

3. **位置编码**
   - 说明类型: Learnable / Sinusoidal / RoPE
   - 标注维度
   - 说明应用位置

4. **禁止事项**
   - 不使用emoji
   - 不编造未知数据
   - 不使用模糊描述

5. **专业性**
   - 使用规范的张量表示
   - 保持术语一致性
   - 数据流方向清晰

## 质量检查清单

生成HTML后检查:
- [ ] 所有维度标注清晰且准确
- [ ] 未知信息使用变量名而非编造数值
- [ ] 层数和Head数等关键参数已标注
- [ ] 位置编码方式和维度已说明
- [ ] 没有任何emoji符号
- [ ] 流程图可以正确渲染
- [ ] 模型规格表信息完整
- [ ] 数据流说明清晰
