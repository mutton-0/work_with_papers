---
name: check-status
description: 检查任务状态：查看所有任务的执行状态、最后更新时间和完成进度
---

# 检查任务状态

查看所有任务的执行状态、最后更新时间和完成进度。

## 功能

- 显示各任务执行状态
- 查看最后更新时间
- 统计完成进度
- 列出待处理项目

## 执行

当用户调用 `/check-status` 时，执行以下命令：

```bash
cd /Users/mut/Documents/drl_sh/work_with_paper && bash run.sh status
```

## 预计时间

<1分钟

## 输出示例

```
Task 1 (VLA模型追踪): 已完成 2/5 个VLA
Task 2 (Encoder架构追踪): 待初始化
Task 3 (训练流程追踪): 待初始化
```
