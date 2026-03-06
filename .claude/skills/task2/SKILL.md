---
name: task2
description: 执行 Task 2 - Encoder架构追踪：追踪主流视觉和多模态 Encoder 进展，收集架构论文，生成对比分析
---

# Encoder架构追踪

执行 Task 2：追踪主流视觉和多模态 Encoder 进展，收集架构论文，生成对比分析。

## 功能

- 追踪 ViT、CLIP、DINOv2 等主流 encoder
- 分析架构设计、预训练方法、性能指标
- 生成 encoder 对比表和选型建议
- 定期更新最新进展

## 执行

当用户调用 `/task2` 时，执行以下命令：

```bash
# 基础执行
bash run.sh task2

# 带飞书上传
bash run.sh task2 -upload
```

**参数说明**：
- `-upload`：可选参数，执行完成后自动上传生成的 md/html 文件到飞书云文档⭐

## 预计时间

5-10分钟

## 相关文件

- 配置: task_2_encoder/config.yaml
- 输出: task_2_encoder/encoders/
- 对比表: task_2_encoder/encoder_comparison.md
