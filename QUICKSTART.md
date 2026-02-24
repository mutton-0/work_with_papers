# 快速开始指南

欢迎使用VLA/Encoder前沿追踪系统！本指南将帮助你快速上手。

## 1. 安装依赖

```bash
cd /mnt/data/styspace/work_with_paper

# 安装Python依赖
pip install -r requirements.txt
```

## 2. 查看项目结构

```bash
# 查看总体指导
cat .claude/CLAUDE.md

# 查看主执行入口
cat run.md

# 查看各任务说明
cat task_1_vla/README.md
cat task_2_encoder/README.md
cat task_3_train_process/README.md
```

## 3. 执行任务

### Task 1: VLA模型追踪

```bash
cd task_1_vla

# 步骤1: 获取排行榜Top 5
python scripts/fetch_leaderboard.py

# 步骤2: 查看生成的VLA目录
ls -d No*_*/

# 步骤3: 处理单个VLA（示例）
cd No1_InternVL3-78B

# 3.1 查看执行指导
cat .claude/SKILL.md

# 3.2 下载论文到 download_ref/
# (需要手动或使用Claude Code执行)

# 3.3 分析论文并生成文档
# (使用read和draw skills，生成到analysis/)

# 步骤4: 验证来源
cd ../..
python scripts/verify_sources.py --task task_1_vla
```

### Task 2: Encoder架构追踪

```bash
cd task_2_encoder

# 查看README了解追踪的encoder列表
cat README.md

# 查看执行指导
cat .claude/SKILL.md

# 创建encoder目录（示例）
mkdir -p encoders/clip_variants/CLIP/{papers,analysis,code}

# 添加论文和分析
# (按照README中的标准结构)
```

### Task 3: 训练流程追踪

```bash
cd task_3_train_process

# 查看README了解关注领域
cat README.md

# 查看执行指导
cat .claude/SKILL.md

# 创建技术文档（示例）
# papers/peft/lora_paper.pdf
# techniques/lora.md
```

## 4. 使用参考资源

### 查看资源列表

```bash
# 查看所有资源
cat docs/references.yaml

# 查看特定任务的资源（需要yq）
yq '.task_1_vla.primary_sources' docs/references.yaml
```

### 添加新资源

编辑 `docs/references.yaml`:

```yaml
task_1_vla:
  paper_sources:
    - name: "新搜索引擎"
      url: "https://example.com"
      type: "paper_repository"
      description: "描述"
      status: "active"
      added: "2026-02-24"
```

详细指南: `cat docs/references_guide.md`

## 5. 验证文献来源

### 验证所有任务

```bash
# 运行验证
python scripts/verify_sources.py --all

# 生成报告
python scripts/verify_sources.py --all --report docs/verification_report.md

# 查看报告
cat docs/verification_report.md
```

### 验证单个文件

```bash
python scripts/verify_sources.py --file task_1_vla/No1_VLA/analysis/after_read_paper.md
```

### 验证单个任务

```bash
python scripts/verify_sources.py --task task_1_vla
```

## 6. 检查状态

```bash
# 查看所有任务状态
python scripts/check_status.py
```

输出示例：
```
============================================================
任务执行状态
============================================================

[Task 1: VLA模型追踪]
------------------------------------------------------------
  最后更新: 2026-02-24 10:30
  ✓ VLA处理: 5/5

[Task 2: Encoder架构追踪]
------------------------------------------------------------
  最后更新: 2026-02-23 18:00
  Encoder数量: 8
  对比表: ✓

[Task 3: 训练流程追踪]
------------------------------------------------------------
  最后更新: 2026-02-23 18:00
  最佳实践: ✓
  技术文档: 12篇
============================================================
```

## 7. Git工作流

### 提交更新

```bash
# 1. 验证来源（重要！）
python scripts/verify_sources.py --all

# 2. 查看变更
git status
git diff

# 3. 提交
git add .
git commit -m "Update: 添加新VLA分析 - $(date +%Y-%m-%d)"

# 4. 推送（可选）
git push
```

### 创建功能分支

```bash
# 创建分支
git checkout -b feature/add-new-encoder

# 开发...

# 合并回主分支
git checkout master
git merge feature/add-new-encoder
```

## 8. 常用命令速查

```bash
# 查看项目总览
cat README.md

# 查看执行入口
cat run.md

# 查看术语规范
cat .claude/CLAUDE.md

# 检查任务状态
python scripts/check_status.py

# 验证所有来源
python scripts/verify_sources.py --all

# 查看参考资源
cat docs/references.yaml

# 查看对话记录
cat docs/conversation_history.md

# 查看变更日志
cat docs/changelog.md
```

## 9. 防止AI幻觉

### 工作流程

1. **完成文档** - 按照模板编写文档
2. **标注来源** - 明确论文、代码、数据来源
3. **运行验证** - `python scripts/verify_sources.py`
4. **人工复核** - 手动访问关键链接
5. **提交代码** - 验证通过后再提交

### 质量检查清单

完成文档后检查：
- [ ] 所有URL都是真实可访问的
- [ ] arXiv ID格式正确且论文存在
- [ ] GitHub仓库链接有效
- [ ] 论文标题与链接内容匹配
- [ ] 性能数据有明确来源
- [ ] 运行 `verify_sources.py` 并通过
- [ ] 人工抽查重要链接

## 10. 获取帮助

### 查看文档

```bash
# 主文档
cat README.md
cat run.md
cat .claude/CLAUDE.md

# 任务文档
cat task_*/README.md

# 指南文档
cat docs/references_guide.md
```

### 查看示例

```bash
# 查看现有的SKILL.md作为模板
cat task_1_vla/.claude/read/SKILL.md
cat task_1_vla/.claude/download/SKILL.md
cat task_1_vla/.claude/draw/SKILL.md
```

### 脚本帮助

```bash
# 查看脚本帮助
python scripts/verify_sources.py --help
python scripts/check_status.py --help
python task_1_vla/scripts/fetch_leaderboard.py --help
```

## 11. 下一步

1. **熟悉项目** - 阅读各个README文档
2. **初始化Task 1** - 运行 `fetch_leaderboard.py` 获取VLA列表
3. **添加资源** - 在 `references.yaml` 中添加你需要的资源
4. **开始分析** - 选择一个VLA或Encoder开始深入分析
5. **验证来源** - 养成运行 `verify_sources.py` 的习惯

## 12. 常见问题

**Q: 脚本提示缺少依赖？**
```bash
A: pip install -r requirements.txt
```

**Q: 如何保存对话记录？**
```bash
A: 编辑 docs/conversation_history.md
```

**Q: 如何添加新的参考网站？**
```bash
A: 编辑 docs/references.yaml，参考现有格式
```

**Q: 验证脚本运行失败？**
```bash
A: 检查网络连接，或手动访问失败的链接确认
```

**Q: 如何自定义任务？**
```bash
A: 参考现有task的结构，创建新的task_N目录
```

---

## 总结

完整工作流程：

1. **安装** → `pip install -r requirements.txt`
2. **查看** → 阅读README和相关文档
3. **初始化** → 运行 `fetch_leaderboard.py`
4. **执行** → 按照SKILL.md指导完成分析
5. **验证** → 运行 `verify_sources.py`
6. **提交** → Git commit并push

祝使用愉快！🚀

---

最后更新: 2026-02-24
