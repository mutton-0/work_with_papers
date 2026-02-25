# 前沿VLA/Encoder追踪系统 - 主执行入口

本文档是整个工作流的主入口，通过执行下方的任务指令即可自动化追踪和更新前沿进展。

## ⚡ 最简单的使用方式（推荐）

**在 Claude Code 中，直接向 Claude 说话即可：**

```
"run task1"        → 执行 VLA 模型追踪
"run task2"        → 执行 Encoder 架构追踪
"run task3"        → 执行训练流程追踪
"run all"          → 执行所有任务
"check status"     → 查看任务状态
```

就这么简单！Claude 会自动识别你的意图并执行相应任务。

---

## 快速开始

### 执行模式选择

**方式 1: 使用统一脚本（推荐）**
```bash
cd /Users/mut/Documents/drl_sh/work_with_paper

# 执行单个任务
./run.sh task1         # VLA模型追踪
./run.sh task2         # Encoder架构追踪
./run.sh task3         # 训练流程追踪

# 执行所有任务
./run.sh all

# 查看状态
./run.sh status

# 交互式选择
./run.sh interactive
```

**方式 2: 使用原始脚本**
```bash
cd /Users/mut/Documents/drl_sh/work_with_paper

# 执行单个任务
bash scripts/run_task1.sh    # Task 1
bash scripts/run_task2.sh    # Task 2
bash scripts/run_task3.sh    # Task 3

# 执行所有任务
bash scripts/run_all.sh

# 交互式选择
bash scripts/interactive_run.sh
```

**方式 3: 在 Claude Code 中使用（最简单）**
```
"run task1"        # 执行 Task 1
"run task2"        # 执行 Task 2
"run task3"        # 执行 Task 3
"run all"          # 执行所有任务
"check status"     # 查看状态
```

### 执行单个任务的详细方式

#### Task 1: VLA模型追踪
```bash
# 方式1: 使用统一脚本(最推荐)
./run.sh task1
# 或简写
./run.sh t1
./run.sh vla

# 方式2: 在 Claude Code 中
"run task1" 或 "run vla"

# 方式3: 使用专用脚本
bash scripts/run_task1.sh

# 方式4: 手动执行
cd task_1_vla
# 1. 获取排行榜并创建目录
python scripts/fetch_leaderboard.py
# 2. 下载和分析论文(自动执行所有VLA)
bash scripts/process_all_vlas.sh
```

#### Task 2: Encoder架构追踪
```bash
# 方式1: 使用统一脚本(最推荐)
./run.sh task2
# 或简写
./run.sh t2
./run.sh encoder

# 方式2: 在 Claude Code 中
"run task2" 或 "run encoder"

# 方式3: 使用专用脚本
bash scripts/run_task2.sh

# 方式4: 手动执行
cd task_2_encoder
bash scripts/update_encoders.sh
```

#### Task 3: 训练流程追踪
```bash
# 方式1: 使用统一脚本(最推荐)
./run.sh task3
# 或简写
./run.sh t3
./run.sh train

# 方式2: 在 Claude Code 中
"run task3" 或 "run train"

# 方式3: 使用专用脚本
bash scripts/run_task3.sh

# 方式4: 手动执行
cd task_3_train_process
bash scripts/update_training.sh
```

## 任务说明

### Task 1: VLA模型追踪 (task_1_vla/)

**目标**: 追踪HuggingFace VLM排行榜前5名模型的最新进展

**执行流程**:
1. 从 https://huggingface.co/spaces/opencompass/open_vlm_leaderboard 获取Top 5
2. 为每个VLA创建 `No{rank}_{vla_name}/` 目录
3. 搜索并下载官方论文到 `download_ref/`
4. 生成阅读笔记 `analysis/after_read_paper.md`
5. 绘制架构图 `analysis/analyse.html`

**输出**:
- `task_1_vla/status.json` - 任务执行状态
- `task_1_vla/summary.md` - 最新进展摘要
- 各VLA子目录下的分析文件

**说明**: 该任务参考 https://github.com/open-compass/VLMEvalKit 的评测标准

---

### Task 2: Encoder架构追踪 (task_2_encoder/)

**目标**: 追踪主流视觉和多模态Encoder的最新进展

**关注架构**:
- Vision Transformers (ViT系列)
- CLIP及其变体
- DINOv2
- SigLIP
- EVA系列
- 其他新兴架构

**执行流程**:
1. 检查各encoder的官方仓库更新
2. 下载最新论文和技术报告
3. 对比分析性能和效率
4. 生成架构对比文档

**输出**:
- `task_2_encoder/status.json` - 任务执行状态
- `task_2_encoder/encoder_comparison.md` - 架构对比表
- `task_2_encoder/latest_updates.md` - 最新更新摘要

---

### Task 3: 训练流程追踪 (task_3_train_process/)

**目标**: 追踪大模型训练的最新技术和最佳实践

**关注领域**:
- 分布式训练策略
- 参数高效微调(LoRA、QLoRA、Adapter等)
- 训练稳定性技巧
- 数据工程最佳实践
- 新兴优化器和学习率策略

**执行流程**:
1. 搜索训练相关的最新论文
2. 跟踪主流训练框架更新
3. 收集工业界训练实践
4. 总结最佳实践和经验

**输出**:
- `task_3_train_process/status.json` - 任务执行状态
- `task_3_train_process/best_practices.md` - 最佳实践文档
- `task_3_train_process/latest_techniques.md` - 最新技术摘要

---

## 进展检查

### 查看所有任务状态
```bash
python scripts/check_status.py
```

输出示例：
```
=== 任务执行状态 ===
[✓] Task 1: VLA模型追踪 - 最后更新: 2026-02-24 10:30
    - 已处理: 5/5 VLA
    - 新增论文: 3篇

[✓] Task 2: Encoder追踪 - 最后更新: 2026-02-24 10:25
    - 跟踪架构: 8个
    - 新增更新: 2个

[!] Task 3: 训练流程 - 最后更新: 2026-02-23 18:00
    - 需要更新
```

### 生成进展报告
```bash
python scripts/generate_report.py --output progress_report.md
```

生成包含所有任务最新进展的markdown报告。

---

## 配置与自定义

### 修改更新频率
编辑 `scripts/config.yaml`:
```yaml
update_schedule:
  task_1_vla: daily        # 每日更新
  task_2_encoder: weekly   # 每周更新
  task_3_train: weekly     # 每周更新
```

### 添加新的VLA
在 `task_1_vla/config.yaml` 中添加：
```yaml
additional_vlas:
  - name: "CustomVLA"
    repo: "org/model-name"
    paper_url: "https://arxiv.org/abs/xxxx.xxxxx"
```

### 添加新的Encoder
在 `task_2_encoder/config.yaml` 中添加：
```yaml
additional_encoders:
  - name: "NewEncoder"
    paper_url: "https://arxiv.org/abs/xxxx.xxxxx"
    official_repo: "https://github.com/org/repo"
```

---

## 自动化执行

### 设置定时任务
使用cron定时执行：
```bash
# 编辑crontab
crontab -e

# 添加：每天上午10点执行完整更新
0 10 * * * cd /mnt/data/styspace/work_with_paper && bash scripts/run_all.sh >> logs/cron.log 2>&1
```

### GitHub Actions (可选)
如果推送到GitHub，可使用Actions自动执行：
```yaml
# .github/workflows/update.yml
name: Update Research Progress
on:
  schedule:
    - cron: '0 10 * * *'  # 每天10:00 UTC
  workflow_dispatch:       # 手动触发

jobs:
  update:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run update
        run: bash scripts/run_all.sh
      - name: Commit changes
        run: |
          git config user.name "bot"
          git config user.email "bot@example.com"
          git add .
          git commit -m "Auto-update: $(date)"
          git push
```

---

## 故障排查

### 常见问题

**Q: 下载论文失败**
- 检查网络连接
- 确认arXiv可访问
- 检查代理设置

**Q: 排行榜抓取失败**
- HuggingFace可能需要登录
- 检查是否有API限制
- 手动访问确认页面结构

**Q: 分析生成失败**
- 确认PDF文件完整
- 检查Python依赖是否安装
- 查看错误日志 `logs/`

### 日志位置
- 主日志: `logs/run.log`
- Task 1日志: `task_1_vla/logs/`
- Task 2日志: `task_2_encoder/logs/`
- Task 3日志: `task_3_train_process/logs/`

---

## Git工作流

### 创建变更记录
每次重要更新后：
```bash
# 查看变更
git status
git diff

# 创建commit
git add .
git commit -m "Update: 添加新VLA模型分析 - $(date +%Y-%m-%d)"
```

### 创建功能分支
重大功能开发：
```bash
git checkout -b feature/new-task-encoder-optimization
# 开发...
git add .
git commit -m "Add encoder optimization tracking"
git checkout master
git merge feature/new-task-encoder-optimization
```

---

## 依赖说明

### Python依赖
```bash
pip install -r requirements.txt
```

主要包：
- requests: HTTP请求
- beautifulsoup4: 网页解析
- PyPDF2: PDF处理
- pyyaml: 配置文件
- python-dateutil: 日期处理

### 系统依赖
- curl: 文件下载
- git: 版本控制
- python3.8+: Python运行环境

---

## 下一步

1. **首次运行**: 执行 `bash scripts/run_all.sh` 初始化所有任务
2. **查看输出**: 检查各task目录下的输出文件
3. **阅读分析**: 查看生成的论文笔记和架构图
4. **定制化**: 根据需要修改配置文件
5. **自动化**: 设置定时任务实现自动更新

---

## 联系与贡献

- **问题反馈**: 在本仓库创建Issue
- **功能建议**: 提交Pull Request
- **文档改进**: 欢迎完善文档

最后更新: 2026-02-24
