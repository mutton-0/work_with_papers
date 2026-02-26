# Draw Paper Flowchart

⚠️ **已弃用 - 请使用 `/task_auto` 替代**

**本 skill 已被整合到 `task_auto` 中，建议直接使用：**
```bash
/task_auto -link {url} -dir task_1_vla
```

`task_auto` 自动生成中文 HTML 架构流程图：
- ✅ 所有节点标签中文化
- ✅ 核心术语保留英文
- ✅ 交互式 Mermaid 流程图
- ✅ 完整的页面样式和说明

详见：`.claude/skills/task_auto/SKILL.md`

---

## 原有功能说明（仅供参考）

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

### 2. 理解论文方法（E2E-Path级别要求）

**必须提取的详细信息:**

#### 2.1 输入规格表

| 输入类型 | Shape信息 | 数据类型 | 说明 |
|---------|----------|---------|------|
| 图像输入 | (B, T, C, H, W, 3) | float32 | B=batch, T=时间步, C=相机数 |
| 文本输入 | (B, L) | long | L=序列长度 |
| 动作历史 | (B, T, A) | float32 | A=动作维度 |

**具体数值示例**（如论文提供）：
- 图像：(B, T=4, C=6, 224, 224, 3)
- 文本：(B, L≤512)
- 动作：(B, T=10, A=7)

#### 2.2 网络配置表

| 模块 | 层数 | 隐藏维度 | 注意力头数 | 其他参数 |
|-----|------|---------|-----------|---------|
| Vision Encoder | L=12 | D=768 | H=12 | Patch=16×16 |
| Projector | - | 768→4096 | - | Type=MLP |
| LLM | L'=32 | D=4096 | H=32 | Context=8192 |
| Action Decoder | L''=6 | D=512 | H=8 | Type=Transformer |

#### 2.3 特征维度变换表

| 阶段 | 输入Shape | 操作 | 输出Shape | 说明 |
|-----|----------|------|----------|------|
| Patch Embed | (B, 3, 224, 224) | Conv(16×16) | (B, 196, 768) | 196=(224/16)² |
| Vision Encoder | (B, 196, 768) | ViT-L/14 | (B, 196, 768) | 12层 |
| Token Compress | (B, 196, 768) | Projector | (B, 64, 4096) | 压缩+映射 |
| LLM | (B, 64+L, 4096) | GPT | (B, 64+L, 4096) | 32层 |
| Action Head | (B, 64+L, 4096) | Linear | (B, A, V) | A=7, V=256 |

#### 2.4 位置编码规格表

| 编码类型 | 实现方式 | 维度 | 应用位置 | 说明 |
|---------|---------|------|---------|------|
| 空间PE | 2D Sinusoidal | D=768 | Vision Encoder | $PE(pos, 2i) = \sin(pos/10000^{2i/D})$ |
| 时间PE | Learnable Embedding | D=768 | After Vision | Embedding(T=4, D=768) |
| 相机PE | Learnable Embedding | D=768 | After Vision | Embedding(C=6, D=768) |
| RoPE | Rotary Position | - | LLM | 旋转位置编码 |

#### 2.5 数据流追踪

每个模块必须标注：
- 输入Shape：精确到每个维度
- 输出Shape：精确到每个维度
- 维度变换操作：Reshape/Flatten/Transpose/etc.
- 参数量：如可获得

**示例**：
```
Input(B,3,224,224) → PatchEmbed → (B,196,768)
→ +PE(B,196,768) → ViT(12层) → (B,196,768)
→ Pool → (B,1,768) → MLP → (B,1,4096)
```

### 3. 绘制Mermaid流程图（E2E-Path风格）

**流程图必须包含的详细信息:**

#### 3.1 每个模块标注格式（强制要求）

```
模块名称 [英文]
━━━━━━━━━━━━━━━━
输入: (精确Shape)
输出: (精确Shape)
━━━━━━━━━━━━━━━━
层数: L=X
维度: D=Y
头数: H=Z (如有)
━━━━━━━━━━━━━━━━
参数量: M params (如有)
关键操作: 具体说明
```

#### 3.2 数据变换标注

在连接线上标注维度变换：
```
A -->|"(B,N,C) → (B,M,D)"| B
```

#### 3.3 子图划分

使用subgraph清晰组织：
- Input Layer（输入层）
- Vision Encoding（视觉编码）
- Position Encoding（位置编码）
- Multi-Modal Fusion（多模态融合）
- Task Heads（任务头）
- Output Layer（输出层）

**示例流程图（E2E-Path级别详细标注）:**

```mermaid
graph TB
    subgraph Input["输入层 Input Layer"]
        A["多相机图像 Multi-Camera Images<br/>━━━━━━━━━━━━━━━━<br/>Shape: (B, T, C, H, W, 3)<br/>B=batch size<br/>T=4 时间步<br/>C=6 相机数<br/>H=W=224 分辨率<br/>━━━━━━━━━━━━━━━━<br/>数据类型: torch.float32<br/>归一化: ImageNet stats"]
    end

    subgraph Encoder["视觉编码器 Vision Encoder"]
        B["Vision Transformer ViT-L/14<br/>━━━━━━━━━━━━━━━━<br/>输入: (B*T*C, 3, 224, 224)<br/>输出: (B*T*C, N, D)<br/>━━━━━━━━━━━━━━━━<br/>Patch size: 16×16<br/>Patch数: N=196<br/>层数: L=12<br/>隐藏维度: D=768<br/>注意力头数: H=12<br/>━━━━━━━━━━━━━━━━<br/>参数量: 86M params<br/>操作: PatchEmbed + 12×TransformerBlock"]
    end

    subgraph PosEnc["位置编码 Position Encoding"]
        C1["空间位置编码 Spatial PE<br/>━━━━━━━━━━━━━━━━<br/>类型: 2D Sinusoidal<br/>维度: D=768<br/>应用: 每个patch<br/>公式: PE(pos,2i)=sin(pos/10000^(2i/D))"]
        C2["时间位置编码 Temporal PE<br/>━━━━━━━━━━━━━━━━<br/>类型: Learnable Embedding<br/>参数: Embedding(T=4, D=768)<br/>应用: 每个时间步<br/>初始化: Normal(0, 0.02)"]
        C3["相机位置编码 Camera PE<br/>━━━━━━━━━━━━━━━━<br/>类型: Learnable Embedding<br/>参数: Embedding(C=6, D=768)<br/>应用: 每个相机<br/>初始化: Normal(0, 0.02)"]
    end

    subgraph Fusion["多模态融合 Multi-Modal Fusion"]
        D["Transformer Decoder<br/>━━━━━━━━━━━━━━━━<br/>输入: (B, T×C×N, D)<br/>T×C×N = 4×6×196 = 4704<br/>输出: (B, Q, D)<br/>━━━━━━━━━━━━━━━━<br/>层数: L'=6<br/>维度: D=768<br/>注意力头数: H=8<br/>Query数: Q=100<br/>━━━━━━━━━━━━━━━━<br/>参数量: 32M params<br/>操作: Query + 6×DecoderBlock"]
    end

    subgraph Tasks["任务头 Task Heads"]
        E1["检测头 Detection Head<br/>━━━━━━━━━━━━━━━━<br/>输入: (B, Q, D)<br/>MLP: D→D/2→10<br/>输出: (B, Q, 10)<br/>━━━━━━━━━━━━━━━━<br/>10维: 类别(6) + 边界框(4)<br/>激活: Sigmoid for box<br/>损失: FocalLoss + GIoULoss"]
        E2["规划头 Planning Head<br/>━━━━━━━━━━━━━━━━<br/>输入: (B, Q, D)<br/>MLP: 3层 D→512→256→12<br/>Reshape: 12 → (6, 2)<br/>输出: (B, T_future, 2)<br/>━━━━━━━━━━━━━━━━<br/>T_future=6 未来时间步<br/>2维: (x, y) 坐标<br/>损失: L1Loss"]
    end

    subgraph Output["输出层 Output"]
        F1["检测结果 Detection Results<br/>━━━━━━━━━━━━━━━━<br/>Shape: (B, N_det, 10)<br/>N_det: 检测到的物体数<br/>后处理: NMS(IoU=0.5)"]
        F2["轨迹路点 Trajectory Waypoints<br/>━━━━━━━━━━━━━━━━<br/>Shape: (B, 6, 2)<br/>坐标系: 车辆中心<br/>范围: x∈[-50,50], y∈[-50,50]"]
    end

    A -->|"Reshape<br/>(B,T,C,H,W,3) → (B×T×C,3,H,W)"| B
    B -->|"(B×T×C,N,D)"| C1
    B -->|"(B×T×C,N,D)"| C2
    B -->|"(B×T×C,N,D)"| C3
    C1 -->|"Add PE<br/>(B×T×C,N,D)"| D
    C2 -->|"Broadcast & Add<br/>(B×T×C,N,D)"| D
    C3 -->|"Broadcast & Add<br/>(B×T×C,N,D)"| D
    D -->|"Extract queries<br/>(B,Q,D)"| E1
    D -->|"Extract queries<br/>(B,Q,D)"| E2
    E1 -->|"Filter & NMS"| F1
    E2 -->|"Denormalize"| F2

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
            <h3>模型详细规格表（E2E-Path风格）</h3>

            <h4>输入输出规格</h4>
            <table>
                <tr>
                    <th>特征名称</th>
                    <th>Shape信息</th>
                    <th>数据类型</th>
                    <th>说明</th>
                </tr>
                <tr>
                    <td>输入图像</td>
                    <td><code>(B, T=4, C=6, 224, 224, 3)</code></td>
                    <td>torch.float32</td>
                    <td>多相机多时间步RGB图像，归一化到[0,1]</td>
                </tr>
                <tr>
                    <td>文本指令</td>
                    <td><code>(B, L)</code></td>
                    <td>torch.long</td>
                    <td>tokenized文本，L≤512</td>
                </tr>
                <tr>
                    <td>检测输出</td>
                    <td><code>(B, N_det, 10)</code></td>
                    <td>torch.float32</td>
                    <td>10维: 类别(6) + 边界框(4)</td>
                </tr>
                <tr>
                    <td>轨迹输出</td>
                    <td><code>(B, T_future=6, 2)</code></td>
                    <td>torch.float32</td>
                    <td>6个未来时间步的(x,y)坐标</td>
                </tr>
            </table>

            <h4>网络架构参数</h4>
            <table>
                <tr>
                    <th>组件</th>
                    <th>层数</th>
                    <th>隐藏维度</th>
                    <th>注意力头数</th>
                    <th>参数量</th>
                    <th>说明</th>
                </tr>
                <tr>
                    <td>Vision Encoder</td>
                    <td>L=12</td>
                    <td>D=768</td>
                    <td>H=12</td>
                    <td>86M</td>
                    <td>ViT-L/14, Patch=14×14</td>
                </tr>
                <tr>
                    <td>Projector</td>
                    <td>2</td>
                    <td>768→4096</td>
                    <td>-</td>
                    <td>6.3M</td>
                    <td>2层MLP，GELU激活</td>
                </tr>
                <tr>
                    <td>LLM Backbone</td>
                    <td>L'=32</td>
                    <td>D'=4096</td>
                    <td>H'=32</td>
                    <td>7B</td>
                    <td>LLaMA-2架构</td>
                </tr>
                <tr>
                    <td>Transformer Decoder</td>
                    <td>L''=6</td>
                    <td>D=768</td>
                    <td>H=8</td>
                    <td>32M</td>
                    <td>Query-based，Q=100</td>
                </tr>
                <tr>
                    <td>Detection Head</td>
                    <td>3</td>
                    <td>768→384→10</td>
                    <td>-</td>
                    <td>0.6M</td>
                    <td>3层MLP</td>
                </tr>
                <tr>
                    <td>Planning Head</td>
                    <td>3</td>
                    <td>768→512→256→12</td>
                    <td>-</td>
                    <td>1.2M</td>
                    <td>输出reshape为(6,2)</td>
                </tr>
            </table>

            <h4>维度变换流程</h4>
            <table>
                <tr>
                    <th>阶段</th>
                    <th>模块</th>
                    <th>输入Shape</th>
                    <th>输出Shape</th>
                    <th>操作说明</th>
                </tr>
                <tr>
                    <td>1</td>
                    <td>Input</td>
                    <td>-</td>
                    <td>(B, T, C, H, W, 3)</td>
                    <td>原始输入</td>
                </tr>
                <tr>
                    <td>2</td>
                    <td>Reshape</td>
                    <td>(B, T, C, H, W, 3)</td>
                    <td>(B×T×C, 3, H, W)</td>
                    <td>展平时间和相机维度</td>
                </tr>
                <tr>
                    <td>3</td>
                    <td>Patch Embed</td>
                    <td>(B×T×C, 3, 224, 224)</td>
                    <td>(B×T×C, N=196, 768)</td>
                    <td>Conv2d(3,768,k=14,s=14)</td>
                </tr>
                <tr>
                    <td>4</td>
                    <td>ViT Encoder</td>
                    <td>(B×T×C, 196, 768)</td>
                    <td>(B×T×C, 196, 768)</td>
                    <td>12层Transformer</td>
                </tr>
                <tr>
                    <td>5</td>
                    <td>Add PE</td>
                    <td>(B×T×C, 196, 768)</td>
                    <td>(B×T×C, 196, 768)</td>
                    <td>Spatial+Temporal+Camera</td>
                </tr>
                <tr>
                    <td>6</td>
                    <td>Reshape</td>
                    <td>(B×T×C, N, D)</td>
                    <td>(B, T×C×N, D)</td>
                    <td>恢复batch维度</td>
                </tr>
                <tr>
                    <td>7</td>
                    <td>Decoder</td>
                    <td>(B, 4704, 768)</td>
                    <td>(B, Q=100, 768)</td>
                    <td>Query-based attention</td>
                </tr>
                <tr>
                    <td>8</td>
                    <td>Task Heads</td>
                    <td>(B, 100, 768)</td>
                    <td>(B, N, 10) + (B, 6, 2)</td>
                    <td>并行MLP输出</td>
                </tr>
            </table>

            <h4>位置编码配置</h4>
            <table>
                <tr>
                    <th>类型</th>
                    <th>实现方式</th>
                    <th>维度</th>
                    <th>参数</th>
                    <th>公式/说明</th>
                </tr>
                <tr>
                    <td>空间PE</td>
                    <td>2D Sinusoidal</td>
                    <td>768</td>
                    <td>无需学习</td>
                    <td>$\text{PE}(pos, 2i) = \sin(pos/10000^{2i/D})$</td>
                </tr>
                <tr>
                    <td>时间PE</td>
                    <td>Learnable</td>
                    <td>768</td>
                    <td>Embedding(4, 768)</td>
                    <td>Normal初始化(0, 0.02)</td>
                </tr>
                <tr>
                    <td>相机PE</td>
                    <td>Learnable</td>
                    <td>768</td>
                    <td>Embedding(6, 768)</td>
                    <td>Normal初始化(0, 0.02)</td>
                </tr>
                <tr>
                    <td>RoPE</td>
                    <td>Rotary</td>
                    <td>4096</td>
                    <td>无需学习</td>
                    <td>应用于LLM层，$\theta_i=10000^{-2i/D}$</td>
                </tr>
            </table>

            <h4>损失函数与权重</h4>
            <table>
                <tr>
                    <th>损失项</th>
                    <th>计算公式</th>
                    <th>权重</th>
                    <th>Shape</th>
                    <th>说明</th>
                </tr>
                <tr>
                    <td>检测分类损失</td>
                    <td>FocalLoss</td>
                    <td>$\lambda_1=2.0$</td>
                    <td>(B, N_det)</td>
                    <td>$\alpha=0.25, \gamma=2.0$</td>
                </tr>
                <tr>
                    <td>边界框损失</td>
                    <td>GIoULoss</td>
                    <td>$\lambda_2=5.0$</td>
                    <td>(B, N_det)</td>
                    <td>Generalized IoU</td>
                </tr>
                <tr>
                    <td>轨迹预测损失</td>
                    <td>L1Loss</td>
                    <td>$\lambda_3=1.0$</td>
                    <td>(B, 6, 2)</td>
                    <td>坐标级L1损失</td>
                </tr>
                <tr>
                    <td colspan="5" style="text-align:center"><strong>总损失</strong>: $L_{total} = \lambda_1 L_{cls} + \lambda_2 L_{box} + \lambda_3 L_{traj}$</td>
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
            <h3>数据流详细说明</h3>

            <h4>前向传播流程</h4>
            <ol>
                <li><strong>输入预处理</strong>
                    <ul>
                        <li>原始输入: 多相机RGB图像 <code>(B, T=4, C=6, H, W, 3)</code></li>
                        <li>Resize: 统一调整到 <code>(224, 224)</code> 分辨率</li>
                        <li>Normalize: 使用ImageNet统计量 <code>mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]</code></li>
                        <li>Reshape: 展平时间和相机维度 → <code>(B×T×C, 3, 224, 224)</code></li>
                    </ul>
                </li>

                <li><strong>Vision Encoding</strong>
                    <ul>
                        <li>Patch Embedding: <code>Conv2d(3, 768, kernel=14, stride=14)</code> → <code>(B×24, 196, 768)</code></li>
                        <li>Position Embedding: 添加可学习的位置嵌入</li>
                        <li>ViT Layers: 12层Transformer，每层包含:
                            <ul>
                                <li>Multi-Head Self-Attention (12 heads)</li>
                                <li>Layer Normalization</li>
                                <li>FFN (768 → 3072 → 768)</li>
                                <li>Residual Connection</li>
                            </ul>
                        </li>
                        <li>输出: <code>(B×24, 196, 768)</code> 视觉特征</li>
                    </ul>
                </li>

                <li><strong>Position Encoding</strong>
                    <ul>
                        <li>Spatial PE: 2D正弦位置编码，编码patch的空间位置</li>
                        <li>Temporal PE: 可学习嵌入，区分不同时间步 <code>Embedding(4, 768)</code></li>
                        <li>Camera PE: 可学习嵌入，区分不同相机 <code>Embedding(6, 768)</code></li>
                        <li>融合方式: 逐元素相加 <code>F = F + PE_spatial + PE_temporal + PE_camera</code></li>
                    </ul>
                </li>

                <li><strong>Multi-Modal Fusion</strong>
                    <ul>
                        <li>Reshape: <code>(B×24, 196, 768)</code> → <code>(B, 4704, 768)</code></li>
                        <li>Query Initialization: 可学习的query tokens <code>(B, Q=100, 768)</code></li>
                        <li>Transformer Decoder: 6层，每层包含:
                            <ul>
                                <li>Self-Attention on queries</li>
                                <li>Cross-Attention with visual tokens</li>
                                <li>FFN</li>
                            </ul>
                        </li>
                        <li>输出: <code>(B, 100, 768)</code> 融合后特征</li>
                    </ul>
                </li>

                <li><strong>Task-Specific Heads</strong>
                    <ul>
                        <li><strong>Detection Head</strong>:
                            <ul>
                                <li>MLP: <code>(B, 100, 768) → (B, 100, 384) → (B, 100, 10)</code></li>
                                <li>输出解释: 前6维为类别logits，后4维为归一化的边界框 <code>[cx, cy, w, h]</code></li>
                                <li>后处理: NMS with IoU threshold=0.5</li>
                            </ul>
                        </li>
                        <li><strong>Planning Head</strong>:
                            <ul>
                                <li>MLP: <code>(B, 100, 768) → (B, 100, 512) → (B, 100, 256) → (B, 100, 12)</code></li>
                                <li>Pooling: 对100个query取平均 → <code>(B, 12)</code></li>
                                <li>Reshape: <code>(B, 12)</code> → <code>(B, 6, 2)</code></li>
                                <li>输出解释: 6个未来时间步的 <code>(x, y)</code> 坐标，单位: 米</li>
                                <li>后处理: 坐标去归一化，恢复到实际尺度</li>
                            </ul>
                        </li>
                    </ul>
                </li>

                <li><strong>输出后处理</strong>
                    <ul>
                        <li>Detection: 应用置信度阈值(0.3) + NMS筛选</li>
                        <li>Planning: 坐标变换到车辆坐标系，应用物理约束检查</li>
                    </ul>
                </li>
            </ol>

            <h4>关键维度变换总结</h4>
            <pre style="background: #f4f4f4; padding: 15px; border-radius: 4px; overflow-x: auto;">
Input(B,T,C,H,W,3)
    ↓ Reshape
(B×T×C,3,H,W) = (B×24,3,224,224)
    ↓ PatchEmbed
(B×24,N,D) = (B×24,196,768)
    ↓ ViT(12 layers)
(B×24,196,768)
    ↓ +PE(spatial+temporal+camera)
(B×24,196,768)
    ↓ Reshape
(B,T×C×N,D) = (B,4704,768)
    ↓ TransformerDecoder(6 layers, Q=100)
(B,Q,D) = (B,100,768)
    ↓ ┌─ DetectionHead → (B,100,10) → (B,N_det,10)
      └─ PlanningHead → (B,100,12) → (B,6,2)
            </pre>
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
