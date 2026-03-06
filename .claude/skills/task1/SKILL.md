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
- **可选：自动上传到飞书云文档** ⭐

## 执行

当用户调用 `/task1` 时，执行以下命令：

```bash
# 基础执行
bash run.sh task1

# 带飞书上传
bash run.sh task1 -upload
```

**参数说明**：
- `-upload`：可选参数，执行完成后自动上传生成的 md/html 文件到飞书云文档

## 预计时间

5-10分钟

## 相关文件

- 配置: task_1_vla/config.yaml
- 输出: task_1_vla/No{N}_{VLA_Name}/analysis/
