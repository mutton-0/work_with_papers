# Task Auto 快速开始

## 5 分钟上手

### 最快速的方式 ⭐

直接使用简化参数格式：

```
/task_auto -link {url1,url2,url3} -dir task_1_vla
```

### 传统方式

在 Claude Code 中输入：

```
/task_auto
```

然后按提示输入链接和目录即可！

## 使用示例

### 例子 0: 简化参数格式（最推荐）⭐

```
用户: /task_auto -link {https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324} -dir task_1_vla

Claude: 检测到简化参数格式，处理 2 篇论文...
✓ 完成！
- task_1_vla/arxiv-2312.14238/
- task_1_vla/arxiv-2508.02324/
```

**优势：**
- ✅ 一行命令搞定
- ✅ 不需要交互输入
- ✅ 文件夹名称简洁（arxiv-ID）
- ✅ 速度最快（无需 API 调用）

### 例子 1: 下载单篇论文（手动命名）

```
用户: /task_auto

Claude: 请提供 PDF 链接？

用户: https://arxiv.org/abs/2312.14238

Claude: 请提供目标任务目录？

用户: task_1_vla

Claude: 请提供文件夹名称？

用户: InternVL3-78B

Claude: ✓ 完成！保存在 task_1_vla/InternVL3-78B/
```

### 例子 2: 批量下载（自动命名）

```
用户: /task_auto

Claude: 请提供 PDF 链接（多个用换行分隔）？

用户:
https://arxiv.org/abs/2312.14238
https://arxiv.org/abs/2508.02324
https://arxiv.org/abs/2304.07193

Claude: 请提供目标任务目录？

用户: task_1_vla

Claude: 检测到 3 个链接，开始批量处理...

[自动提取标题]
- internvl3-scaling-vision-foundation
- qwen2-vl-large-vision-language
- dinov2-learning-robust-visual

✓ 全部完成！
```

### 例子 3: 最简单的方式

直接告诉 Claude 你要做什么：

```
用户: 帮我下载这些论文到 task_1_vla：
- https://arxiv.org/abs/2312.14238
- https://arxiv.org/abs/2508.02324
- https://arxiv.org/abs/2304.07193

Claude: 好的，开始处理...
[自动执行批量下载]
✓ 完成！
```

## 三种模式选择

| 模式 | 命令格式 | 文件夹命名 | 适用场景 |
|------|---------|----------|---------|
| **简化参数** ⭐ | `-link {urls} -dir dir` | `arxiv-2312.14238` | arXiv 批量下载 |
| **批量提取** | 交互式多个链接 | `internvl3-scaling-vision` | 文献调研 |
| **单个精确** | 交互式单个链接 | 手动指定 | 特定版本追踪 |

## 支持的链接格式

| 格式 | 示例 | 简化格式命名 | 批量模式命名 |
|------|------|------------|------------|
| arXiv abs | `https://arxiv.org/abs/2312.14238` | `arxiv-2312.14238` | 提取标题关键词 |
| arXiv pdf | `https://arxiv.org/pdf/2312.14238.pdf` | `arxiv-2312.14238` | 提取标题关键词 |
| 直接 PDF | `https://example.com/paper.pdf` | `paper` | 使用时间戳 |

## 目标目录选择

| 目录 | 适用内容 |
|------|---------|
| `task_1_vla` | VLA、多模态模型 |
| `task_2_encoder` | Vision Encoder、CLIP、ViT 等 |
| `task_3_train_process` | 训练方法、优化技术 |

## 下载后做什么？

### 1. 查看 PDF

```bash
open task_1_vla/*/download_ref/*.pdf
```

### 2. 让 Claude 分析

```
请分析 task_1_vla/internvl3-scaling-vision-foundation/ 目录下的论文
生成阅读笔记和架构图
```

### 3. 批量分析

```
请批量分析 task_1_vla/ 下所有新下载的论文
每个都生成 after_read_paper.md 和 analyse.html
```

## 常见技巧

### 技巧 1: 从文件读取链接

创建 `papers.txt`：
```
https://arxiv.org/abs/2312.14238
https://arxiv.org/abs/2508.02324
https://arxiv.org/abs/2304.07193
```

然后：
```bash
bash scripts/run_task_auto_batch.sh task_1_vla $(cat papers.txt)
```

### 技巧 2: 查看已下载的论文

```bash
ls -la task_1_vla/*/download_ref/
```

### 技巧 3: 检查哪些论文还没分析

```bash
find task_1_vla -name "download_ref" -type d | while read dir; do
  parent=$(dirname "$dir")
  if [ ! -f "$parent/analysis/after_read_paper.md" ]; then
    echo "待分析: $parent"
  fi
done
```

## 故障排除

### 下载失败？

1. 检查网络连接
2. 验证 URL 是否正确
3. 尝试在浏览器中打开 PDF 链接

### 文件夹名称太长或太短？

- 批量模式自动限制在 50 字符
- 可以使用单个模式手动指定名称

### 提取标题失败？

- 确保是 arXiv 链接
- 检查 arXiv ID 是否正确
- 可能需要网络访问 arXiv API

## 下一步

1. 阅读完整指南：[task_auto_guide.md](task_auto_guide.md)
2. 查看项目总览：[CLAUDE.md](../.claude/CLAUDE.md)
3. 开始使用：`/task_auto`

## 快速参考

```bash
# 简化参数格式（最推荐）⭐
bash scripts/run_task_auto_simple.sh -link {url1,url2} -dir <task_dir>

# 批量论文（提取标题关键词）
bash scripts/run_task_auto_batch.sh <task_dir> <url1> <url2> ...

# 单个论文（手动命名）
bash scripts/run_task_auto.sh <url> <name> <task_dir>

# 在 Claude Code 中
/task_auto -link {urls} -dir task_1_vla   # 简化格式
/task_auto                                 # 交互式
```

## 命令格式速查

```
# 简化格式 - 带花括号
/task_auto -link {url1,url2,url3} -dir task_1_vla

# 简化格式 - 不带花括号
/task_auto -link url1,url2,url3 -dir task_1_vla

# 简化格式 - 单个链接
/task_auto -link url1 -dir task_1_vla
```

就这么简单！🚀
