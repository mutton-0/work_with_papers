# Task Auto 使用示例集

## 快速参考

```bash
# 方式 1: 简化参数格式（推荐）⭐
/task_auto -link {url1,url2} -dir task_1_vla

# 方式 2: 交互式输入
/task_auto

# 方式 3: 命令行
bash scripts/run_task_auto_simple.sh -link {urls} -dir <dir>
```

## 实际使用案例

### 案例 1: 快速下载一批 arXiv 论文

**场景：** 看到几篇有趣的 arXiv 论文，想快速下载

```
/task_auto -link {https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324,https://arxiv.org/abs/2304.07193} -dir task_1_vla
```

**结果：**
```
task_1_vla/
├── arxiv-2312.14238/
│   ├── download_ref/2312.14238.pdf
│   └── .claude/SKILL.md
├── arxiv-2508.02324/
└── arxiv-2304.07193/
```

**用时：** 约 30 秒（3 篇论文）

---

### 案例 2: 系统性文献调研

**场景：** 做 VLA 模型文献综述，需要描述性文件夹名

```bash
bash scripts/run_task_auto_batch.sh task_1_vla \
  https://arxiv.org/abs/2312.14238 \
  https://arxiv.org/abs/2508.02324 \
  https://arxiv.org/abs/2304.07193
```

**结果：**
```
task_1_vla/
├── internvl3-scaling-vision-foundation/
├── qwen2-vl-large-vision-language/
└── dinov2-learning-robust-visual/
```

**优势：** 文件夹名称直观，便于浏览

---

### 案例 3: 追踪模型版本演进

**场景：** 追踪 InternVL 的多个版本

```bash
bash scripts/run_task_auto.sh https://arxiv.org/abs/2312.14238 InternVL3-v1 task_1_vla
bash scripts/run_task_auto.sh https://arxiv.org/abs/2401.12345 InternVL3-v2 task_1_vla
bash scripts/run_task_auto.sh https://arxiv.org/abs/2402.67890 InternVL3-Technical-Report task_1_vla
```

**结果：**
```
task_1_vla/
├── InternVL3-v1/
├── InternVL3-v2/
└── InternVL3-Technical-Report/
```

**优势：** 精确控制命名，版本清晰

---

### 案例 4: 混合使用不同任务目录

**场景：** 同时下载 VLA、Encoder、训练方法论文

```bash
# VLA 论文（简化格式）
bash scripts/run_task_auto_simple.sh \
  -link https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324 \
  -dir task_1_vla

# Encoder 论文（提取标题）
bash scripts/run_task_auto_batch.sh task_2_encoder \
  https://arxiv.org/abs/2304.07193 \
  https://arxiv.org/abs/2103.00020

# 训练方法（手动命名）
bash scripts/run_task_auto.sh https://arxiv.org/abs/2401.67890 LoRA-Training task_3_train_process
```

---

### 案例 5: 从文件批量处理

**场景：** 论文列表保存在文件中

创建 `vla_papers.txt`：
```
https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324,https://arxiv.org/abs/2304.07193
```

执行：
```bash
bash scripts/run_task_auto_simple.sh -link $(cat vla_papers.txt) -dir task_1_vla
```

---

### 案例 6: 下载后批量分析

**步骤 1：** 批量下载
```
/task_auto -link {url1,url2,url3} -dir task_1_vla
```

**步骤 2：** 让 Claude 批量分析
```
用户: 请分析 task_1_vla 目录下所有论文，每个都生成：
- analysis/after_read_paper.md（阅读笔记）
- analysis/analyse.html（架构图）

Claude: [遍历各个论文目录，逐个分析]
完成！已生成 3 篇论文的分析。
```

**步骤 3：** 生成对比表
```
用户: 生成这 3 篇论文的架构对比表

Claude: [生成对比表格]
```

---

## 命令行格式速查

### 简化参数格式

```bash
# 完整格式
bash scripts/run_task_auto_simple.sh -link {url1,url2,url3} -dir <task_dir>

# 不带花括号
bash scripts/run_task_auto_simple.sh -link url1,url2,url3 -dir <task_dir>

# 单个链接
bash scripts/run_task_auto_simple.sh -link url1 -dir <task_dir>

# 在 Claude Code 中
/task_auto -link {url1,url2} -dir task_1_vla
```

### 批量提取标题

```bash
bash scripts/run_task_auto_batch.sh <task_dir> <url1> <url2> <url3>
```

### 单个论文

```bash
bash scripts/run_task_auto.sh <url> <name> <task_dir>
```

---

## 常见组合技巧

### 技巧 1: 链式处理

```bash
# 下载 VLA 论文
bash scripts/run_task_auto_simple.sh -link {url1,url2} -dir task_1_vla

# 下载相关 Encoder 论文
bash scripts/run_task_auto_simple.sh -link {url3,url4} -dir task_2_encoder

# 下载训练方法论文
bash scripts/run_task_auto_simple.sh -link {url5} -dir task_3_train_process
```

### 技巧 2: 分类下载

```bash
# 创建不同的链接文件
cat > vla_papers.txt << EOF
https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324
EOF

cat > encoder_papers.txt << EOF
https://arxiv.org/abs/2304.07193,https://arxiv.org/abs/2103.00020
EOF

# 分别处理
bash scripts/run_task_auto_simple.sh -link $(cat vla_papers.txt) -dir task_1_vla
bash scripts/run_task_auto_simple.sh -link $(cat encoder_papers.txt) -dir task_2_encoder
```

### 技巧 3: 查看已下载论文

```bash
# 列出所有已下载的 PDF
find task_1_vla -name "*.pdf" -type f

# 查看待分析的论文
find task_1_vla -type d -name "analysis" | while read dir; do
  parent=$(dirname "$dir")
  if [ ! -f "$dir/after_read_paper.md" ]; then
    echo "待分析: $parent"
  fi
done
```

### 技巧 4: 快速预览

```bash
# 打开所有 PDF
open task_1_vla/*/download_ref/*.pdf

# 查看所有 SKILL.md
cat task_1_vla/*/.claude/SKILL.md
```

---

## 错误处理

### 下载失败重试

```bash
# 简化格式会自动跳过失败的链接
# 查看哪些成功，哪些失败
bash scripts/run_task_auto_simple.sh -link {url1,url2,url3} -dir task_1_vla

# 输出会显示：
# 成功: 2 篇
# 失败: 1 篇
```

### 文件夹名称冲突

```bash
# 自动添加序号后缀
# arxiv-2312.14238
# arxiv-2312.14238-2
# arxiv-2312.14238-3
```

---

## 性能对比

| 操作 | 简化格式 | 批量提取 | 单个论文 |
|------|---------|---------|---------|
| 3 篇论文 | ~30秒 | ~60秒 | ~30秒×3 |
| 10 篇论文 | ~2分钟 | ~5分钟 | ~2分钟×10 |

**结论：** 简化格式最快，适合日常使用 ⭐

---

## 最佳实践

1. **日常下载** → 使用简化参数格式
2. **文献综述** → 使用批量提取标题
3. **版本追踪** → 使用单个论文模式
4. **下载后** → 让 Claude 批量分析生成 md 和 html
5. **定期整理** → 清理不需要的论文目录

---

## 下一步

- 📖 完整指南：[task_auto_guide.md](task_auto_guide.md)
- 🚀 快速开始：[task_auto_quickstart.md](task_auto_quickstart.md)
- 🛠️ 脚本说明：[scripts/README.md](../scripts/README.md)
