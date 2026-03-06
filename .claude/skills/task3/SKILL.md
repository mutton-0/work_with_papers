---
name: task3
description: 执行 Task 3 - 训练流程追踪：追踪大模型训练最新技术，收集分布式训练、PEFT 等方法，整理最佳实践
---

# 训练流程追踪

执行 Task 3：追踪大模型训练最新技术，收集分布式训练、PEFT 等方法，整理最佳实践。

## 功能

- 追踪大模型训练最新技术
- 收集分布式训练、PEFT 等方法
- 整理训练最佳实践和工程经验
- 汇总训练优化技巧

## 执行

当用户调用 `/task3` 时，执行以下命令：

```bash
# 基础执行
bash run.sh task3

# 带飞书上传
bash run.sh task3 -upload
```

**参数说明**：
- `-upload`：可选参数，执行完成后自动上传生成的 md/html 文件到飞书云文档⭐

## 预计时间

5-10分钟

## 相关文件

- 配置: task_3_train_process/config.yaml
- 输出: task_3_train_process/papers/
- 最佳实践: task_3_train_process/best_practices.md
