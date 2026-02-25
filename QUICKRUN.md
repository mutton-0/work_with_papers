# 快速运行指南

这是最快速的使用指南，帮助你在 1 分钟内开始使用。

## ⚡ 三种方式任选其一

### 方式 1: Claude Code 对话（最简单）

在 Claude Code 中直接说：

```
"run task1"        → VLA模型追踪
"run task2"        → Encoder架构追踪
"run task3"        → 训练流程追踪
"run all"          → 运行所有任务
"check status"     → 查看状态
```

**就这么简单！** Claude 会自动理解并执行。

---

### 方式 2: 使用 run.sh 脚本（推荐）

```bash
cd /Users/mut/Documents/drl_sh/work_with_paper

# 快速命令
./run.sh task1     # VLA追踪
./run.sh task2     # Encoder追踪
./run.sh task3     # 训练追踪
./run.sh all       # 全部运行
./run.sh status    # 查看状态

# 简写形式
./run.sh t1        # = task1
./run.sh t2        # = task2
./run.sh t3        # = task3
./run.sh vla       # = task1
./run.sh encoder   # = task2
./run.sh train     # = task3
```

---

### 方式 3: 使用原始脚本

```bash
cd /Users/mut/Documents/drl_sh/work_with_paper

bash scripts/run_task1.sh    # VLA追踪
bash scripts/run_task2.sh    # Encoder追踪
bash scripts/run_task3.sh    # 训练追踪
bash scripts/run_all.sh      # 全部运行
```

---

## 📋 任务说明

| 任务 | 简写 | 功能 | 预计时间 |
|------|------|------|----------|
| task1 | t1, vla | 追踪 HuggingFace VLM 排行榜 Top 5 模型 | 5-10分钟 |
| task2 | t2, encoder | 追踪主流视觉和多模态 Encoder 架构 | 5-10分钟 |
| task3 | t3, train | 追踪大模型训练最新技术和最佳实践 | 5-10分钟 |
| all | a | 运行上述所有任务 | 15-30分钟 |

---

## 🎯 常见使用场景

### 场景 1: 首次使用
```bash
# 运行所有任务，初始化数据
./run.sh all

# 查看执行结果
./run.sh status
```

### 场景 2: 定期更新（推荐每周一次）
```bash
# 只更新 VLA 模型追踪
./run.sh task1

# 或者更新全部
./run.sh all
```

### 场景 3: 查看当前状态
```bash
./run.sh status
```

---

## 📂 输出文件位置

执行完成后，查看这些文件：

```
task_1_vla/
├── No1_{VLA_Name}/
│   ├── download_ref/          # 下载的论文 PDF
│   └── analysis/
│       ├── after_read_paper.md   # 阅读笔记
│       └── analyse.html          # 架构图
├── No2_{VLA_Name}/
├── ...
└── README.md                  # 汇总说明

task_2_encoder/
├── encoders/                  # 各 Encoder 分析
├── encoder_comparison.md      # 对比表
└── README.md

task_3_train_process/
├── papers/                    # 训练方法论文
├── best_practices.md          # 最佳实践
└── README.md
```

---

## 🔧 排查问题

### 问题 1: 脚本无法执行
```bash
# 确保脚本有执行权限
chmod +x run.sh
```

### 问题 2: Python 依赖缺失
```bash
# 安装依赖
pip install -r requirements.txt
```

### 问题 3: 网络问题导致下载失败
- 检查网络连接
- 确认可以访问 arXiv 和 HuggingFace
- 尝试使用代理

---

## 📚 更多帮助

- **完整文档**: 查看 [run.md](run.md)
- **项目说明**: 查看 [README.md](README.md)
- **开发指南**: 查看 [.claude/CLAUDE.md](.claude/CLAUDE.md)

---

## 💡 提示

1. **推荐执行频率**: 每周运行一次 `./run.sh all`
2. **最快方式**: 在 Claude Code 中直接说 "run task1"
3. **查看帮助**: 运行 `./run.sh help` 查看所有命令
4. **交互模式**: 运行 `./run.sh interactive` 可以通过菜单选择任务

---

**现在就开始吧！** 🚀

```bash
# 在终端中运行
cd /Users/mut/Documents/drl_sh/work_with_paper
./run.sh all

# 或在 Claude Code 中直接说
"run all"
```
