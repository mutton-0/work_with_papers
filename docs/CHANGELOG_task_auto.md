# Task Auto 更新日志

## v3.0 - 2026-02-25: 简化参数格式

### 🎉 新功能

#### 简化参数格式 ⭐

新增最快速的批量处理方式：

```bash
/task_auto -link {url1,url2,url3} -dir task_1_vla
```

**特点：**
- ✅ 一行命令搞定
- ✅ 文件夹名称为 `arxiv-<id>`
- ✅ 无需 API 调用（最快速度）
- ✅ 支持花括号包裹链接

**新增脚本：**
- `scripts/run_task_auto_simple.sh`

**命名规则：**
- arXiv 链接 → `arxiv-2312.14238`
- 其他 PDF → 从 URL 提取文件名
- 自动限制长度 50 字符
- 重复时添加序号后缀

### 📖 文档更新

- ✅ 更新 [.claude/skills/task_auto/SKILL.md]
- ✅ 更新 [docs/task_auto_guide.md]
- ✅ 更新 [docs/task_auto_quickstart.md]
- ✅ 更新 [scripts/README.md]
- ✅ 新增 [docs/task_auto_examples.md]

### 🔄 三种模式对比

| 模式 | 脚本 | 命名 | 速度 | 适用场景 |
|------|------|------|------|---------|
| **简化参数** ⭐ | run_task_auto_simple.sh | arxiv-ID | ⚡ 最快 | arXiv 批量下载 |
| **批量提取** | run_task_auto_batch.sh | 标题关键词 | 🐢 较慢 | 文献调研 |
| **单个精确** | run_task_auto.sh | 手动指定 | ⚡ 快 | 版本追踪 |

### 💡 使用建议

**日常使用** → 简化参数格式
```
/task_auto -link {urls} -dir task_1_vla
```

**文献调研** → 批量提取标题
```
需要描述性文件夹名称时使用
```

**版本追踪** → 单个精确模式
```
需要自定义命名（如 Model-v2）时使用
```

---

## v2.0 - 2026-02-25: 批量处理支持

### 🎉 新功能

#### 批量自动命名

新增从论文标题提取关键词作为文件夹名称：

**新增脚本：**
- `scripts/run_task_auto_batch.sh`

**命名示例：**
- "InternVL3: Scaling up Vision Foundation Models"
  → `internvl3-scaling-vision-foundation`
- "CLIP: Learning Transferable Visual Models"
  → `clip-learning-transferable-visual`

**特点：**
- 自动从 arXiv API 获取标题
- 智能过滤停用词
- 提取 3-4 个关键词
- 限制长度 50 字符

### 📖 文档

- ✅ 新增 [docs/task_auto_guide.md]
- ✅ 新增 [docs/task_auto_quickstart.md]

---

## v1.0 - 2026-02-25: 初始版本

### 🎉 新功能

#### 基础论文处理

**新增脚本：**
- `scripts/run_task_auto.sh`

**功能：**
- 支持 arXiv 和直接 PDF URL
- 自动创建目录结构
- 生成分析指导文件（SKILL.md）
- 手动指定文件夹名称

### 🔧 修复

- ✅ 修复所有 skills 的路径问题（使用相对路径）
- ✅ 修复 `scripts/run_all.sh` 的全局路径

**修改的文件：**
- `scripts/run_all.sh`
- `.claude/skills/task1/SKILL.md`
- `.claude/skills/task2/SKILL.md`
- `.claude/skills/task3/SKILL.md`
- `.claude/skills/run-all/SKILL.md`
- `.claude/skills/check-status/SKILL.md`

---

## 总结

### 版本演进

```
v1.0: 单个论文处理（手动命名）
  ↓
v2.0: 批量处理 + 自动提取标题关键词
  ↓
v3.0: 简化参数格式（最快速度）⭐
```

### 功能矩阵

| 功能 | v1.0 | v2.0 | v3.0 |
|------|------|------|------|
| 单个处理 | ✅ | ✅ | ✅ |
| 批量处理 | ❌ | ✅ | ✅ |
| 手动命名 | ✅ | ✅ | ✅ |
| 自动命名（标题） | ❌ | ✅ | ✅ |
| 自动命名（ID） | ❌ | ❌ | ✅ |
| 参数格式 | 位置参数 | 位置参数 | `-link -dir` |
| API 调用 | 可选 | 必需 | 可选 |
| 处理速度 | 快 | 较慢 | 最快 |

### 推荐使用

- ⭐ **日常使用**: v3.0 简化参数格式
- 📚 **文献调研**: v2.0 批量提取标题
- 🎯 **精确追踪**: v1.0 单个论文模式

---

## 反馈和贡献

如有问题或建议，请查看：
- [GitHub Issues](https://github.com/anthropics/claude-code/issues)
- [项目文档](../.claude/CLAUDE.md)
