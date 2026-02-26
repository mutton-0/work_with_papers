# Task 1: VLA模型前沿追踪

## 任务概述

本任务追踪HuggingFace Open VLM Leaderboard上排名前5的VLA (Vision-Language-Action) 模型，自动下载、分析其论文和代码，并生成结构化的分析文档。

## 数据源

**主排行榜**: https://huggingface.co/spaces/opencompass/open_vlm_leaderboard

**评测工具**: https://github.com/open-compass/VLMEvalKit

VLMEvalKit是一个开源的多模态大模型评测工具，支持多种VLM基准测试。

**参考知识库**: 更多 VLA 相关资源（排行榜、论文源、模型仓库、基准测试等）详见 `docs/references.yaml` 中的 `task_1_vla` 部分。知识库中所有资源默认为 active 状态，可直接使用。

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

### 2. 批量下载和分析论文 (自动) ⭐

**推荐方式：使用 task_auto skill 批量处理**

```bash
# 一次性处理 Top 5 VLA 的所有论文
/task_auto -link {
  https://arxiv.org/abs/XXXX.XXXXX,  # No1 VLA 论文
  https://arxiv.org/abs/YYYY.YYYYY,  # No2 VLA 论文
  https://arxiv.org/abs/ZZZZ.ZZZZZ,  # No3 VLA 论文
  https://arxiv.org/abs/AAAA.AAAAA,  # No4 VLA 论文
  https://arxiv.org/abs/BBBB.BBBBB   # No5 VLA 论文
} -dir task_1_vla
```

**task_auto 自动完成**:
- ✅ 下载所有论文 PDF
- ✅ 生成中文阅读笔记（`analysis/after_read_paper.md`）
- ✅ 生成中文架构流程图（`analysis/analyse.html`）
- ✅ 公式符合飞书格式（无空格）
- ✅ 论文标题验证
- ✅ 质量保证检查

**备用方式：逐个处理**

```bash
# 单独处理某个 VLA
/task_auto -link {https://arxiv.org/abs/XXXX.XXXXX} -dir task_1_vla
```

**搜索论文链接策略**:
1. 在arXiv搜索模型名称
2. 在GitHub搜索官方仓库
3. 在HuggingFace Model Card查找论文链接
4. 在Google Scholar搜索相关文献

### 3. VLA 特定分析 (手动/半自动)

在 task_auto 生成的标准分析基础上，补充 VLA 领域特定内容:

```bash
# 针对每个 VLA，补充以下分析
cd No1_InternVL3-78B/analysis
```

**VLA 特定分析内容**:
- VLA 排行榜性能数据对比
- 与其他 Top 5 VLA 的架构差异
- 在具身智能基准测试上的特点
- 适用于机器人任务的场景分析
- 技术亮点和创新点提炼

**task_auto 已生成的标准内容**:
- `analysis/after_read_paper.md`: 中文结构化论文笔记（飞书格式）
  - 1. 核心贡献
  - 2. 模型架构（详细参数和维度）
  - 3. 训练细节
  - 4. 实验结果
  - 5. 技术洞察
  - 6. 实现建议
  - 7. 总结与启示

- `analysis/analyse.html`: 中文交互式架构流程图
  - Mermaid 流程图（节点标签中文化）
  - 维度标注
  - 模块说明
  - 数据流分析

### 4. 更新状态和汇总 (半自动)

```bash
# 更新 status.json
python scripts/update_status.py

# 生成 Top 5 对比表
python scripts/generate_comparison.py
```

**汇总内容**:
- Top 5 VLA 性能对比表
- 各模型的架构特点总结
- 在各基准测试上的排名
- 推荐使用场景分析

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

## Skills 使用说明

### ⭐ 推荐：使用 task_auto (Base Skill)

**统一论文分析入口**：`/task_auto`

**功能**:
- 论文下载（单个/批量）
- 中文阅读笔记生成（飞书公式格式）
- 中文 HTML 架构流程图
- 论文标题验证
- 质量保证

**使用方式**:
```bash
# 批量处理（推荐）
/task_auto -link {url1,url2,url3} -dir task_1_vla

# 单个处理
/task_auto -link {url} -dir task_1_vla
```

**详细文档**: `.claude/skills/task_auto/SKILL.md`

---

### 📦 历史 Skills（已被 task_auto 替代）

以下 skills 已整合到 `task_auto` 中，建议直接使用 `task_auto`：

#### download/SKILL.md ⚠️ 已弃用
- 功能：下载论文 PDF
- **替代方案**: 使用 `/task_auto` 自动下载

#### read/SKILL.md ⚠️ 已弃用
- 功能：生成阅读笔记
- **替代方案**: 使用 `/task_auto` 自动生成中文笔记（飞书格式）

#### draw/SKILL.md ⚠️ 已弃用
- 功能：绘制架构流程图
- **替代方案**: 使用 `/task_auto` 自动生成中文 HTML 流程图

---

### VLA 领域特定分析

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

## Skill 架构说明

本任务采用 **Base Skill + Task-Specific Skills** 架构：
- **Base Skill** (`task_auto`): 提供统一的论文分析能力
- **Task-Specific** (task1): 专注 VLA 领域特定逻辑

详见 `.claude/CLAUDE.md` 中的 "Skill 架构设计" 章节。

最后更新: 2026-02-26
