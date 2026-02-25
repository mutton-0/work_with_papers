# VLA与Encoder前沿进展追踪系统

一个自动化追踪和管理VLA (Vision-Language-Action)、Encoder架构及训练流程前沿文献的知识库系统。

## 项目简介

本项目通过模块化的任务系统，实现：
- 自动追踪HuggingFace VLM排行榜Top 5模型
- 系统化整理主流Encoder架构的最新进展
- 收集和总结大模型训练的最佳实践
- 生成结构化的论文笔记和架构流程图

## 当前进度 (2026-02-25)

### Task 1: VLA模型追踪
已完成 2/5 个VLA的分析:
- ✅ No1_InternVL3-78B (已完成)
  - 论文: InternVL-X, InternVL, InternVLA-A1
  - 笔记: analysis/after_read_paper.md
  - 流程图: analysis/analyse.html
- ✅ No2_Qwen2-VL-72B (已完成)
  - 论文: Qwen2-VL Technical Report
  - 笔记: analysis/after_read_paper.md
  - 流程图: analysis/analyse.html
- ⏸ No3_LLaVA-OneVision-72B (待处理)
- ⏸ No4_GPT-4V (待处理)
- ⏸ No5_Gemini-Pro-Vision (待处理)

### Task 2: Encoder架构追踪
⏸ 待初始化

### Task 3: 训练流程追踪
⏸ 待初始化

## 快速开始

使用 Skills（斜杠命令）：
```
/task1          # VLA模型追踪
/task2          # Encoder架构追踪
/task3          # 训练流程追踪
/run-all        # 运行所有任务
/check-status   # 查看状态
```

命令行执行：
```bash
cd /Users/mut/Documents/drl_sh/work_with_paper

# 执行所有任务
./run.sh all

# 执行单个任务
./run.sh task1     # VLA模型追踪
./run.sh task2     # Encoder架构追踪
./run.sh task3     # 训练流程追踪

# 查看状态
./run.sh status

# 查看帮助
./run.sh help
```

详细说明：[run.md](run.md)

## 快速下载论文

使用 task_auto 下载和分析论文。

### 简化参数格式
```
/task_auto -link {url1,url2,url3} -dir task_1_vla
```

示例：
```
/task_auto -link {https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324} -dir task_1_vla
```

生成结果：
- `task_1_vla/arxiv-2312.14238/` - 包含 PDF 和分析指导
- `task_1_vla/arxiv-2508.02324/` - 包含 PDF 和分析指导

### 命令行方式
```bash
# 简化参数格式
bash scripts/run_task_auto_simple.sh -link {url1,url2,url3} -dir task_1_vla

# 提取标题作为文件夹名
bash scripts/run_task_auto_batch.sh task_1_vla url1 url2 url3

# 单个论文，手动命名
bash scripts/run_task_auto.sh <url> <folder_name> task_1_vla
```

### 三种模式对比

| 模式 | 命名方式 | 速度 | 适用场景 |
|------|---------|------|---------|
| 简化参数 | `arxiv-2312.14238` | 最快 | 日常批量下载 |
| 提取标题 | `internvl3-scaling-vision` | 较慢 | 文献调研 |
| 手动命名 | 自定义 | 快 | 版本追踪 |

详细指南：
- [快速开始](docs/task_auto_quickstart.md)
- [完整指南](docs/task_auto_guide.md)
- [使用案例](docs/task_auto_examples.md)

## 项目结构

```
work_with_paper/
├── .claude/
│   ├── CLAUDE.md              # 项目总体指导文档
│   ├── settings.local.json    # 权限配置
│   └── skills/                # 自定义斜杠命令
│       ├── task1/             # /task1 命令
│       ├── task2/             # /task2 命令
│       ├── task3/             # /task3 命令
│       ├── run-all/           # /run-all 命令
│       └── check-status/      # /check-status 命令
├── docs/
│   ├── changelog.md           # 变更日志
│   ├── references.yaml        # 参考资源
│   └── references_guide.md    # 资源维护指南
├── scripts/                   # 执行脚本
│   ├── run_all.sh            # 运行所有任务
│   ├── run_task1.sh          # 运行 Task 1
│   ├── run_task2.sh          # 运行 Task 2
│   ├── run_task3.sh          # 运行 Task 3
│   ├── run_task_auto_simple.sh   # 批量下载论文（简化参数）
│   ├── run_task_auto_batch.sh    # 批量下载论文（提取标题）
│   ├── run_task_auto.sh          # 单个论文下载
│   ├── check_status.py       # 状态检查
│   └── interactive_run.sh    # 交互式选择
├── task_1_vla/                # VLA模型追踪
│   ├── .claude/               # Skills
│   ├── No1_{VLA_Name}/        # 各VLA分析目录
│   │   ├── download_ref/      # 论文PDF
│   │   └── analysis/          # 分析结果
│   ├── scripts/
│   ├── config.yaml
│   └── README.md
├── task_2_encoder/            # Encoder架构追踪
│   ├── encoders/              # 各encoder分类
│   ├── encoder_comparison.md  # 对比表
│   ├── latest_updates.md      # 最新更新
│   └── README.md
├── task_3_train_process/      # 训练流程追踪
│   ├── papers/                # 训练论文
│   ├── best_practices.md      # 最佳实践
│   └── README.md
├── README.md                  # 本文件（项目说明+快速开始）
├── run.md                     # 详细执行指南
├── run.sh                     # 统一执行脚本
└── requirements.txt           # Python依赖
```

## 核心功能

### 0. 论文下载 (task_auto)
下载和分析任意论文。

- 支持单个或批量 PDF 链接
- 三种命名模式：简化（arxiv-ID）/ 提取标题 / 手动指定
- 自动创建标准化目录结构
- 辅助生成阅读笔记和架构图

使用：
```
/task_auto -link {url1,url2} -dir task_1_vla
```

参考:
- [快速开始](docs/task_auto_quickstart.md)
- [完整指南](docs/task_auto_guide.md)
- [使用案例](docs/task_auto_examples.md)

### 1. VLA模型追踪 (Task 1)
- 自动获取HuggingFace Open VLM Leaderboard的Top 5
- 搜索和下载官方论文
- 生成详细的阅读笔记 (analysis/after_read_paper.md)
- 绘制架构流程图 (analysis/analyse.html)

参考: [task_1_vla/README.md](task_1_vla/README.md)

### 2. Encoder架构追踪 (Task 2)
- 追踪ViT、CLIP、DINOv2等主流encoder
- 分析架构设计、预训练方法、性能指标
- 生成encoder对比表和选型建议
- 定期更新最新进展

参考: [task_2_encoder/README.md](task_2_encoder/README.md)

### 3. 训练流程追踪 (Task 3)
- 收集分布式训练、PEFT等最新技术
- 整理案例研究和最佳实践
- 汇总训练优化技巧
- 追踪新兴训练方法

参考: [task_3_train_process/README.md](task_3_train_process/README.md)

## 依赖说明

### Python依赖
```bash
pip install requests beautifulsoup4 pyyaml python-dateutil
# 可选：用于PDF处理
# pip install PyPDF2 pdfplumber
```

### 系统依赖
- Python 3.8+
- curl (文件下载)
- git (版本控制)

## 使用指南

### 查看总体指导
```bash
cat .claude/CLAUDE.md
```

包含：
- 项目概述和核心领域
- 关键术语规范
- 文件组织规范
- 工作流程
- 任务执行原则

### 查看执行入口
```bash
cat run.md
```

包含：
- 快速开始指南
- 各任务详细说明
- 进展检查方法
- 配置与自定义
- 故障排查

## Git工作流

### 查看变更
```bash
git status
git diff
```

### 提交更新
```bash
git add .
git commit -m "Update: 添加新VLA分析 - $(date +%Y-%m-%d)"
```

### 创建功能分支
```bash
git checkout -b feature/new-task
# 开发...
git checkout master
git merge feature/new-task
```

## 术语规范

项目统一使用以下术语规范（详见 `.claude/CLAUDE.md`）：
- Vision-Language-Action (VLA) → 视觉-语言-动作模型
- Vision Encoder → 视觉编码器
- Multi-Modal Fusion → 多模态融合
- Parameter-Efficient Fine-Tuning (PEFT) → 参数高效微调
- 等等...

## 配置文件

各任务有独立的配置文件 `config.yaml`：
- `task_1_vla/config.yaml` - VLA追踪配置
- `task_2_encoder/config.yaml` - Encoder追踪配置
- `task_3_train_process/config.yaml` - 训练流程追踪配置

## 输出说明

### 论文笔记格式
- 使用markdown格式
- 结构化章节
- 包含核心创新点、架构详解、实验结果
- 不使用emoji表情符号

### 流程图格式
- 使用Mermaid语法
- 生成交互式HTML
- 清晰标注维度和层数
- 响应式设计

## 故障排查

### 常见问题

**Q: 排行榜抓取失败**
- 检查网络连接
- 查看 `task_1_vla/logs/`
- 可能需要手动更新数据

**Q: 论文下载失败**
- 确认arXiv可访问
- 检查URL是否正确
- 考虑使用代理

**Q: 脚本执行权限**
```bash
chmod +x task_*/scripts/*.sh
chmod +x task_*/scripts/*.py
```

## 更新日志

查看各任务目录下的变更记录。

## 贡献指南

欢迎贡献：
- 添加新的VLA模型
- 补充encoder分析
- 更新训练技巧
- 完善文档

## 参考资源管理

### 资源列表
所有参考资源维护在 `docs/references.yaml`：
- Task 1: VLA数据源、论文搜索、模型仓库
- Task 2: Encoder官方仓库、基准测试
- Task 3: 训练框架、技术博客、会议

查看： `cat docs/references.yaml`

### 文献来源验证

使用验证脚本防止AI幻觉：

```bash
# 验证所有任务
python scripts/verify_sources.py --all

# 验证单个任务
python scripts/verify_sources.py --task task_1_vla

# 生成报告
python scripts/verify_sources.py --all --report docs/verification_report.md
```

**验证内容**:
- URL可访问性
- arXiv ID真实性
- GitHub仓库存在性

详细指南: [docs/references_guide.md](docs/references_guide.md)

## 防止AI幻觉

### 最佳实践
1. 验证所有链接：使用 `verify_sources.py`
2. 标注来源：明确论文、代码、数据来源
3. 人工复核：对关键信息进行人工确认
4. 版本追踪：记录文档验证状态

### 质量检查
每次完成文档后：
- [ ] 运行验证脚本
- [ ] 手动访问关键链接
- [ ] 确认论文标题匹配
- [ ] 检查性能数据来源

## 快速链接

- [HuggingFace Open VLM Leaderboard](https://huggingface.co/spaces/opencompass/open_vlm_leaderboard)
- [VLMEvalKit](https://github.com/open-compass/VLMEvalKit)
- [Papers with Code](https://paperswithcode.com/)
- [arXiv](https://arxiv.org/)

更多资源参见: [docs/references.yaml](docs/references.yaml)

## 文档

### 主要文档
- [详细执行指南](run.md)
- [项目指导](.claude/CLAUDE.md)
- [参考资源管理](docs/references_guide.md)
- [变更日志](docs/changelog.md)

### task_auto 文档
- [快速开始](docs/task_auto_quickstart.md)
- [完整指南](docs/task_auto_guide.md)
- [使用案例](docs/task_auto_examples.md)
- [更新日志](docs/CHANGELOG_task_auto.md)
- [脚本说明](scripts/README.md)

## 联系方式

如有问题或建议，请创建Issue。

---

最后更新: 2026-02-25
当前断点: 已完成 InternVL3-78B 和 Qwen2-VL-72B 的完整分析