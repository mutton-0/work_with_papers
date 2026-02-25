---
name: task1
description: 执行 Task 1 - VLA模型追踪：自动追踪 HuggingFace VLM 排行榜 Top 5 模型，下载官方论文，生成阅读笔记和架构流程图
---

# VLA模型追踪

执行 Task 1：自动追踪 HuggingFace VLM 排行榜 Top 5 模型，下载官方论文，生成阅读笔记和架构流程图。

## 功能

- 自动获取 HuggingFace VLM 排行榜 Top 5 模型
- 下载官方论文到各 VLA 目录
- 生成阅读笔记 (analysis/after_read_paper.md)
- 生成架构流程图 (analysis/analyse.html)

## 执行

当用户调用 `/task1` 时，执行以下命令：

```bash
cd /Users/mut/Documents/drl_sh/work_with_paper && bash run.sh task1
```

## 预计时间

5-10分钟

## 相关文件

- 配置: task_1_vla/config.yaml
- 输出: task_1_vla/No{N}_{VLA_Name}/analysis/
