
我想建立一个运行一个总 run.md 就能实时执行几个子task并更新最新进展的前沿vla/encoder和相关训练流程等的前沿更新收集、文献阅读、阅读笔记、git仓库代码和文献框图整理的工作流，该工作流仅需要运行和修改和工作在/mnt/data/styspace/work_with_paper文件夹，你首先需要自行创建这个工作流里的所有文件，以为后续的ai_agent进行代码操作提供明确指导步骤， 并对每次操作都写明change log和commit，必要时创建新分支。首先我能想到的创建工作如下：
在/mnt/data/styspace/work_with_paper下,生成一个md文件来指导claude code 进行文献阅读阅读阅读阅读,md中包括几个task，对这些task分别用生成子md,md下包含各自的目录文件夹、操作步骤和流程: 
task1：跟踪最新主题文件；默认主题是：vla进展，我已经将细节放入task_1_vla下的claud/SKULL.md instructor.md中，但是你需要按照我下面的prompt指示，重新完善这个SKILL.md: 

task1是要依据网页https://huggingface.co/spaces/opencompass/open_vlm_leaderboard 取排名前5的VLA（评测的仓库：https://github.com/open-compass/VLMEvalKit/blob/main/docs/zh-CN/README_zh-CN.md ），每个vla生成一个子文件夹并以No[rank]_{vla的名字}命名，然后联网搜索到对应vla的官方文档，跟新并抓取其最新进展论文，下载放到 work_with_paper/task_1_vla/No1_InternVL3-78B/download_ref 类似路径里；同时在这5个子文件路径下，生成类似的work_with_paper/task_1_vla/No1_InternVL3-78B/.claude/SKILL.md 并按照该md的指示执行，修改并参考work_with_paper/task_1_vla/.claude/download/SKILL.md现有版本的（# 自动驾驶论文知识库）的限制和工作流程,稍作适配成对应的vla的下载模式，保证下载到最官网和最新的文献，到对应 No{rank}_{vla_name} 目录的download_ref下（以及完成analysis下的md生成工作）。并修改生成一个更清晰的skill.md。

类似的，整个work_with_paper里面的所有.md文件都需要你理解后重新修成更便于运行、更符合标准、更清晰的形式，以匹配taks1-n的实现。

你还需要，类似的完善其余task_{number}_{task_name}文件夹下的相关路径创建和指导md、skill.md的生成。 

你需要先理解上述任务，并将上述任务的视线过程生测一个类似下述的“CLAUDE.md”作为整个 work_with_paper 的指导操作逻辑：（下面的部分仅起到参考格式的作用，work_with_paper 不完成它的任务）
# 自动驾驶论文知识库

## 项目概述

这是一个专门用于存储和管理自动驾驶相关论文的知识库。本项目提供便捷的论文下载、总结和可视化功能。

## 专业背景

### 核心领域
- **End-to-End Driving**: 端到端自动驾驶，从传感器输入直接预测控制指令
- **Perception**: 感知系统，包括目标检测、语义分割、场景理解
- **Planning & Control**: 规划与控制，包括轨迹预测和运动规划
- **Multi-Modal Learning**: 多模态学习，融合视觉、语言、动作等信息
- **VLA (Vision-Language-Action)**: 视觉-语言-动作模型的一个分支方向

### 关键术语和翻译对照

#### 模型架构
- Transformer → Transformer(保持英文)
- Encoder-Decoder → 编码器-解码器
- Multi-Modal Fusion → 多模态融合
- Attention Mechanism → 注意力机制
- Self-Attention → 自注意力
- Cross-Attention → 交叉注意力
- Vision Transformer (ViT) → 视觉Transformer

#### 自动驾驶核心概念
- Perception → 感知
- Planning → 规划
- Control → 控制
- Trajectory Prediction → 轨迹预测
- Motion Planning → 运动规划
- Scene Understanding → 场景理解
- Object Detection → 目标检测
- Semantic Segmentation → 语义分割
- Bird's Eye View (BEV) → 鸟瞰视图
- Multi-Camera → 多相机
- LiDAR → 激光雷达(保持英文)
- Sensor Fusion → 传感器融合

#### 多模态学习术语
- Vision Encoder → 视觉编码器
- Language Model → 语言模型
- Action Space → 动作空间
- Policy Learning → 策略学习
- Imitation Learning → 模仿学习
- Reinforcement Learning → 强化学习
- Embodied AI → 具身智能
- World Model → 世界模型
- VLA (Vision-Language-Action) → 视觉-语言-动作模型

#### 训练和评估
- Dataset → 数据集
- Benchmark → 基准测试
- Closed-Loop → 闭环
- Open-Loop → 开环
- nuScenes → nuScenes数据集(保持英文)
- Waymo Open Dataset → Waymo开放数据集
- CARLA → CARLA仿真器(保持英文)
- Fine-tuning → 微调
- Pre-training → 预训练
- Zero-shot → 零样本
- Few-shot → 少样本

#### 性能指标
- Mean Average Precision (mAP) → 平均精度均值
- Intersection over Union (IoU) → 交并比
- L2 Error → L2误差
- Collision Rate → 碰撞率
- Comfort Metric → 舒适性指标
- Latency → 延迟
- Throughput → 吞吐量
- FPS (Frames Per Second) → 帧率

## 文件组织规范

```
vla_kb/
├── .claude/
│   ├── CLAUDE.md          # 项目配置(本文件)
│   ├── skills/            # 技能脚本目录
│   │   ├── download-paper # 下载论文skill
│   │   ├── draw-flowchart  # 绘制流程图skill
│   │   └── summarize-paper # 梳理论文核心内容skill
│   └── settings.local.json
├── paper_folder_1/         # 论文1文件夹(方法简称)
│   ├── paper.pdf          # 原始PDF
│   ├── summary.md         # 核心内容梳理
│   └── flowchart.html     # 流程图
├── paper_folder_2/         # 论文2文件夹
│   └── ...
└── README.md              # 知识库说明
```

## Skills使用说明

### 1. /download-paper - 下载arXiv论文
下载指定arXiv论文的PDF，自动重命名为论文标题，并创建对应文件夹。

**使用方式:**
```
/download-paper https://arxiv.org/abs/2512.10947
```

**功能:**
- 自动下载PDF
- 根据论文标题重命名文件
- 创建以方法简称命名的文件夹
- 将PDF移动到文件夹中

### 2. /draw-flowchart - 绘制流程图
根据论文内容生成Mermaid流程图，展示方法架构和流程。

**使用方式:**
```
/draw-flowchart <论文文件夹名或PDF路径>
```

**功能:**
- 分析论文方法架构
- 绘制详细的Mermaid流程图
- 标注模型层数、维度、位置编码
- 生成可交互的HTML文件
- 不包含emoji表情

### 3. /summarize-paper - 梳理论文核心内容
分析论文并生成结构化的核心内容总结文档。

**使用方式:**
```
/summarize-paper <论文文件夹名或PDF路径>
```

**功能:**
- 梳理网络架构和模块细节
- 提取输入输出、位置编码、层数维度
- 总结模型性能和训练技巧
- 生成结构化Markdown文档
- 使用有序编号组织内容
- 不包含emoji表情

## 工作流程建议

1. **下载论文**: 使用 `/download-paper` 下载并组织论文
2. **核心梳理**: 使用 `/summarize-paper` 快速了解论文核心内容和技术细节
3. **可视化理解**: 使用 `/draw-flowchart` 生成流程图把握整体架构
4. **深入研究**: 结合原文PDF、核心总结和流程图进行深入学习

## 注意事项

1. **专业术语**: 严格参照术语对照表，保持术语一致性
2. **文件命名**: 文件夹名使用方法简称(如UniAD、VAD、SparseDrive等)
3. **版本管理**: 同一论文的不同版本可添加版本号后缀
4. **维度准确**: 流程图和总结中的维度信息必须准确，未知信息使用变量名
5. **无emoji**: 生成的文档不包含emoji表情符号

## 任务执行原则

- 处理论文时始终考虑自动驾驶的专业背景和术语规范
- 翻译时保持学术严谨性和术语准确性
- 生成的HTML文件要美观、易读、适合在浏览器中查看
- 流程图要清晰展示论文的核心创新点和方法流程
