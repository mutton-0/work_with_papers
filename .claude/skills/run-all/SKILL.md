---
name: run-all
description: 运行所有任务：并行执行 Task 1、Task 2、Task 3，完整更新所有追踪内容
---

# 运行所有任务

执行所有任务：并行执行 Task 1、Task 2、Task 3，完整更新所有追踪内容。

## 功能

- 并行执行 Task 1 (VLA模型追踪)
- 并行执行 Task 2 (Encoder架构追踪)
- 并行执行 Task 3 (训练流程追踪)
- 生成综合进展报告

## 执行

当用户调用 `/run-all` 时，执行以下命令：

```bash
cd /Users/mut/Documents/drl_sh/work_with_paper && bash run.sh all
```

## 预计时间

15-30分钟

## 注意事项

- 需要网络连接以访问 arXiv、HuggingFace 等资源
- 确保 Python 依赖已安装
