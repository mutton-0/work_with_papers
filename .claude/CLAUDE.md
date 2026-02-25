# VLA与Encoder前沿进展追踪知识库

## 项目概述

本项目是一个自动化追踪和管理VLA (Vision-Language-Action)、Encoder架构及相关训练流程的前沿文献知识库。项目通过模块化的任务系统，实现论文的自动收集、下载、分析和可视化。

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
- 联网搜索VLA的官方论文（优先arXiv）
- 搜索最新的技术报告和改进版本
- 自动下载PDF到 `download_ref/` 目录
- 按论文发布时间和版本号命名

**步骤5: 深度分析论文**
使用 `task_1_vla/.claude/read/SKILL.md`:
- 提取模型架构（encoder类型、层数、维度）
- 分析多模态融合机制
- 总结训练数据和训练策略
- 记录性能指标和基准测试结果
- 生成 `analysis/after_read_paper.md`

**步骤6: 绘制架构图**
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

## Skills使用说明

### 1. download - 下载论文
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
1. **执行主流程**: 打开并执行 `run.md`，自动运行所有任务
2. **查看进展**: 检查各task目录下的README.md了解完成状态
3. **深入研究**: 进入具体VLA目录查看分析结果
4. **迭代更新**: 定期重新执行run.md获取最新进展

### 手动执行单个Task（可选）

**Task 1 - VLA追踪:**
1. 访问HuggingFace排行榜获取Top 5 VLA
2. 为每个VLA创建目录结构
3. 在VLA目录中使用 `/download` 下载论文
4. 使用 `/read` 生成阅读笔记
5. 使用 `/draw` 绘制架构图
6. 更新task_1_vla/README.md记录状态

**Task 2 - Encoder追踪:**
1. 识别目标encoder架构
2. 下载相关论文和代码
3. 进行对比分析
4. 更新task_2_encoder/README.md

**Task 3 - 训练流程追踪:**
1. 收集最新训练技术论文
2. 整理工程实践案例
3. 记录工具框架更新
4. 更新task_3_train_process/README.md

### 典型使用场景

**场景1: 首次使用**
```bash
1. 执行run.md初始化所有任务
2. 等待自动下载和分析完成
3. 查看生成的报告和分析结果
```

**场景2: 定期更新（推荐每周一次）**
```bash
1. 重新执行run.md
2. 对比新旧分析结果
3. 关注排名变化和新模型
4. 提交git commit记录更新
```

**场景3: 深入研究某个VLA**
```bash
1. 进入No{X}_{VLA_Name}目录
2. 阅读after_read_paper.md了解核心内容
3. 在浏览器中打开analyse.html查看架构图
4. 阅读原始PDF进行深入学习
```

## 任务执行原则

### 自动化优先
- **无需询问**: 能自动执行的操作不询问用户（下载、创建目录、重命名等）
- **批量处理**: 使用并行处理提高效率
- **定期更新**: 建议每周执行一次完整更新
- **状态跟踪**: 自动记录执行状态和进度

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
    - 使用并行处理提高效率
    - 缓存已下载的论文避免重复下载
    - 定期清理临时文件和缓存
