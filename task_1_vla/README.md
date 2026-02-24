# Task 1: VLA模型前沿追踪

## 任务概述

本任务追踪HuggingFace Open VLM Leaderboard上排名前5的VLA (Vision-Language-Action) 模型，自动下载、分析其论文和代码，并生成结构化的分析文档。

## 数据源

**主排行榜**: https://huggingface.co/spaces/opencompass/open_vlm_leaderboard

**评测工具**: https://github.com/open-compass/VLMEvalKit

VLMEvalKit是一个开源的多模态大模型评测工具，支持多种VLM基准测试。

## 目录结构

```
task_1_vla/
├── .claude/
│   ├── download/SKILL.md      # 论文下载skill
│   ├── read/SKILL.md          # 论文阅读skill
│   └── draw/SKILL.md          # 流程图绘制skill
├── No1_{VLA_Name}/            # 排名第1的VLA
│   ├── .claude/
│   │   └── SKILL.md           # 该VLA的执行指导
│   ├── download_ref/          # 论文PDF存储
│   │   ├── {paper1}.pdf
│   │   └── {paper2}.pdf
│   └── analysis/              # 分析结果
│       ├── after_read_paper.md    # 阅读笔记
│       └── analyse.html           # 架构流程图
├── No2_{VLA_Name}/            # 排名第2的VLA
├── No3_{VLA_Name}/            # 排名第3的VLA
├── No4_{VLA_Name}/            # 排名第4的VLA
├── No5_{VLA_Name}/            # 排名第5的VLA
├── scripts/                   # 自动化脚本
│   ├── fetch_leaderboard.py   # 获取排行榜数据
│   ├── process_all_vlas.sh    # 批量处理所有VLA
│   └── utils.py               # 工具函数
├── config.yaml                # 配置文件
├── status.json                # 执行状态
└── README.md                  # 本文件
```

## 工作流程

### 1. 获取排行榜 (自动)

```bash
cd /mnt/data/styspace/work_with_paper/task_1_vla
python scripts/fetch_leaderboard.py
```

**功能**:
- 从HuggingFace Space获取最新排行榜数据
- 提取Top 5模型的名称、排名、性能指标
- 为每个VLA创建 `No{rank}_{name}/` 目录
- 生成status.json记录状态

**输出**:
```json
{
  "last_update": "2026-02-24T10:30:00",
  "vlas": [
    {
      "rank": 1,
      "name": "InternVL3-78B",
      "folder": "No1_InternVL3-78B",
      "score": 85.3,
      "status": "pending"
    },
    ...
  ]
}
```

### 2. 搜索和下载论文 (自动)

对每个VLA执行:

```bash
# 方式1: 使用Claude Code (推荐)
cd No1_InternVL3-78B
# 按照 .claude/SKILL.md 的指导执行

# 方式2: 手动下载
# 1. 联网搜索VLA官方论文
# 2. 下载到 download_ref/
```

**搜索策略**:
1. 在arXiv搜索模型名称
2. 在GitHub搜索官方仓库
3. 在HuggingFace Model Card查找论文链接
4. 在Google Scholar搜索相关文献

### 3. 分析论文 (自动)

对下载的每篇论文执行:

```bash
# 在VLA目录下执行
# 1. 使用read skill生成阅读笔记
# 2. 使用draw skill生成架构图
```

**输出**:
- `analysis/after_read_paper.md`: 结构化的论文笔记
  - 核心创新点
  - 模型架构详解
  - 训练方法
  - 实验结果
  - 关键技术细节

- `analysis/analyse.html`: 交互式架构流程图
  - Mermaid流程图
  - 维度标注
  - 模块说明
  - 数据流分析

### 4. 批量处理 (自动)

处理所有Top 5 VLA:

```bash
bash scripts/process_all_vlas.sh
```

**执行逻辑**:
```bash
for vla_dir in No*_*/; do
    cd "$vla_dir"

    # 执行该VLA的SKILL.md指导
    # 1. 下载论文
    # 2. 阅读分析
    # 3. 绘制流程图

    cd ..
done
```

## 配置说明

### config.yaml

```yaml
# VLA追踪配置
leaderboard:
  url: "https://huggingface.co/spaces/opencompass/open_vlm_leaderboard"
  top_n: 5  # 追踪前N个模型

search:
  sources:
    - arxiv
    - github
    - huggingface
    - scholar

  max_papers: 3  # 每个VLA最多下载论文数

download:
  save_dir: "download_ref"
  auto_rename: true

analysis:
  output_dir: "analysis"
  generate_html: true
  include_flowchart: true

update:
  frequency: "daily"  # daily, weekly, manual
  check_new_versions: true
```

## Skills使用说明

### 下载论文 (download/SKILL.md)

从arXiv或其他来源下载VLA相关论文。

**使用方式**:
```bash
# 在对应VLA目录下
cd No1_InternVL3-78B
# 执行下载skill，指定arXiv ID或URL
```

**参考**: `.claude/download/SKILL.md`

### 阅读论文 (read/SKILL.md)

深度阅读PDF并生成结构化笔记。

**重点关注**:
- VLA模型架构 (Vision, Language, Action三个模块)
- 多模态融合方式
- 训练策略和数据集
- 性能指标和对比

**输出**: `analysis/after_read_paper.md`

**参考**: `.claude/read/SKILL.md`

### 绘制流程图 (draw/SKILL.md)

根据论文绘制VLA模型的架构流程图。

**关键要素**:
- Vision Encoder结构
- Language Model结构
- Action Decoder结构
- 多模态对齐机制
- 输入输出维度标注

**输出**: `analysis/analyse.html`

**参考**: `.claude/draw/SKILL.md`

## 执行示例

### 完整执行一个VLA

```bash
cd /mnt/data/styspace/work_with_paper/task_1_vla

# 1. 确保目录存在
ls No1_InternVL3-78B/

# 2. 进入VLA目录
cd No1_InternVL3-78B/

# 3. 查看执行指导
cat .claude/SKILL.md

# 4. 按照SKILL.md执行
# - 搜索并下载论文到 download_ref/
# - 使用read skill分析论文
# - 使用draw skill生成流程图

# 5. 检查输出
ls analysis/
# 应该看到:
# - after_read_paper.md
# - analyse.html
```

### 查看进展

```bash
cd /mnt/data/styspace/work_with_paper/task_1_vla

# 查看所有VLA状态
cat status.json

# 生成摘要
python scripts/generate_summary.py > summary.md
```

## 术语规范

参考项目主CLAUDE.md中的VLA相关术语规范:

- Vision-Language-Action (VLA) → 视觉-语言-动作模型
- Multi-Modal Fusion → 多模态融合
- Vision Encoder → 视觉编码器
- Language Model → 语言模型
- Action Decoder → 动作解码器
- Policy Learning → 策略学习
- Embodied AI → 具身智能

## 更新策略

### 自动更新

设置cron定时任务:
```bash
# 每天10:00更新
0 10 * * * cd /mnt/data/styspace/work_with_paper/task_1_vla && python scripts/fetch_leaderboard.py && bash scripts/process_all_vlas.sh
```

### 手动更新

```bash
cd /mnt/data/styspace/work_with_paper/task_1_vla

# 1. 获取最新排行榜
python scripts/fetch_leaderboard.py

# 2. 检查是否有新VLA或排名变化
git diff status.json

# 3. 处理新的或更新的VLA
bash scripts/process_all_vlas.sh

# 4. 提交变更
git add .
git commit -m "Update VLA leaderboard - $(date +%Y-%m-%d)"
```

## 故障排查

### 问题1: 排行榜抓取失败

**可能原因**:
- 网络连接问题
- HuggingFace Space结构变化
- API限制

**解决方案**:
```bash
# 手动访问检查页面结构
curl -L "https://huggingface.co/spaces/opencompass/open_vlm_leaderboard"

# 查看日志
cat logs/fetch_leaderboard.log
```

### 问题2: 论文下载失败

**可能原因**:
- arXiv访问受限
- 论文未公开
- 文件名冲突

**解决方案**:
- 使用代理访问arXiv
- 手动从官方仓库获取论文
- 检查download_ref/目录权限

### 问题3: 分析生成不完整

**可能原因**:
- PDF文件损坏
- Python依赖缺失
- 内存不足

**解决方案**:
```bash
# 验证PDF完整性
pdfinfo download_ref/paper.pdf

# 检查依赖
pip install -r requirements.txt

# 查看错误日志
tail -f logs/analysis.log
```

## 输出规范

### 阅读笔记格式 (after_read_paper.md)

```markdown
# {VLA名称} - 论文阅读笔记

## 基本信息
- 论文标题: ...
- 作者: ...
- 机构: ...
- 发表时间: ...
- arXiv: ...
- GitHub: ...

## 核心创新点
1. ...
2. ...
3. ...

## 模型架构
### Vision Encoder
- 架构: ...
- 输入维度: ...
- 输出维度: ...

### Language Model
- 基座模型: ...
- 参数量: ...

### Action Decoder
- 类型: ...
- 输出空间: ...

### 多模态融合
- 对齐方式: ...
- 注意力机制: ...

## 训练方法
### 数据集
- ...

### 训练策略
- ...

### 损失函数
- ...

## 实验结果
### 基准测试
- ...

### 消融实验
- ...

## 关键技术细节
- ...

## 代码实现
- 官方仓库: ...
- 关键模块: ...

## 参考文献
- ...
```

### 流程图要求 (analyse.html)

- 使用Mermaid绘制
- 清晰标注维度
- 包含三大模块: Vision, Language, Action
- 标注关键参数: 层数、隐藏维度、头数等
- 不使用emoji
- 响应式设计，适合浏览器查看

## 扩展功能

### 添加新VLA

如果想手动添加一个VLA:

```bash
# 1. 创建目录
mkdir -p No6_NewVLA/{download_ref,analysis,.claude}

# 2. 复制SKILL模板
cp No1_*/. claude/SKILL.md No6_NewVLA/.claude/

# 3. 修改配置
vim No6_NewVLA/.claude/SKILL.md

# 4. 执行分析
cd No6_NewVLA
# 按照SKILL.md执行
```

### 对比分析

生成多个VLA的对比文档:

```bash
python scripts/compare_vlas.py --output vla_comparison.md
```

输出包含:
- 性能对比表
- 架构对比
- 参数量对比
- 优劣势分析

## 最佳实践

1. **定期更新**: 建议每周执行一次完整更新
2. **版本控制**: 每次更新创建git commit
3. **文档完整**: 确保每个VLA都有完整的分析文档
4. **术语统一**: 严格遵循主CLAUDE.md的术语规范
5. **代码复用**: 新VLA复用现有的SKILL.md模板

## 相关资源

- VLMEvalKit: https://github.com/open-compass/VLMEvalKit
- Open VLM Leaderboard: https://huggingface.co/spaces/opencompass/open_vlm_leaderboard
- arXiv: https://arxiv.org
- Papers with Code: https://paperswithcode.com/task/vision-language-action

最后更新: 2026-02-24
