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

## 工作流程

### 主工作流 (run.md)
1. **初始化**: 检查环境和依赖
2. **并行执行任务**:
   - Task 1: VLA模型追踪
   - Task 2: Encoder架构追踪
   - Task 3: 训练流程追踪
3. **汇总进展**: 收集各任务的最新状态
4. **生成报告**: 输出markdown格式的进展报告

### Task 1: VLA模型追踪流程
1. **获取排行榜**: 从HuggingFace获取Top 5 VLA排名
2. **创建目录结构**: 为每个VLA创建No{rank}_{name}目录
3. **搜索论文**: 联网搜索VLA的官方论文和最新进展
4. **下载论文**: 使用download skill下载PDF到download_ref/
5. **分析论文**:
   - 使用read skill生成阅读笔记(after_read_paper.md)
   - 使用draw skill生成架构图(analyse.html)
6. **更新状态**: 记录完成情况和发现

### Task 2: Encoder架构追踪流程
1. **识别主流架构**: 跟踪ViT、CLIP、DINOv2等主流encoder
2. **收集论文**: 下载原始论文和改进版本
3. **对比分析**: 生成架构对比和性能分析
4. **代码仓库**: 记录官方实现和优秀第三方实现

### Task 3: 训练流程追踪流程
1. **训练技术**: 追踪最新的训练优化技术
2. **工程实践**: 收集大规模训练的工程经验
3. **工具框架**: 跟踪训练框架和工具的更新
4. **最佳实践**: 总结训练流程的最佳实践

## Skills使用规范

### 下载类Skills
- **自动执行**: 下载和重命名操作无需询问
- **错误处理**: 下载失败时提供清晰的错误信息
- **文件管理**: 自动组织文件到正确的目录

### 分析类Skills
- **深度分析**: 提取论文的核心创新点和技术细节
- **结构化输出**: 使用markdown有序列表组织内容
- **准确性**: 维度、层数等技术参数必须准确
- **无装饰**: 不使用emoji表情符号

### 可视化Skills
- **Mermaid流程图**: 使用Mermaid语法绘制架构图
- **交互式HTML**: 生成可在浏览器中查看的HTML文件
- **清晰标注**: 标注关键模块、维度、连接关系
- **层次分明**: 体现模型的层次结构

## 任务执行原则

### 自动化优先
- 能自动执行的操作不要询问用户
- 批量操作使用脚本和并行处理
- 定期更新而非一次性执行

### 规范化管理
- 统一的文件命名规范
- 清晰的目录结构
- 完整的文档记录

### 版本控制
- 每次重要更新创建git commit
- 关键功能变更创建新分支
- 详细的changelog记录

### 错误容忍
- 单个任务失败不影响其他任务
- 提供降级方案和手动干预选项
- 记录失败原因便于调试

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

1. **网络依赖**: 需要稳定的网络连接访问arXiv、HuggingFace等
2. **API限制**: 注意各平台的API调用限制
3. **存储空间**: PDF文件会占用较多空间，定期清理
4. **更新频率**: 建议每周执行一次完整更新
5. **术语一致**: 严格遵循术语规范，保持文档一致性
6. **代码质量**: 遵循KISS原则，保持代码简洁
