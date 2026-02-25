# 任务执行 Skills

本 skill 集提供快速执行 VLA/Encoder 追踪任务的斜杠命令。

## /task1

**功能：** 执行 Task 1 - VLA模型追踪

**描述：**
- 自动获取 HuggingFace VLM 排行榜 Top 5 模型
- 下载官方论文到各 VLA 目录
- 生成阅读笔记和架构流程图

**执行命令：**
```bash
cd /Users/mut/Documents/drl_sh/work_with_paper && bash run.sh task1
```

**使用示例：**
```
/task1
```

---

## /task2

**功能：** 执行 Task 2 - Encoder架构追踪

**描述：**
- 追踪主流视觉和多模态 Encoder 进展
- 收集 ViT、CLIP、DINOv2 等架构论文
- 生成 Encoder 对比表和分析文档

**执行命令：**
```bash
cd /Users/mut/Documents/drl_sh/work_with_paper && bash run.sh task2
```

**使用示例：**
```
/task2
```

---

## /task3

**功能：** 执行 Task 3 - 训练流程追踪

**描述：**
- 追踪大模型训练最新技术
- 收集分布式训练、PEFT 等方法
- 整理训练最佳实践和工程经验

**执行命令：**
```bash
cd /Users/mut/Documents/drl_sh/work_with_paper && bash run.sh task3
```

**使用示例：**
```
/task3
```

---

## /run-all

**功能：** 执行所有任务

**描述：**
- 并行执行 Task 1、Task 2、Task 3
- 完整更新所有追踪内容
- 生成综合进展报告

**执行命令：**
```bash
cd /Users/mut/Documents/drl_sh/work_with_paper && bash run.sh all
```

**使用示例：**
```
/run-all
```

---

## /check-status

**功能：** 查看任务状态

**描述：**
- 显示各任务执行状态
- 查看最后更新时间
- 统计完成进度

**执行命令：**
```bash
cd /Users/mut/Documents/drl_sh/work_with_paper && bash run.sh status
```

**使用示例：**
```
/check-status
```

---

## 快速参考

| 命令 | 功能 | 预计时间 |
|------|------|----------|
| `/task1` | VLA模型追踪 | 5-10分钟 |
| `/task2` | Encoder架构追踪 | 5-10分钟 |
| `/task3` | 训练流程追踪 | 5-10分钟 |
| `/run-all` | 执行所有任务 | 15-30分钟 |
| `/check-status` | 查看状态 | <1分钟 |

## 注意事项

- 所有命令会在 `/Users/mut/Documents/drl_sh/work_with_paper` 目录执行
- 需要网络连接以访问 arXiv、HuggingFace 等资源
- 执行前确保 Python 依赖已安装（`pip install -r requirements.txt`）
