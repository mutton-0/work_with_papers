# Scripts 使用说明

本目录包含项目的所有执行脚本。

## 核心脚本

### 主执行脚本

#### run_all.sh
执行所有任务（Task 1/2/3）

```bash
bash scripts/run_all.sh
```

#### run_task1.sh, run_task2.sh, run_task3.sh
执行单个任务

```bash
bash scripts/run_task1.sh  # VLA 追踪
bash scripts/run_task2.sh  # Encoder 追踪
bash scripts/run_task3.sh  # 训练流程追踪
```

#### interactive_run.sh
交互式任务选择

```bash
bash scripts/interactive_run.sh
```

### 自动论文分析脚本

#### run_task_auto_simple.sh - 简化参数格式（推荐）⭐

使用命令行参数格式批量处理论文，文件夹名称为 arxiv-ID，速度最快。

**用法：**
```bash
bash scripts/run_task_auto_simple.sh -link {url1,url2,url3} -dir <task_dir>
```

**参数：**
- `-link`: PDF 链接列表，用逗号分隔，可以用花括号包裹
- `-dir`: 目标任务目录

**示例：**
```bash
# 带花括号
bash scripts/run_task_auto_simple.sh \
  -link {https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324} \
  -dir task_1_vla

# 不带花括号
bash scripts/run_task_auto_simple.sh \
  -link https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324 \
  -dir task_1_vla

# 单个链接
bash scripts/run_task_auto_simple.sh \
  -link https://arxiv.org/abs/2312.14238 \
  -dir task_1_vla
```

**生成结构：**
```
task_1_vla/
├── arxiv-2312.14238/
│   ├── .claude/SKILL.md
│   ├── download_ref/2312.14238.pdf
│   └── analysis/
└── arxiv-2508.02324/
    ├── .claude/SKILL.md
    ├── download_ref/2508.02324.pdf
    └── analysis/
```

**命名规则：**
- arXiv 链接 → `arxiv-<arxiv-id>`
- 其他 PDF URL → 从 URL 提取文件名
- 限制长度 50 字符

**优势：**
- ⚡ 最快速度（无需 API 调用）
- 🎯 一行命令搞定
- 📝 文件夹名称简洁

---

#### run_task_auto.sh - 单个论文处理

处理单个论文，手动指定文件夹名称。

**用法：**
```bash
bash scripts/run_task_auto.sh <pdf_url> <model_name> <task_dir>
```

**参数：**
- `pdf_url`: PDF 链接（arXiv 或直接 PDF URL）
- `model_name`: 文件夹名称（如：InternVL3-78B）
- `task_dir`: 目标任务目录（task_1_vla/task_2_encoder/task_3_train_process）

**示例：**
```bash
bash scripts/run_task_auto.sh \
  https://arxiv.org/abs/2312.14238 \
  InternVL3-78B \
  task_1_vla
```

**生成结构：**
```
task_1_vla/InternVL3-78B/
├── .claude/SKILL.md
├── download_ref/2312.14238.pdf
└── analysis/
```

---

#### run_task_auto_batch.sh - 批量论文处理

批量处理多个论文，自动提取标题关键词作为文件夹名称。

**用法：**
```bash
bash scripts/run_task_auto_batch.sh <task_dir> <pdf_url1> [pdf_url2] [pdf_url3] ...
```

**参数：**
- `task_dir`: 目标任务目录
- `pdf_url1...`: 一个或多个 PDF 链接

**示例：**
```bash
bash scripts/run_task_auto_batch.sh task_1_vla \
  https://arxiv.org/abs/2312.14238 \
  https://arxiv.org/abs/2508.02324 \
  https://arxiv.org/abs/2304.07193
```

**生成结构：**
```
task_1_vla/
├── internvl3-scaling-vision-foundation/
│   ├── .claude/SKILL.md
│   ├── download_ref/2312.14238.pdf
│   └── analysis/
├── qwen2-vl-large-vision-language/
│   ├── .claude/SKILL.md
│   ├── download_ref/2508.02324.pdf
│   └── analysis/
└── dinov2-learning-robust-visual/
    ├── .claude/SKILL.md
    ├── download_ref/2304.07193.pdf
    └── analysis/
```

**自动命名规则：**
1. 从 arXiv API 获取论文标题
2. 提取 3-4 个关键词
3. 过滤停用词（a, the, and, for, in, etc.）
4. 用连字符连接
5. 限制长度 50 字符

**命名示例：**
- "InternVL3: Scaling up Vision Foundation Models" → `internvl3-scaling-vision-foundation`
- "CLIP: Learning Transferable Visual Models" → `clip-learning-transferable-visual`
- "DINOv2: Learning Robust Visual Features" → `dinov2-learning-robust-visual`

---

### 工具脚本

#### check_status.py
检查所有任务的执行状态

```bash
python3 scripts/check_status.py
```

#### verify_sources.py
验证下载源和依赖

```bash
python3 scripts/verify_sources.py
```

## 三种脚本对比

| 特性 | 简化参数 ⭐ | 批量提取标题 | 单个论文 |
|------|-----------|------------|---------|
| **脚本** | run_task_auto_simple.sh | run_task_auto_batch.sh | run_task_auto.sh |
| **链接数量** | 1 个或多个 | 1 个或多个 | 1 个 |
| **命名方式** | arxiv-ID | 提取标题关键词 | 手动指定 |
| **API 调用** | 否 | 是 | 可选 |
| **处理速度** | ⚡ 最快 | 🐢 稍慢 | ⚡ 快 |
| **参数格式** | `-link {urls} -dir dir` | `<dir> <urls...>` | `<url> <name> <dir>` |
| **适用场景** | arXiv 批量下载 | 文献调研 | 精确控制命名 |

### 推荐使用场景

**简化参数格式** - 日常使用推荐 ⭐
- 快速批量下载 arXiv 论文
- 不在意文件夹名称描述性
- 需要最快处理速度

**批量提取标题** - 文献调研
- 需要通过文件夹名了解论文内容
- 做系统性文献综述
- 愿意等待 API 调用

**单个论文** - 精确追踪
- 特定模型版本追踪
- 需要自定义命名格式
- 只处理一篇论文

## 使用建议

### 场景 1: 快速批量下载 arXiv 论文（推荐）⭐

使用**简化参数格式**，最快速度：

```bash
bash scripts/run_task_auto_simple.sh \
  -link {https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324,https://arxiv.org/abs/2304.07193} \
  -dir task_1_vla
```

生成：
- `task_1_vla/arxiv-2312.14238/`
- `task_1_vla/arxiv-2508.02324/`
- `task_1_vla/arxiv-2304.07193/`

### 场景 2: 文献调研（需要描述性名称）

使用**批量提取标题**，自动提取关键词：

```bash
bash scripts/run_task_auto_batch.sh task_1_vla \
  https://arxiv.org/abs/2312.14238 \
  https://arxiv.org/abs/2508.02324 \
  https://arxiv.org/abs/2304.07193
```

生成：
- `task_1_vla/internvl3-scaling-vision-foundation/`
- `task_1_vla/qwen2-vl-large-vision-language/`
- `task_1_vla/dinov2-learning-robust-visual/`

### 场景 3: 追踪特定模型的版本

使用**单个模式**，手动指定版本号：

```bash
bash scripts/run_task_auto.sh https://arxiv.org/abs/2312.14238 InternVL3-v1 task_1_vla
bash scripts/run_task_auto.sh https://arxiv.org/abs/2401.12345 InternVL3-v2 task_1_vla
bash scripts/run_task_auto.sh https://arxiv.org/abs/2402.67890 InternVL3-v3 task_1_vla
```

### 场景 4: 从文件批量读取

创建 `papers.txt`：
```
https://arxiv.org/abs/2312.14238,https://arxiv.org/abs/2508.02324,https://arxiv.org/abs/2304.07193
```

执行（简化格式）：
```bash
bash scripts/run_task_auto_simple.sh -link $(cat papers.txt) -dir task_1_vla
```

## 依赖要求

### 必需
- `bash` - 脚本执行
- `curl` - PDF 下载
- `grep`, `sed`, `awk` - 文本处理

### 可选
- `pdftotext` - 提取 PDF 文本（用于获取标题）
- `python3` - 某些脚本需要

### 安装 pdftotext (macOS)

```bash
brew install poppler
```

## 网络要求

- **arXiv API**: 用于获取论文元数据
- **arXiv PDF**: 用于下载 PDF 文件
- **速率限制**: 批量下载时自动添加 1 秒延迟

## 错误处理

### 下载失败
- 自动跳过，继续处理其他论文
- 记录失败的 URL
- 显示成功/失败统计

### 文件夹冲突
- 自动检测已存在的文件夹
- 添加序号后缀（-2, -3, ...）

### 标题提取失败
- 使用 arXiv ID 作为文件夹名称
- 继续执行下载流程

## 输出日志

所有脚本使用颜色标记：
- 🔵 **蓝色 [INFO]**: 信息提示
- 🟢 **绿色 [SUCCESS]**: 成功完成
- 🟡 **黄色 [WARNING]**: 警告信息
- 🔴 **红色 [ERROR]**: 错误信息

## 相关文档

- [Task Auto 快速开始](../docs/task_auto_quickstart.md)
- [Task Auto 完整指南](../docs/task_auto_guide.md)
- [项目总览](../.claude/CLAUDE.md)

## 路径说明

所有脚本使用**相对路径**，自动计算项目根目录：

```bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
```

可以从任何位置调用脚本。
