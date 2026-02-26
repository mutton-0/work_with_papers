# Download arXiv Paper

⚠️ **已弃用 - 请使用 `/task_auto` 替代**

**本 skill 已被整合到 `task_auto` 中，建议直接使用：**
```bash
/task_auto -link {url} -dir task_1_vla
```

`task_auto` 提供更完整的功能：
- ✅ 论文下载
- ✅ 中文阅读笔记生成（飞书公式格式）
- ✅ 中文 HTML 架构流程图
- ✅ 论文标题验证
- ✅ 质量保证

详见：`.claude/skills/task_auto/SKILL.md`

---

## 原有功能说明（仅供参考）

下载arXiv论文PDF，自动重命名为论文标题，并创建对应文件夹。

## 使用方式

用户输入: `{args}`

## 执行原则

**重要**: 下载和重命名操作无需询问用户，直接执行。只有在创建文件夹时才需要询问文件夹名称。

## 任务步骤

### 1. 提取arXiv ID（自动执行）
- 如果输入是完整URL (https://arxiv.org/abs/XXXX)，提取arXiv ID
- 如果输入是纯ID (如2512.10947)，直接使用

示例代码:
```python
import re
url_or_id = "{args}"
match = re.search(r'(\d{4}\.\d{5})', url_or_id)
arxiv_id = match.group(1) if match else url_or_id
```

### 2. 下载PDF（自动执行，无需询问）
直接下载，不要询问用户是否下载:
```bash
curl -L -o "{arxiv_id}.pdf" "https://arxiv.org/pdf/{arxiv_id}.pdf"
```

### 3. 获取论文标题（自动执行）
```bash
curl -L "https://export.arxiv.org/api/query?id_list={arxiv_id}" | python3 -c "
import sys, re
content = sys.stdin.read()
titles = re.findall(r'<title>(.*?)</title>', content, re.DOTALL)
if len(titles) > 1:
    print(titles[1].strip().replace('\n', ' '))
"
```

### 4. 重命名PDF（自动执行，无需询问）
直接重命名，不要询问用户:
```bash
mv "{arxiv_id}.pdf" "{paper_title}.pdf"
```

注意: 如果标题包含特殊字符，需要清理:
```python
import re
clean_title = re.sub(r'[<>:"/\\|?*]', '', title)
clean_title = clean_title[:200]  # 限制长度
```

### 5. 创建文件夹（需要询问）
**只有这一步需要询问用户**:
- 根据论文标题和内容，建议一个简洁的文件夹名(如方法名缩写)
- 询问用户: "建议使用文件夹名: XXX，是否使用此名称？或者请提供其他名称。"
- 等待用户确认或提供新名称
- 创建文件夹: `mkdir {folder_name}`
- 移动PDF: `mv "{paper_title}.pdf" {folder_name}/`

## 文件夹命名建议

分析论文标题，提取方法名缩写作为建议:
- "UniAD: Planning-oriented Autonomous Driving" → 建议: `UniAD`
- "VAD: Vectorized Scene Representation for Efficient Autonomous Driving" → 建议: `VAD`
- "SparseDrive: End-to-End Autonomous Driving via Sparse Scene Representation" → 建议: `SparseDrive`

## 注意事项

1. **自动执行**: 步骤1-4全部自动执行，不要询问用户
2. **只询问文件夹名**: 只在创建文件夹时询问一次
3. **清理文件名**: PDF文件名不能包含特殊字符
4. **网络检查**: 如果下载失败，提示用户检查网络连接
