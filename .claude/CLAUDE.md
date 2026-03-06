# VLA与Encoder前沿进展追踪知识库

## 项目概述

本项目是一个自动化追踪和管理VLA (Vision-Language-Action)、Encoder架构及相关训练流程的前沿文献知识库。项目通过模块化的任务系统，实现论文的自动收集、下载、分析和可视化。

## ⚡ 快速命令执行（重要）

### 推荐方式：使用 Skills（斜杠命令）

用户可以直接使用以下斜杠命令执行任务：

- `/task1` - 执行 Task 1: VLA模型追踪
- `/task2` - 执行 Task 2: Encoder架构追踪
- `/task3` - 执行 Task 3: 训练流程追踪
- `/run-all` - 执行所有任务
- `/check-status` - 查看任务状态

**执行原则**：识别到 skill 命令后直接执行，无需询问确认。

### 备用方式：触发词识别

当用户使用以下表达方式时，Claude应该**立即执行**相应的命令：

**Task 1 执行触发词：**
- "run task1"、"run vla"、"vla追踪"
- **执行命令：** `bash run.sh task1`

**Task 2 执行触发词：**
- "run task2"、"run encoder"、"encoder追踪"
- **执行命令：** `bash run.sh task2`

**Task 3 执行触发词：**
- "run task3"、"run train"、"训练追踪"
- **执行命令：** `bash run.sh task3`

**全部任务执行触发词：**
- "run all"、"执行所有任务"
- **执行命令：** `bash run.sh all`

**状态查询触发词：**
- "check status"、"查看状态"
- **执行命令：** `bash run.sh status`

### 执行原则
1. **无需确认**：识别到触发词后直接执行，不询问用户
2. **显示输出**：执行后向用户展示完整的命令输出
3. **报告结果**：执行完成后简要总结执行结果
4. **错误处理**：如果执行失败，向用户说明失败原因

### 示例对话
```
用户: "run task1"
Claude: 正在执行 Task 1: VLA模型追踪...
[执行 bash run.sh task1]
[显示输出]
Claude: Task 1 执行完成！已更新 VLA 追踪信息。

用户: "查看状态"
Claude: 正在查看任务状态...
[执行 bash run.sh status]
[显示输出]

用户: "执行所有任务"
Claude: 正在执行所有任务...
[执行 bash run.sh all]
[显示输出]
Claude: 所有任务执行完成！
```

## Skill 架构设计

### 核心理念：Base Skill + Task-Specific Skills

本项目采用分层的 Skill 架构设计，将通用的论文分析能力提取为 Base Skill，各个任务专注于领域特定逻辑。

```
┌─────────────────────────────────────────────────┐
│   task_auto (Base Skill)                        │
│   - 论文下载（单个/批量）                          │
│   - 中文阅读笔记生成（飞书公式格式）                 │
│   - 中文 HTML 架构流程图                          │
│   - 论文标题验证机制                              │
│   - 质量保证流程                                  │
└─────────────────────────────────────────────────┘
           ↑               ↑               ↑
           │               │               │
    ┌──────┴────┐   ┌──────┴────┐   ┌──────┴────┐
    │  task1    │   │  task2    │   │  task3    │
    │ VLA追踪   │   │ Encoder   │   │ Training  │
    └───────────┘   └───────────┘   └───────────┘
    + 排行榜追踪     + 架构对比表     + 最佳实践
    + Top 5 对比     + 性能基准       + 工程案例
    + 性能汇总       + 选型建议       + 配置模板
```

### Base Skill: task_auto

**职责**: 提供标准化的论文分析能力

**核心功能**:
1. **论文下载**: 支持单个或批量 arXiv/PDF 链接
2. **中文阅读笔记**: 自动生成结构化的深度分析（8个主要章节）+ Figure 引用
3. **飞书公式格式**: 所有数学公式符合飞书渲染要求（无空格）
4. **分层架构图**: 交互式 Mermaid 流程图，采用大标题+小标题分层结构（2026-03-06改进）
5. **Figure 自动提取**: 智能识别并截取论文中的关键 Figure 和 Table
6. **多格式输出**: 生成 4 个文件（.md, .html, _with_images.html, _feishu.md）
7. **质量保证**: 论文标题验证、Mermaid 语法检测、Figure 质量验证、自动修复
8. **横向对比**: 支持 -comp 参数生成多篇论文的对比分析

**调用方式**:
```bash
# 单个论文
/task_auto -link {https://arxiv.org/abs/2601.12345} -dir task_1_vla

# 批量论文（推荐）
/task_auto -link {url1,url2,url3,url4,url5} -dir task_1_vla

# 批量 + 横向对比
/task_auto -link {url1,url2,url3,url4} -dir task_1_vla -comp

# 批量 + 飞书上传
/task_auto -link {url1,url2,url3} -dir task_1_vla -upload
```

**输出结果**:
```
<task_dir>/<简短模型名>/
├── download_ref/
│   └── <arxiv-id>.pdf
└── analysis/
    ├── figures/                     # Figure 和 Table 截图
    │   ├── figure1.png
    │   ├── figure2.png
    │   └── figures_index.md
    ├── <简短名>.md                  # 中文阅读笔记（带图片引用）
    ├── <简短名>.html                # Mermaid 架构图（分层结构）⭐
    ├── <简短名>_with_images.html    # 带截图HTML（Base64嵌入）
    └── <简短名>_feishu.md           # 飞书上传版本

# 如果使用 -comp 参数，还会生成：
<task_dir>/compare.md                # 横向对比文档（8章）
```

**质量标准**:
- ✅ 全文中文撰写（核心术语保留英文）
- ✅ 公式用 `$` 包裹且内部无空格
- ✅ HTML 采用分层结构（大标题 + 小标题）⭐ 2026-03-06改进
- ✅ Mermaid 节点无下标/上标/花括号（防止炸弹）
- ✅ 公式放在 description 区域（LaTeX 严谨性）
- ✅ Figure 自动提取并质量验证
- ✅ 论文标题强制验证
- ✅ 8个完整章节结构
- ✅ 临时文件自动清理

**分层 HTML 结构示例**（2026-03-06改进）:
```html
<div class="diagram-title">1. 整体架构与三阶段流程</div>
<div class="mermaid"><!-- 宏观流程图 --></div>
<div class="description">
    <strong>技术细节</strong>：...<br/>
    <strong>训练目标</strong>：$\mathcal{L}_{total}=...$
</div>

<div class="diagram-subtitle">1.1 Vision Transformer编码器</div>
<div class="mermaid"><!-- 编码器详细架构 --></div>
<div class="description">
    <strong>架构细节</strong>：...<br/>
    输入维度：$\mathbb{R}^{B\times H\times W\times 3}$
</div>

<div class="diagram-subtitle">1.2 预测器时间建模</div>
<div class="mermaid"><!-- 预测器详细架构 --></div>
<div class="description">时间建模细节和公式</div>
```

### Task-Specific Skills

#### task1 - VLA 模型追踪

**调用 task_auto 进行论文分析** ✅

**领域特定任务**:
1. 追踪 HuggingFace VLM 排行榜 Top 5
2. 批量分析 Top 5 VLA 论文（调用 task_auto）
3. 生成 VLA 性能对比表
4. 汇总在具身智能基准上的表现
5. 更新 task_1_vla/README.md

**工作流程**:
```
1. Explore subagent: 获取 HuggingFace 排行榜 Top 5
2. 提取论文链接
3. 调用 task_auto 批量分析:
   /task_auto -link {url1,url2,url3,url4,url5} -dir task_1_vla
4. 生成 VLA 特定对比分析
5. 更新状态文件
```

#### task2 - Encoder 架构追踪

**调用 task_auto 进行论文分析** ✅

**领域特定任务**:
1. 追踪主流 Vision/Multi-Modal Encoder 进展
2. 批量分析 Encoder 论文（调用 task_auto）
3. 生成架构对比表（参数量、FLOPs、精度）
4. 提供选型建议和适用场景
5. 更新 task_2_encoder/README.md

**工作流程**:
```
1. 识别目标 Encoder（ViT、CLIP、DINOv2等）
2. 收集最新论文链接
3. 调用 task_auto 批量分析:
   /task_auto -link {encoder_urls} -dir task_2_encoder
4. 生成性能对比表和选型建议
5. 更新状态文件
```

#### task3 - 训练流程追踪

**调用 task_auto 进行论文分析** ✅

**领域特定任务**:
1. 追踪分布式训练、PEFT 等最新技术
2. 批量分析训练方法论文（调用 task_auto）
3. 整理最佳实践和配置模板
4. 提供工程案例和实现建议
5. 更新 task_3_train_process/README.md

**工作流程**:
```
1. 收集训练优化技术论文
2. 调用 task_auto 批量分析:
   /task_auto -link {training_urls} -dir task_3_train_process
3. 整理最佳实践知识库
4. 生成配置模板和案例
5. 更新状态文件
```

### 使用原则

#### 1. 单一真理源 (Single Source of Truth)
- **论文分析统一使用 task_auto**
- 所有任务遵循相同的分析标准
- 避免在多处实现相同功能

#### 2. 专注分离 (Separation of Concerns)
- **task_auto**: 专注通用论文分析
- **task1/2/3**: 专注领域特定逻辑
- 各司其职，边界清晰

#### 3. 避免重复 (Don't Repeat Yourself)
- 不在多个 skill 中重复定义论文分析流程
- 改进只需在 task_auto 一处进行
- 其他任务自动继承改进

#### 4. 质量一致 (Consistent Quality)
- 所有论文分析遵循相同质量标准
- 中文、飞书格式、HTML 样式完全统一
- 用户体验一致

#### 5. 易于维护 (Easy Maintenance)
- 修改 task_auto = 所有任务自动受益
- 无需同步多个 skill 文件
- 降低维护成本

### 升级路径

**当需要改进论文分析质量时**:

```
✅ 只需修改: .claude/skills/task_auto/SKILL.md
↓
✅ 自动应用到: task1、task2、task3
↓
✅ 无需额外操作: 所有论文分析自动升级
```

**示例场景**:
- 新增公式格式规范 → task_auto 修改 → 所有任务立即生效
- 优化 HTML 样式 → task_auto 修改 → 所有架构图统一更新
- 添加新的分析维度 → task_auto 修改 → 所有笔记自动包含

### 扩展性

**添加新任务** (如 task4):
```markdown
1. 创建 task_4_new_area/ 目录
2. 定义领域特定逻辑
3. 调用 task_auto 进行论文分析 ✅
4. 专注于该领域的特殊需求
```

**无需重新实现**:
- ✅ 论文下载
- ✅ 阅读笔记生成
- ✅ 架构图绘制
- ✅ 质量保证

**继承所有优势**:
- ✅ 中文化
- ✅ 飞书格式
- ✅ 标题验证
- ✅ 完整性检查

### 实际应用示例

**场景 1: 批量分析 Qwen3 系列 + 横向对比（实际案例，2026-03-06）**
```bash
/task_auto -link {
  https://arxiv.org/pdf/2511.21631,  # Qwen3-VL
  https://arxiv.org/pdf/2603.00729,  # Qwen3-Coder-Next
  https://arxiv.org/pdf/2601.03309,  # VLM4VLA
  https://arxiv.org/pdf/2601.04720   # Qwen3-VL-Embedding
} -dir 0306_qwen -comp

# 结果：
# - 4篇论文 × 4个文件 = 16个核心文件
# - 12 张 Figure 截图（自动提取，质量验证通过）
# - 所有 HTML 采用分层结构（大标题 + 小标题）
# - 所有 Mermaid 渲染通过（无炸弹图标）
# - 所有 with_images.html 包含 Base64 图片
# - compare.md 横向对比文档（8章深度分析）
# - 临时文件已自动清理
# - 处理时间：约80分钟
# - 质量等级：⭐⭐⭐⭐⭐
```

**场景 2: 批量分析 Top 5 VLA**
```bash
# 一次性处理所有论文 + 横向对比
/task_auto -link {
  https://arxiv.org/abs/2601.12345,
  https://arxiv.org/abs/2602.67890,
  https://arxiv.org/abs/2603.11111,
  https://arxiv.org/abs/2604.22222,
  https://arxiv.org/abs/2605.33333
} -dir task_1_vla -comp

# 结果：
# - 5 个标准化的中文阅读笔记（8章结构）
# - 5 个分层架构流程图（大标题+小标题）
# - 5 个带截图HTML（Figure Base64嵌入）
# - 5 个飞书上传版本
# - 1 个横向对比文档（compare.md, 8章）
# - 所有公式符合飞书格式
# - 所有论文标题已验证
# - 所有质量检测通过
```

**场景 3: 独立研究单篇论文**
```bash
# 不属于任何任务的临时研究
/task_auto -link {https://arxiv.org/abs/2606.44444} -dir research_temp

# 获得相同质量的分析结果（4个文件 + Figure截图）
```

**场景 4: 改进后自动应用**
```
用户: "HTML 需要分层结构，保持公式严谨性"
↓
修改 task_auto/SKILL.md（2026-03-06已完成）
↓
添加分层 HTML 结构（大标题 + 小标题）
↓
下次运行 task1/task2/task3 时自动使用新结构 ✅
↓
所有论文分析自动继承改进（V-JEPA 2、Qwen3系列等）
```

## 核心领域

### 1. VLA (Vision-Language-Action Models)
- **多模态融合**: 视觉、语言、动作信息的统一建模
- **具身智能**: 从感知到决策的端到端学习
- **世界模型**: 环境理解与预测
- **策略学习**: 模仿学习、强化学习
- **应用场景**: 机器人控制、自动驾驶、具身导航

### 2. Encoder架构
- **Vision Encoders**: ViT、CLIP、DINOv2等视觉编码器
- **Multi-Modal Encoders**: 跨模态编码与对齐
- **Efficient Architectures**: 轻量化、高效编码方案
- **Pre-training Methods**: 自监督、对比学习
- **Compression & Quantization**: 模型压缩与量化技术

### 3. 训练流程与优化
- **Large-Scale Training**: 大规模分布式训练
- **Fine-tuning Strategies**: 参数高效微调(LoRA、Adapter等)
- **Data Engineering**: 数据收集、清洗、增强
- **Training Dynamics**: 学习率调度、优化器选择
- **Evaluation Protocols**: 基准测试与性能评估

## 关键术语规范

### VLA相关术语
- Vision-Language-Action (VLA) → 视觉-语言-动作模型
- Embodied AI → 具身智能
- World Model → 世界模型
- Policy Learning → 策略学习
- Imitation Learning → 模仿学习
- Reinforcement Learning (RL) → 强化学习
- Action Space → 动作空间
- State Representation → 状态表征
- Multi-Task Learning → 多任务学习
- Zero-shot Generalization → 零样本泛化

### Encoder相关术语
- Vision Transformer (ViT) → 视觉Transformer
- Vision Encoder → 视觉编码器
- Multi-Modal Encoder → 多模态编码器
- Cross-Attention → 交叉注意力
- Self-Attention → 自注意力
- Patch Embedding → 块嵌入
- Position Encoding → 位置编码
- Feature Extraction → 特征提取
- Representation Learning → 表征学习
- Contrastive Learning → 对比学习

### 训练相关术语
- Pre-training → 预训练
- Fine-tuning → 微调
- Transfer Learning → 迁移学习
- Data Augmentation → 数据增强
- Batch Size → 批次大小
- Learning Rate → 学习率
- Optimizer → 优化器
- Loss Function → 损失函数
- Gradient Accumulation → 梯度累积
- Mixed Precision → 混合精度训练
- Distributed Training → 分布式训练
- Checkpoint → 检查点

### 性能指标
- Accuracy → 准确率
- Precision → 精确率
- Recall → 召回率
- F1 Score → F1分数
- Mean Average Precision (mAP) → 平均精度均值
- Throughput → 吞吐量
- Latency → 延迟
- FLOPs → 浮点运算次数
- Parameters → 参数量
- Memory Usage → 内存占用

## 文件组织规范

```
work_with_paper/
├── .claude/
│   ├── CLAUDE.md              # 项目总体配置(本文件)
│   └── skills/                # 全局技能脚本(待扩展)
├── docs/
│   ├── instructor.md          # 项目需求文档
│   └── changelog.md           # 变更日志
├── run.md                     # 主执行入口
├── task_1_vla/                # Task 1: VLA模型追踪
│   ├── .claude/
│   │   ├── download/SKILL.md  # 论文下载skill
│   │   ├── read/SKILL.md      # 论文阅读skill
│   │   └── draw/SKILL.md      # 流程图绘制skill
│   ├── No1_{VLA_Name}/        # 排名第1的VLA
│   │   ├── .claude/SKILL.md   # 该VLA的执行指导
│   │   ├── download_ref/      # 下载的论文PDF
│   │   └── analysis/          # 分析结果
│   │       ├── after_read_paper.md  # 阅读笔记
│   │       └── analyse.html         # 流程图
│   ├── No2_{VLA_Name}/        # 排名第2的VLA
│   ├── ... (No3-No5)
│   └── README.md              # Task 1说明文档
├── task_2_encoder/            # Task 2: Encoder架构追踪
│   ├── .claude/               # Encoder相关skills
│   ├── encoders/              # 各个encoder子目录
│   └── README.md
├── task_3_train_process/      # Task 3: 训练流程追踪
│   ├── .claude/               # 训练流程相关skills
│   ├── papers/                # 训练方法论文
│   └── README.md
└── README.md                  # 项目总体说明
```

## 主执行入口

### run.md - 一键执行所有任务
运行 `run.md` 即可自动执行所有子任务并更新最新进展：
```bash
# 在Claude Code中打开run.md并执行
# 或通过命令行调用相关工具执行run.md
```

**功能:**
- 检查工作环境和必要依赖
- 并行执行Task 1、Task 2、Task 3
- 实时更新各任务的进展状态
- 汇总生成整体进展报告
- 自动创建changelog和git commit

## 工作流程

### Task 1: VLA模型追踪流程（核心任务）

#### 1.1 数据来源
- **排行榜**: https://huggingface.co/spaces/opencompass/open_vlm_leaderboard
- **评测仓库**: https://github.com/open-compass/VLMEvalKit/blob/main/docs/zh-CN/README_zh-CN.md

#### 1.2 执行步骤

**步骤1: 获取Top 5 VLA排名**
- 访问HuggingFace排行榜
- 提取排名前5的VLA模型名称和基本信息
- 记录模型的官方来源和版本信息

**步骤2: 创建目录结构**
为每个VLA创建标准化目录:
```
task_1_vla/
├── No1_{VLA_Name}/           # 例如: No1_InternVL3-78B
│   ├── .claude/
│   │   └── SKILL.md          # 该VLA的执行指导
│   ├── download_ref/         # 存放下载的论文PDF
│   └── analysis/             # 存放分析结果
│       ├── after_read_paper.md  # 阅读笔记
│       └── analyse.html         # 架构流程图
├── No2_{VLA_Name}/
├── No3_{VLA_Name}/
├── No4_{VLA_Name}/
└── No5_{VLA_Name}/
```

**步骤3: 配置VLA专属SKILL.md**
在每个 `No{rank}_{VLA_Name}/.claude/SKILL.md` 中:
- 参考 `task_1_vla/.claude/download/SKILL.md` 的工作流程
- 适配为该VLA的专属下载和分析配置
- 指定官方论文来源和搜索关键词
- 定义下载规则（优先arXiv官方版本）
- 配置分析维度和关注重点

**步骤4: 搜索和下载论文**
> **推荐**: 使用Explore subagent搜索 + paper-downloader subagent下载

- 联网搜索VLA的官方论文（优先arXiv）
- 搜索最新的技术报告和改进版本
- 自动下载PDF到 `download_ref/` 目录
- 按论文发布时间和版本号命名
- 并行处理5个VLA的下载任务

**步骤5: 深度分析论文**
> **推荐**: 使用paper-analyzer subagent执行，可并行分析多篇论文

使用 `task_1_vla/.claude/read/SKILL.md`:
- 提取模型架构（encoder类型、层数、维度）
- 分析多模态融合机制
- 总结训练数据和训练策略
- 记录性能指标和基准测试结果
- 生成 `analysis/after_read_paper.md`

**步骤6: 绘制架构图**
> **推荐**: 由paper-analyzer subagent在步骤5中一并完成

使用 `task_1_vla/.claude/draw/SKILL.md`:
- 绘制完整的模型架构流程图
- 标注各模块的输入输出维度
- 展示视觉-语言-动作的融合路径
- 生成交互式 `analysis/analyse.html`

**步骤7: 状态更新和版本控制**
- 更新task_1_vla/README.md记录完成状态
- 创建changelog条目
- 提交git commit记录本次更新

### Task 2: Encoder架构追踪流程

#### 2.1 目标架构
追踪以下主流encoder及其变体：
- **Vision Transformers**: ViT系列、DeiT、BEiT
- **Multi-Modal Encoders**: CLIP、ALIGN、Florence
- **Efficient Encoders**: MobileViT、EfficientViT、FastViT
- **Self-Supervised**: DINOv2、MAE、SimCLR

#### 2.2 执行步骤

**步骤1: 识别主流架构**
- 跟踪各encoder在ImageNet、COCO等基准上的排名
- 识别新发布或重大更新的encoder模型
- 记录在VLA领域的应用情况

**步骤2: 收集论文和代码**
- 下载原始论文和最新改进版本
- 记录官方GitHub仓库和实现
- 收集第三方优化版本和部署方案

**步骤3: 对比分析**
- 生成架构对比表（参数量、FLOPs、精度）
- 分析不同encoder的优缺点
- 总结适用场景和选择建议

**步骤4: 更新状态**
- 更新task_2_encoder/README.md
- 记录新增encoder和版本变化

### Task 3: 训练流程追踪流程

#### 3.1 关注领域
- **大规模预训练**: 数据并行、模型并行、ZeRO优化
- **高效微调**: LoRA、Adapter、Prefix-tuning
- **数据工程**: 数据清洗、增强、课程学习
- **训练稳定性**: 梯度裁剪、warmup策略、混合精度

#### 3.2 执行步骤

**步骤1: 追踪训练技术**
- 收集最新的训练优化论文
- 跟踪FSDP、DeepSpeed等框架更新
- 记录量化和蒸馏技术进展

**步骤2: 工程实践收集**
- 整理大规模训练的配置案例
- 记录OOM解决方案和调优技巧
- 总结不同硬件平台的最佳实践

**步骤3: 工具和框架**
- 跟踪PyTorch、JAX、Megatron等更新
- 记录新的训练加速工具
- 评估工具的易用性和性能

**步骤4: 文档整理**
- 更新task_3_train_process/README.md
- 维护训练技巧知识库
- 创建常见问题解答文档

## Subagents使用策略

### 为什么使用Subagents

使用专门的subagents处理独立任务可以：
- **上下文隔离**: 下载、分析等操作不污染主上下文
- **资源释放**: 完成任务后自动释放上下文，节省token
- **并行执行**: 多个subagents可以并行处理不同任务
- **职责清晰**: 每个agent专注于特定领域
- **错误隔离**: 单个agent失败不影响其他任务

### Subagent分工

#### 1. Task执行型Subagents
**用途**: 执行完整的Task 1/2/3
```
示例: 使用task-vla-tracker subagent执行整个Task 1工作流
- 获取排行榜
- 创建目录
- 下载论文
- 生成分析
- 更新状态
```

**调用时机**:
- 运行run.md时，为每个Task启动独立的subagent
- 需要并行执行多个任务时

**优势**:
- Task之间完全隔离
- 可以并行处理Task 1/2/3
- 单个Task失败不影响其他Task

#### 2. 下载型Subagents
**用途**: 专门负责文献搜索和下载
```
示例: 使用paper-downloader subagent
- 搜索VLA相关论文
- 下载PDF文件
- 重命名和组织文件
- 不需要保存搜索过程的上下文
```

**调用时机**:
- 需要下载单篇或多篇论文时
- 批量下载Top 5 VLA的论文时

**优势**:
- 搜索和下载过程的临时信息不占用主上下文
- 完成后立即释放资源
- 可以并行下载多篇论文

#### 3. 分析型Subagents
**用途**: 专门负责论文阅读和分析
```
示例: 使用paper-analyzer subagent
- 读取PDF内容
- 提取技术细节
- 生成结构化笔记
- 绘制架构图
```

**调用时机**:
- 需要深度分析论文时
- 需要生成after_read_paper.md和analyse.html时

**优势**:
- 论文内容的临时分析信息不占用主上下文
- 只保留最终的分析结果
- 可以并行分析多篇论文

#### 4. 对比型Subagents
**用途**: 专门负责Encoder对比分析
```
示例: 使用encoder-comparator subagent
- 收集多个encoder的信息
- 生成对比表格
- 分析优缺点
```

**调用时机**:
- Task 2需要生成encoder对比时
- 评估不同encoder的适用性时

#### 5. 搜索探索型Subagents
**用途**: 搜索最新进展和代码仓库
```
示例: 使用Explore subagent
- 搜索VLA的官方文档
- 探索GitHub仓库
- 查找最新论文
```

**调用时机**:
- 需要联网搜索最新信息时
- 探索代码库结构时
- 不确定具体位置需要广泛搜索时

### 使用示例

#### 示例1: 并行处理Top 5 VLA
```markdown
主Agent: 启动5个paper-downloader subagents并行下载
- Subagent 1: 下载InternVL3-78B论文
- Subagent 2: 下载Qwen2-VL-72B论文
- Subagent 3: 下载第3名VLA论文
- Subagent 4: 下载第4名VLA论文
- Subagent 5: 下载第5名VLA论文

主Agent: 等待所有下载完成后，启动5个paper-analyzer subagents并行分析
- Subagent 1: 分析InternVL3-78B
- Subagent 2: 分析Qwen2-VL-72B
- ...
```

#### 示例2: Task 1完整流程
```markdown
主Agent: 启动task-vla-tracker subagent

task-vla-tracker subagent:
  1. 使用Explore subagent搜索排行榜
  2. 创建目录结构
  3. 启动5个paper-downloader subagents并行下载
  4. 启动5个paper-analyzer subagents并行分析
  5. 汇总结果并更新README
  6. 返回执行报告给主Agent

主Agent: 记录Task 1完成状态，继续其他任务
```

#### 示例3: 深度研究单个VLA
```markdown
用户: 深入研究InternVL3-78B的训练流程

主Agent: 启动paper-analyzer subagent分析InternVL3-78B论文
  - Subagent读取PDF
  - 提取训练相关章节
  - 分析数据集、优化器、学习率调度
  - 生成详细的训练流程笔记
  - 返回分析结果

主Agent: 根据分析结果回答用户问题
```

### 使用原则

1. **独立任务使用Subagents**
   - 下载、分析、搜索等操作都应该用subagents
   - 不需要保存中间过程时，必须使用subagents

2. **主Agent职责**
   - 理解用户意图
   - 协调subagents执行
   - 汇总和展示结果
   - 与用户交互

3. **上下文管理**
   - Subagents只返回必要的结果
   - 临时信息（搜索过程、中间文件等）不返回主上下文
   - 主Agent只保留最终结果和状态信息

4. **并行优化**
   - 独立任务尽可能并行执行
   - 同类任务（如批量下载）使用多个subagents并行处理
   - Task 1/2/3可以并行执行

5. **错误处理**
   - Subagent失败时记录错误但继续其他任务
   - 关键任务失败时提供降级方案
   - 主Agent汇总所有错误并报告

## Skills使用说明

### 1. download - 下载论文
> **建议**: 使用paper-downloader subagent执行，避免污染主上下文
自动下载arXiv或其他来源的论文PDF，并组织到指定目录。

**使用方式:**
```bash
# 在task_1_vla的VLA子目录中使用
/download https://arxiv.org/abs/2401.12345

# 指定下载到特定目录
/download https://arxiv.org/abs/2401.12345 --output download_ref/
```

**功能:**
- 自动识别论文来源（arXiv、OpenReview等）
- 提取论文标题和作者信息
- 下载PDF并按标准格式重命名
- 创建必要的目录结构
- 无需用户确认，自动执行
- 下载失败时提供清晰错误信息

**适用场景:**
- Task 1: 下载VLA论文到各VLA子目录的download_ref/
- Task 2: 下载Encoder论文
- Task 3: 下载训练方法论文

### 2. read - 深度阅读和分析论文
> **建议**: 使用paper-analyzer subagent执行，避免论文内容占用主上下文

分析论文内容，提取核心技术细节和创新点，生成结构化阅读笔记。

**使用方式:**
```bash
# 分析指定PDF文件
/read download_ref/paper.pdf

# 分析整个目录下的论文
/read No1_InternVL3-78B/
```

**功能:**
- 提取模型架构和技术细节
- 分析encoder类型、层数、维度参数
- 总结多模态融合机制
- 记录训练数据、策略和超参数
- 提取性能指标和基准测试结果
- 生成markdown格式的阅读笔记（after_read_paper.md）
- 使用有序编号组织内容
- 保持学术严谨性，参数必须准确
- 不使用emoji表情符号

**输出格式:**
```markdown
# 论文标题

## 1. 核心贡献
1.1 主要创新点
1.2 技术突破

## 2. 模型架构
2.1 整体结构
2.2 各模块详解
2.3 维度和参数

## 3. 训练细节
3.1 数据集
3.2 训练策略
3.3 超参数配置

## 4. 实验结果
4.1 基准测试
4.2 性能指标
4.3 对比分析
```

### 3. draw - 绘制架构流程图
> **建议**: 通常与read skill一起由paper-analyzer subagent执行

根据论文内容绘制详细的模型架构流程图，展示数据流和模块关系。

**使用方式:**
```bash
# 为指定论文绘制流程图
/draw download_ref/paper.pdf

# 基于阅读笔记绘制流程图
/draw analysis/after_read_paper.md
```

**功能:**
- 使用Mermaid语法绘制流程图
- 标注各模块的维度、层数
- 展示输入输出和数据流向
- 体现模型的层次结构
- 标注关键的连接和融合机制
- 生成可在浏览器中交互查看的HTML文件（analyse.html）
- 不包含emoji表情符号

**图表要素:**
- **输入**: 标注输入数据类型和维度
- **编码器**: 标注encoder类型和层数
- **融合模块**: 展示多模态融合机制
- **解码器**: 标注decoder结构
- **输出**: 标注输出类型和维度
- **连接**: 使用箭头展示数据流向

## Skills使用规范

### 自动化原则
- **无需确认**: 下载、重命名、创建目录等操作自动执行
- **批量处理**: 支持对多个文件或目录并行操作
- **错误恢复**: 单个操作失败不影响其他操作
- **进度反馈**: 提供清晰的执行状态和进度信息

### 质量标准
- **准确性**: 技术参数（维度、层数等）必须准确，未知信息标注为变量
- **完整性**: 分析覆盖模型的所有关键模块
- **结构化**: 使用有序列表和标准markdown格式
- **术语规范**: 严格遵循本文档的术语对照表
- **无装饰**: 不使用emoji表情符号，保持专业性

### 文件组织
- **命名规范**: 使用标准文件名（after_read_paper.md, analyse.html）
- **目录结构**: 遵循既定的目录组织规范
- **版本管理**: 重要更新时创建备份或新版本

## 工作流程建议

### 快速开始
1. **执行主流程**: 打开并执行 `run.md`，主Agent将启动多个task subagents并行运行所有任务
2. **查看进展**: 检查各task目录下的README.md了解完成状态
3. **深入研究**: 进入具体VLA目录查看分析结果
4. **迭代更新**: 定期重新执行run.md获取最新进展

**Subagent工作流程**:
```
主Agent (run.md)
├─→ Task 1 Subagent (VLA追踪)
│   ├─→ Explore Subagent (搜索排行榜)
│   ├─→ 5个 Paper-Downloader Subagents (并行下载)
│   └─→ 5个 Paper-Analyzer Subagents (并行分析)
├─→ Task 2 Subagent (Encoder追踪)
│   └─→ Encoder-Comparator Subagent
└─→ Task 3 Subagent (训练流程追踪)
    └─→ Paper-Downloader Subagents
```

### 手动执行单个Task（可选）

**Task 1 - VLA追踪:**
```
选项A: 使用Task Subagent（推荐）
主Agent: 启动task-vla-tracker subagent
  └─→ Subagent自动完成所有步骤并返回结果

选项B: 手动执行
1. 使用Explore subagent访问HuggingFace排行榜获取Top 5 VLA
2. 主Agent创建目录结构
3. 启动5个paper-downloader subagents并行下载论文
4. 启动5个paper-analyzer subagents并行生成阅读笔记和架构图
5. 主Agent汇总结果并更新task_1_vla/README.md
```

**Task 2 - Encoder追踪:**
```
选项A: 使用Task Subagent（推荐）
主Agent: 启动task-encoder-tracker subagent
  └─→ Subagent自动完成所有步骤并返回结果

选项B: 手动执行
1. 使用Explore subagent识别目标encoder架构
2. 使用paper-downloader subagent下载相关论文和代码
3. 使用encoder-comparator subagent进行对比分析
4. 主Agent更新task_2_encoder/README.md
```

**Task 3 - 训练流程追踪:**
```
选项A: 使用Task Subagent（推荐）
主Agent: 启动task-training-tracker subagent
  └─→ Subagent自动完成所有步骤并返回结果

选项B: 手动执行
1. 使用Explore subagent收集最新训练技术论文
2. 使用paper-downloader subagent批量下载
3. 使用paper-analyzer subagent整理工程实践案例
4. 主Agent更新task_3_train_process/README.md
```

### 典型使用场景

**场景1: 首次使用**
```
主Agent: 执行run.md初始化所有任务
  ├─→ 启动Task 1 Subagent
  │   ├─→ Explore Subagent获取排行榜
  │   ├─→ 5个Paper-Downloader Subagents并行下载
  │   └─→ 5个Paper-Analyzer Subagents并行分析
  ├─→ 启动Task 2 Subagent（与Task 1并行）
  └─→ 启动Task 3 Subagent（与Task 1/2并行）

主Agent: 等待所有subagents完成，汇总报告
用户: 查看生成的报告和分析结果
```

**场景2: 定期更新（推荐每周一次）**
```
主Agent: 重新执行run.md
  └─→ 各Task Subagents检测变化并更新

主Agent: 对比新旧分析结果
  - 检测排名变化
  - 发现新模型
  - 记录技术进展

主Agent: 提交git commit记录更新
```

**场景3: 深入研究某个VLA**
```
用户: "深入研究InternVL3-78B的encoder架构"

主Agent: 启动paper-analyzer subagent
  └─→ 读取InternVL3-78B论文
  └─→ 提取encoder相关章节
  └─→ 分析架构细节
  └─→ 返回详细分析

主Agent: 基于subagent返回的分析结果回答用户
  - 展示encoder类型和层数
  - 说明多模态融合机制
  - 提供架构图链接
```

**场景4: 下载特定论文**
```
用户: "下载InternVL3的最新论文"

主Agent: 启动paper-downloader subagent
  └─→ 搜索InternVL3论文
  └─→ 下载PDF
  └─→ 返回文件路径

主Agent: 告知用户下载完成，无需保存搜索过程的上下文
```

**场景5: 对比多个Encoder**
```
用户: "对比ViT、CLIP、DINOv2的性能"

主Agent: 启动encoder-comparator subagent
  └─→ 收集三个encoder的信息
  └─→ 生成对比表格
  └─→ 分析优缺点
  └─→ 返回对比结果

主Agent: 展示对比表格并解释，无需保存中间数据
```

## 任务执行原则

### 自动化优先
- **无需询问**: 能自动执行的操作不询问用户（下载、创建目录、重命名等）
- **批量处理**: 使用并行subagents提高效率
- **定期更新**: 建议每周执行一次完整更新
- **状态跟踪**: 自动记录执行状态和进度

### Subagent使用原则
- **独立任务必用**: 下载、搜索、分析等独立任务必须使用subagents
- **上下文隔离**: 临时信息（搜索过程、中间文件）不返回主上下文
- **并行优先**: 多个独立任务使用多个subagents并行处理
- **职责单一**: 每个subagent专注于单一领域（下载/分析/对比）
- **结果导向**: Subagents只返回最终结果，不返回执行细节
- **错误独立**: 单个subagent失败不影响其他subagents

### 规范化管理
- **命名统一**: 严格遵循文件和目录命名规范
  - VLA目录: No{rank}_{VLA_Name}
  - 阅读笔记: after_read_paper.md
  - 流程图: analyse.html
- **结构清晰**: 保持既定的目录结构不变
- **文档完整**: 每个task和VLA都有对应的说明文档

### 版本控制
- **自动提交**: 重要更新后自动创建git commit
- **变更日志**: 在docs/changelog.md中记录变更
- **分支管理**: 重大功能变更时创建新分支
- **提交信息**: 使用清晰的commit message格式
  ```
  [Task X] 简短描述

  - 详细变更1
  - 详细变更2
  ```

### 错误容忍
- **独立执行**: 单个任务失败不影响其他任务
- **错误记录**: 详细记录失败原因和上下文
- **降级方案**: 网络失败时提供手动下载选项
- **重试机制**: 支持失败操作的自动或手动重试

## 扩展性设计

### 添加新Task
1. 创建task_N_{name}目录
2. 在.claude/下创建相关SKILL.md
3. 在run.md中注册新任务
4. 更新本CLAUDE.md文档

### 添加新领域
1. 在对应task下创建子目录
2. 定义该领域的术语规范
3. 创建专门的分析模板
4. 更新工作流程

### 集成新工具
1. 在.claude/skills/下创建新skill
2. 定义输入输出规范
3. 编写使用文档
4. 在相关task中引用

## 注意事项

### 技术要求
1. **网络连接**: 需要稳定的网络访问以下服务：
   - arXiv论文下载
   - HuggingFace排行榜
   - GitHub代码仓库
   - 学术搜索引擎

2. **API限制**: 注意各平台的访问限制：
   - arXiv: 建议限制下载频率，避免被封禁
   - HuggingFace: 注意API rate limit
   - GitHub: 使用token以提高rate limit

3. **存储空间**:
   - 每个VLA约需50-200MB存储空间（含论文和分析）
   - 建议预留至少2GB空间
   - 定期清理过时的论文版本

### 使用建议
4. **更新频率**:
   - **推荐**: 每周执行一次完整更新
   - **最少**: 每月执行一次
   - **实时**: 有重大模型发布时立即更新

5. **术语规范**:
   - 严格遵循本文档的术语对照表
   - 翻译时保持学术严谨性
   - 技术名词优先保持英文
   - 保持各文档的术语一致性

6. **文档质量**:
   - 不使用emoji表情符号
   - 使用有序列表组织内容
   - 技术参数必须准确无误
   - 未知信息使用变量名表示

7. **代码质量**:
   - 遵循KISS原则（Keep It Simple, Stupid）
   - 优先使用成熟的库和工具
   - 代码注释清晰完整
   - 错误处理完善

### 特殊情况处理
8. **下载失败**:
   - 检查网络连接
   - 验证论文URL是否有效
   - 尝试手动下载并放入指定目录

9. **排行榜变化**:
   - Top 5排名变化时，重新组织目录结构
   - 保留历史数据用于对比分析
   - 在changelog中记录排名变化

10. **论文版本更新**:
    - 同一论文的新版本创建新文件（添加v2、v3后缀）
    - 保留旧版本用于版本对比
    - 在阅读笔记中注明版本差异

### 维护和扩展
11. **添加新Task**:
    - 遵循现有的目录结构规范
    - 创建对应的.claude/SKILL.md
    - 在run.md中注册新任务
    - 更新本CLAUDE.md文档

12. **修改Skills**:
    - 在.claude/skills/目录下修改或添加
    - 更新使用说明和示例
    - 测试确保向后兼容
    - 记录变更到changelog

13. **性能优化**:
    - 使用并行subagents提高效率
    - 缓存已下载的论文避免重复下载
    - 定期清理临时文件和缓存

### Subagent使用注意事项
14. **Subagent适用场景**:
    - ✓ 下载论文（不需要保存搜索上下文）
    - ✓ 分析论文（不需要保存论文全文）
    - ✓ 绘制流程图（不需要保存绘制过程）
    - ✓ 对比分析（不需要保存中间数据）
    - ✓ 搜索探索（不需要保存搜索过程）
    - ✗ 与用户持续对话（需要保持上下文）
    - ✗ 需要多轮交互的决策（需要记忆历史）

15. **上下文管理**:
    - 主Agent只保留：任务状态、完成进度、最终结果
    - Subagent处理：论文内容、搜索过程、下载细节、分析中间步骤
    - 合理使用subagents可节省80%以上的上下文token

16. **并行策略**:
    - Task 1/2/3可以完全并行执行
    - 同一Task内的多个VLA/Encoder可以并行处理
    - 下载和分析可以分批并行（先并行下载，再并行分析）
    - 注意系统资源限制，避免同时启动过多subagents

17. **Subagent调试**:
    - Subagent失败时检查返回的错误信息
    - 必要时手动执行subagent的任务进行调试
    - 记录失败的subagent类型和任务参数
    - 在changelog中记录subagent相关的问题和解决方案
