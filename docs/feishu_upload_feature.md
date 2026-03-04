# 飞书云文档自动上传功能

## 功能概述

为 task_auto 和 task1/2/3 系列 skills 新增 `-upload` 参数，实现论文分析结果自动上传到飞书云文档的功能。

## 核心特性

### 1. 自动上传

- 分析完成后自动上传生成的 md 和 html 文件
- 支持批量上传多个文件
- 创建与本地路径对应的飞书文档结构

### 2. 路径映射

**本地路径**：
```
work_with_paper/task_1_vla/No1_InternVL3-78B/analysis/InternVL3-78B.md
```

**飞书结构**：
```
个人文档/
└── work_with_paper/              # 根文档
    └── task_1_vla/               # 子文档
        └── No1_InternVL3-78B/    # 子文档
            └── analysis/          # 子文档
                └── InternVL3-78B  # 最终文档（md内容）
```

### 3. 队列管理

- 使用 JSON 文件管理上传队列（`.feishu_upload_queue.json`）
- 支持查看、添加、清空队列
- 记录上传状态和飞书文档链接

### 4. 错误处理

- 自动处理授权失败（使用应用授权）
- 单个文件失败不影响其他文件
- 详细的错误日志和状态跟踪

## 使用方式

### 方式 1: task_auto + upload

```bash
# 分析论文并上传
/task_auto -link {url1,url2,url3} -dir task_1_vla -upload

# 对比分析+上传
/task_auto -link {url1,url2,url3} -dir task_1_vla -comp -upload
```

### 方式 2: task1/2/3 + upload

```bash
# Task 1: VLA追踪+上传
bash run.sh task1 -upload

# Task 2: Encoder追踪+上传
bash run.sh task2 -upload

# Task 3: 训练追踪+上传
bash run.sh task3 -upload
```

### 方式 3: 独立上传

```bash
# 查看上传队列
python3 scripts/feishu_uploader.py show

# 扫描目录并添加到队列
python3 scripts/feishu_uploader.py scan task_1_vla

# 执行上传
/upload-feishu
```

## 文件结构

### 新增文件

```
work_with_paper/
├── scripts/
│   ├── feishu_uploader.py           # Python上传管理脚本
│   └── upload_to_feishu.sh          # Bash上传辅助脚本
├── .claude/
│   └── skills/
│       └── upload-feishu/           # 上传skill
│           └── SKILL.md
├── .feishu_upload_queue.json        # 上传队列（动态生成）
└── .feishu_upload_log.json          # 上传日志（动态生成）
```

### 修改的文件

```
.claude/skills/
├── task_auto/SKILL.md               # 新增-upload参数说明
├── task1/SKILL.md                   # 新增-upload参数说明
├── task2/SKILL.md                   # 新增-upload参数说明
└── task3/SKILL.md                   # 新增-upload参数说明

scripts/
└── run_task_auto_simple.sh          # 新增-upload参数处理
```

## 工作流程

### 阶段 1: 论文分析（现有流程）

1. 下载论文 PDF
2. 生成阅读笔记（md）
3. 生成架构流程图（html）
4. 可选：生成横向对比文档

### 阶段 2: 飞书上传（新增流程）

1. **扫描文件**：
   - 自动识别 `analysis/` 目录下的 md/html 文件
   - 添加到上传队列

2. **Claude Code 处理上传**：
   - 读取上传队列
   - 逐个调用飞书 MCP 工具上传
   - 更新上传状态

3. **记录结果**：
   - 保存飞书文档链接
   - 生成上传报告

## 队列管理

### 查看队列

```bash
python3 scripts/feishu_uploader.py show
```

**输出示例**：
```
📋 上传队列 (共 3 个任务)

ID   状态       文件路径                                     飞书路径
------------------------------------------------------------
1    ⏳ pending  task_1_vla/InternVL3/analysis/InternVL3.md  work_with_paper/task_1_vla/InternVL3/analysis/InternVL3
2    ⏳ pending  task_1_vla/CLIP/analysis/CLIP.md            work_with_paper/task_1_vla/CLIP/analysis/CLIP
3    ✅ completed task_1_vla/DINOv2/analysis/DINOv2.md       work_with_paper/task_1_vla/DINOv2/analysis/DINOv2

📊 统计: 待上传 2 | 已完成 1 | 失败 0
```

### 手动添加文件

```bash
python3 scripts/feishu_uploader.py add task_1_vla/InternVL3/analysis/InternVL3.md
```

### 批量扫描

```bash
python3 scripts/feishu_uploader.py scan task_1_vla
```

### 清空队列

```bash
python3 scripts/feishu_uploader.py clear
```

## 上传执行

### 方式 1: 自动触发（推荐）

使用 `-upload` 参数时自动触发：

```bash
/task_auto -link {url1} -dir task_1_vla -upload
```

### 方式 2: 手动触发

```bash
# 1. 添加文件到队列
python3 scripts/feishu_uploader.py scan task_1_vla

# 2. 执行上传
/upload-feishu
```

### 方式 3: Claude Code 处理

当检测到队列文件存在时：

```
用户: "上传队列中的文件到飞书"

Claude:
正在读取上传队列...
找到 3 个待上传文件

[1/3] 上传: InternVL3.md
✅ 成功: https://my.feishu.cn/docx/xxx

[2/3] 上传: CLIP.md
✅ 成功: https://my.feishu.cn/docx/yyy

[3/3] 上传: DINOv2.md
✅ 成功: https://my.feishu.cn/docx/zzz

✅ 全部上传完成！
```

## 技术实现

### 1. Python 脚本（feishu_uploader.py）

**功能**：
- 管理上传队列（添加、查看、清空）
- 扫描目录中的文件
- 记录上传状态和日志

**核心函数**：
- `add_to_upload_queue()`: 添加文件到队列
- `scan_and_queue_files()`: 扫描目录
- `show_queue()`: 显示队列状态
- `clear_queue()`: 清空队列

### 2. Bash 脚本（run_task_auto_simple.sh）

**新增参数**：
- `-upload`: 启用飞书上传功能

**处理逻辑**：
```bash
if [ "$ENABLE_UPLOAD" = true ]; then
    # 扫描文件并添加到队列
    python3 scripts/feishu_uploader.py scan "$TASK_DIR"

    # 输出标记供 Claude 识别
    echo "UPLOAD_MODE=true"
    echo "UPLOAD_QUEUE_FILE=.feishu_upload_queue.json"
fi
```

### 3. Claude Skill（upload-feishu）

**功能**：
- 读取上传队列
- 调用飞书 MCP 工具上传文件
- 更新上传状态
- 生成上传报告

**MCP 工具调用**：
```javascript
mcp__lark-mcp__docx_builtin_import({
  data: {
    file_name: "InternVL3-78B",
    markdown: "<文件内容>"
  },
  useUAT: false  // 使用应用授权
})
```

## 使用示例

### 示例 1: 单篇论文分析+上传

```bash
/task_auto -link {https://arxiv.org/abs/2312.14238} -dir task_1_vla -upload
```

**流程**：
1. 下载论文 → `task_1_vla/InternVL3/download_ref/2312.14238.pdf`
2. 生成分析 → `task_1_vla/InternVL3/analysis/InternVL3.md`
3. 生成流程图 → `task_1_vla/InternVL3/analysis/InternVL3.html`
4. 添加到队列 → `.feishu_upload_queue.json`
5. 上传到飞书 → `个人文档/work_with_paper/task_1_vla/InternVL3/analysis/InternVL3`
6. 记录链接 → `.feishu_upload_log.json`

### 示例 2: 批量对比+上传

```bash
/task_auto -link {url1,url2,url3} -dir task_1_vla -comp -upload
```

**输出**：
- 3 篇论文的分析文档（md + html）
- 1 个横向对比文档（compare.md + compare.html）
- 全部上传到飞书，创建对应的文档结构

### 示例 3: 历史文件批量上传

```bash
# 1. 扫描目录
python3 scripts/feishu_uploader.py scan task_1_vla

# 2. 查看队列
python3 scripts/feishu_uploader.py show

# 3. 执行上传
/upload-feishu
```

## 配置要求

### 1. 飞书应用配置

确保飞书应用具有以下权限：
- 创建文档（docx）
- 读取文档
- 更新文档

### 2. MCP 服务器

确保 lark-mcp 服务器正在运行：
```bash
ps aux | grep lark-mcp
```

### 3. 授权方式

**推荐使用应用授权（useUAT: false）**：
- 无需用户 OAuth 授权
- 自动使用 tenant_access_token
- 避免授权过期问题

## 注意事项

### 1. 文档权限

- 上传的文档默认为私有
- 可在飞书中手动设置共享权限
- 后续可通过 API 自动设置权限

### 2. 路径映射

- 本地路径完整映射到飞书
- 保持目录结构一致
- 便于查找和管理

### 3. 重复上传

- 相同文件名会创建新文档
- 不会覆盖已有文档
- 建议在队列中去重

### 4. 文件大小

- 单个文档最大 20MB
- Markdown 文件通常不会超过
- HTML 文件可能较大，需注意

### 5. 网络要求

- 需要稳定的网络连接
- 飞书 API 有速率限制
- 建议批量上传时控制并发

## 优势与收益

### 1. 自动化

- 一键完成分析+上传
- 无需手动复制粘贴
- 节省大量时间

### 2. 团队协作

- 统一的文档管理
- 便于分享和讨论
- 支持多人协作

### 3. 移动访问

- 手机端查看分析结果
- 随时随地访问
- 支持离线查看

### 4. 版本管理

- 自动记录上传时间
- 保留上传历史
- 支持版本对比

### 5. 结构化管理

- 清晰的目录结构
- 与本地路径一致
- 便于检索和归档

## 未来扩展

### 1. 权限管理

- 自动设置文档共享权限
- 支持团队空间
- 支持权限模板

### 2. 增量更新

- 检测文件变化
- 只上传修改的文件
- 支持差异更新

### 3. 双向同步

- 飞书文档同步到本地
- 支持离线编辑
- 自动解决冲突

### 4. 富文本支持

- HTML 转换为飞书富文本
- 保留样式和格式
- 支持交互式图表

### 5. 批量操作

- 批量修改文档权限
- 批量导出为 PDF
- 批量归档

## 故障排除

### 问题 1: 授权失败

**现象**：
```
❌ 错误: Current user_access_token is invalid or expired
```

**解决**：
- 确认使用 `useUAT: false`（应用授权）
- 检查 lark-mcp 服务器是否运行
- 重启 MCP 服务器

### 问题 2: 上传队列为空

**现象**：
```
📭 上传队列为空
```

**解决**：
```bash
# 扫描目录添加文件
python3 scripts/feishu_uploader.py scan task_1_vla
```

### 问题 3: 文件不存在

**现象**：
```
⚠️  跳过：文件不存在
```

**解决**：
- 确认文件路径正确
- 检查是否已生成分析文件
- 重新运行分析任务

### 问题 4: 网络超时

**现象**：
```
❌ 上传失败: Network timeout
```

**解决**：
- 检查网络连接
- 降低并发数
- 稍后重试

## 总结

飞书云文档自动上传功能为论文分析工作流程带来了显著的便利性提升：

✅ **自动化**：一键完成分析和上传
✅ **结构化**：清晰的文档组织结构
✅ **协作化**：支持团队共享和讨论
✅ **移动化**：随时随地访问查看
✅ **可追溯**：完整的上传历史记录

通过 `-upload` 参数，用户可以轻松地将本地论文分析结果同步到飞书云文档，实现知识的集中管理和高效共享。
