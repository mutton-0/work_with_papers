# 参考资源管理指南

## 概述

本项目使用 `docs/references.yaml` 维护所有参考资源的列表，并使用 `scripts/verify_sources.py` 验证文献来源的真实性，防止AI幻觉。

## 文件说明

### references.yaml

**位置**: `docs/references.yaml`

**用途**:
- 维护所有任务的数据源
- 记录论文搜索引擎
- 管理官方仓库链接
- 追踪技术博客和会议

**结构**:
```yaml
task_1_vla:
  primary_sources:    # 主要数据源
  paper_sources:      # 论文搜索源
  model_repositories: # 模型仓库
  code_repositories:  # 代码仓库

task_2_encoder:
  official_repos:     # 官方仓库
  benchmarks:         # 基准测试
  paper_venues:       # 会议论文

task_3_train_process:
  official_docs:      # 官方文档
  tech_blogs:         # 技术博客
  paper_collections:  # 论文集合

common_tools:         # 通用工具
```

### verify_sources.py

**位置**: `scripts/verify_sources.py`

**用途**:
- 验证URL可访问性
- 检查arXiv ID真实性
- 验证GitHub仓库存在性
- 生成验证报告

## 使用方法

### 1. 查看参考资源

```bash
# 查看所有资源
cat docs/references.yaml

# 使用jq/yq查询特定资源（需要安装yq）
yq '.task_1_vla.primary_sources' docs/references.yaml
```

### 2. 添加新资源

编辑 `docs/references.yaml`，按照现有格式添加：

```yaml
- name: "新资源名称"
  url: "https://example.com"
  type: "资源类型"
  description: "简短描述"
  has_api: true          # 是否有API
  api_url: "API地址"     # 可选
  rate_limit: "限制"     # 可选
  status: "active"
  added: "2026-02-24"
```

**资源类型** (type):
- `leaderboard` - 排行榜
- `paper_repository` - 论文仓库
- `code_repository` - 代码仓库
- `model_hub` - 模型仓库
- `blog` - 技术博客
- `conference` - 学术会议
- `framework` - 训练框架
- `documentation` - 官方文档
- `tool` - 工具

**状态** (status):
- `active` - 活跃使用
- `deprecated` - 已废弃
- `inactive` - 不再更新

### 3. 验证文献来源

#### 验证单个文件
```bash
python scripts/verify_sources.py --file task_1_vla/No1_VLA/analysis/after_read_paper.md
```

#### 验证整个任务
```bash
python scripts/verify_sources.py --task task_1_vla
```

#### 验证所有任务
```bash
python scripts/verify_sources.py --all
```

#### 生成报告
```bash
python scripts/verify_sources.py --all --report docs/verification_report.md
```

### 4. 解读验证结果

**验证通过** ✓:
- URL返回200-399状态码
- arXiv ID存在且可查询
- GitHub仓库存在

**验证失败** ✗:
- URL不可访问（404, 500等）
- arXiv ID不存在
- GitHub仓库不存在
- 网络超时

**需要检查的情况**:
1. 新失败的链接 - 可能是AI幻觉
2. 大量失败 - 可能是网络问题
3. 特定来源失败 - 可能被封禁

### 5. 处理验证失败

当发现验证失败时：

1. **检查拼写错误**
   ```bash
   # 常见错误
   arxiv.org/abs/2010.1192  ❌  # ID位数错误
   arxiv.org/abs/2010.11929 ✓   # 正确格式
   ```

2. **确认资源存在**
   - 手动访问URL
   - 在arXiv搜索标题
   - 在GitHub搜索仓库名

3. **更新或删除**
   - 如果资源已迁移，更新URL
   - 如果是AI幻觉，删除该内容并标注

4. **添加备注**
   - 对无法验证的内容添加说明
   - 标注需要人工确认

## 工作流集成

### 论文下载后验证

在下载论文后立即验证：

```bash
# 1. 下载论文（手动或使用skill）
cd task_1_vla/No1_VLA

# 2. 验证来源
python ../../scripts/verify_sources.py --file analysis/after_read_paper.md
```

### 定期验证

建议定期运行全量验证：

```bash
# 每周验证一次
python scripts/verify_sources.py --all --report docs/verification_$(date +%Y%m%d).md
```

### Git Commit前验证

在提交前验证新增内容：

```bash
# 1. 验证
python scripts/verify_sources.py --all

# 2. 如果通过，再提交
git add .
git commit -m "Update: ..."
```

## 防止AI幻觉的最佳实践

### 1. 来源标注规范

在文档中明确标注来源：

```markdown
## 基本信息

- **论文**: [标题](https://arxiv.org/abs/2010.11929)
- **代码**: [GitHub仓库](https://github.com/org/repo)
- **模型**: [HuggingFace](https://huggingface.co/org/model)

⚠ 请验证以上链接的真实性
```

### 2. 可疑内容标记

遇到不确定的内容时：

```markdown
## 性能指标

> ⚠ 待验证: 以下数据来自AI生成，需要人工确认
> - ImageNet Acc: 88.5%
> - 来源: [需要补充]
```

### 3. 多重验证

对关键信息进行多重验证：

1. **验证脚本** - 自动检查URL
2. **手动访问** - 确认内容匹配
3. **交叉引用** - 在多个来源确认
4. **官方确认** - 查看官方文档

### 4. 版本追踪

记录文档的验证状态：

```markdown
---
最后验证: 2026-02-24
验证者: [Your Name]
验证状态: ✓ 已通过验证
---
```

### 5. 质量检查清单

每次完成文档后检查：

- [ ] 所有URL都是真实可访问的
- [ ] arXiv ID格式正确且论文存在
- [ ] GitHub仓库链接有效
- [ ] 论文标题与链接内容匹配
- [ ] 性能数据有明确来源
- [ ] 运行验证脚本并通过

## 常见问题

### Q: 为什么某些链接无法验证？

A: 可能原因：
- 网络连接问题
- 网站限制爬虫访问
- 临时服务器故障
- 需要登录才能访问

解决方案：手动访问确认

### Q: 如何处理需要登录的资源？

A:
- 在references.yaml中标注 `requires_auth: true`
- 跳过自动验证
- 依赖人工确认

### Q: 验证脚本运行很慢怎么办？

A:
- 使用缓存（脚本已实现）
- 只验证新增文件
- 减少验证频率

### Q: 如何验证论文内容与标题匹配？

A:
- 下载PDF后读取标题
- 与arXiv API返回的标题对比
- 人工抽查确认

## 高级用法

### 自定义验证规则

修改 `verify_sources.py` 添加自定义验证：

```python
def verify_custom_source(self, url: str):
    """自定义验证逻辑"""
    # 添加你的验证代码
    pass
```

### 集成CI/CD

在GitHub Actions中自动验证：

```yaml
name: Verify Sources
on: [push, pull_request]
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Install dependencies
        run: pip install requests pyyaml
      - name: Run verification
        run: python scripts/verify_sources.py --all
```

### 生成统计报告

```bash
# 生成带统计的报告
python scripts/verify_sources.py --all --report docs/stats.md

# 查看通过率
grep "通过率" docs/stats.md
```

## 资源维护计划

### 每周
- [ ] 验证新增的文献链接
- [ ] 检查是否有失效链接
- [ ] 更新references.yaml

### 每月
- [ ] 运行全量验证
- [ ] 生成验证报告
- [ ] 清理失效资源

### 每季度
- [ ] 审查所有资源的活跃度
- [ ] 更新status字段
- [ ] 添加新发现的优质资源

## 相关文档

- [references.yaml](references.yaml) - 参考资源列表
- [verify_sources.py](../scripts/verify_sources.py) - 验证脚本
- [conversation_history.md](conversation_history.md) - 对话记录

---

最后更新: 2026-02-24
