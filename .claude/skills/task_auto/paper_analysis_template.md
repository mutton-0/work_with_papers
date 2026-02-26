# 论文分析模板（防止分析错误）

## 使用此模板的原因

**历史问题**: 2025-02-26 发现 subagent 在分析 InternVLA-A1 (arxiv 2601.02456) 时错误地分析成了 GR00T-Embodied。

**根本原因**: Prompt 中没有足够强调必须先确认论文标题。

## 标准分析流程

### 第0步：强制确认论文标题（必须）

**目的**: 防止分析错误的论文

**操作**:
```
1. 读取 PDF 第 1 页
2. 提取论文标题
3. 在控制台输出确认信息："确认论文标题: [标题]"
4. 如果标题与预期不符，立即停止并报错
```

### 第1步：完整阅读论文

根据页数分批读取，每次最多20页

### 第2步：生成阅读笔记

按照标准格式生成 `analysis/after_read_paper.md`

### 第3步：绘制架构图

生成 `analysis/analyse.html`

## 调用 Subagent 的标准 Prompt 模板

```markdown
## ⚠️ 重要：防止分析错误

在开始分析之前，**必须**执行以下验证步骤：

### 步骤 0：确认论文标题（强制执行）

1. 读取 PDF 第 1 页：`<pdf_path>` pages: "1"
2. 提取论文标题并输出确认信息
3. **预期标题**: <expected_title>
4. **如果标题不匹配，立即停止并报错**

示例输出：
```
✓ 确认论文标题: InternVLA-A1: Unifying Understanding, Generation and Action for Robotic Manipulation
✓ arXiv ID: 2601.02456
✓ 标题匹配，继续分析...
```

### 语言要求：必须使用中文

**重要**: 生成的 `after_read_paper.md` 阅读笔记**必须使用中文**撰写。

**中文翻译规范**：
- 保持学术严谨性和准确性
- 核心技术术语适当保留英文（如 VLA、V-JEPA 2、Transformer、ViT、DINOv2、CLIP、SigLIP 等）
- 通用术语使用中文翻译（如 Vision Encoder → 视觉编码器、Pre-training → 预训练、Fine-tuning → 微调、Cross-Attention → 交叉注意力）
- 所有技术参数、数字、公式保持不变
- 不使用 emoji 表情符号
- 使用有序列表组织内容（1. 1.1 1.2 格式）

**公式格式要求（飞书兼容）**：
- 行内公式：`$公式内容$`（公式内部**不要有空格**）
- 独立公式：`$$公式内容$$`（公式内部**不要有空格**）
- ✅ 正确示例：`$R^{T×H×W×3}$`、`$\mathbb{R}^{d}$`、`$B×T×D$`
- ❌ 错误示例：`$R^{T × H × W × 3}$`、`$\mathbb{R}^{d }$`、`$B × T × D$`
- 维度表示：使用 `×` 而非空格或 `\times`
- 注意：等号、加减号等运算符两侧也不要有空格（如 `$a=b+c$` 而非 `$a = b + c$`）

### HTML 架构图语言要求

**重要**: 生成的 `analyse.html` 架构流程图**必须使用中文**。

**中文化要求**：
- HTML 页面标题使用中文（如 "JEPA-VLA 模型架构流程图"）
- Mermaid 流程图中的所有节点标签使用中文
- 模块名称使用中文翻译（如 Vision Encoder → 视觉编码器、Language Model → 语言模型）
- 输入输出说明使用中文（如 Input → 输入、Output → 输出）
- 数据流说明使用中文（如 "Video Frames" → "视频帧序列"）
- 核心技术术语保留英文（如 V-JEPA 2、ViT-Large、Transformer、DINOv2）
- 混合使用示例：
  - ✅ "视觉编码器<br/>(V-JEPA 2)<br/>ViT-Large"
  - ✅ "输入: 视频帧序列<br/>R^{T×H×W×3}"
  - ✅ "输出: 动作Token序列"
  - ❌ "Vision Encoder<br/>(V-JEPA 2)"
  - ❌ "Input: Video Frames"

### 任务信息

- **PDF 文件路径**: `<pdf_path>`
- **预期论文标题**: <expected_title>
- **arXiv ID**: <arxiv_id>
- **总页数**: <total_pages> 页

### 分析任务

1. **完整阅读论文**（分批读取，每次最多20页）
   - 第 1-10 页：...
   - 第 11-20 页：...
   - 第 21-N 页：...

2. **生成阅读笔记**: `<output_dir>/after_read_paper.md`

3. **绘制架构图**: `<output_dir>/analyse.html`

### 输出格式要求

#### after_read_paper.md 格式（中文版本）：

```markdown
# <论文标题>（英文原标题保持不变）

## arXiv 信息
- **arXiv ID**: <arxiv_id>
- **发布日期**: YYYY-MM-DD
- **作者**: ...

## 1. 核心贡献
...

## 2. 模型架构
...

## 3. 训练细节
...

## 4. 实验结果
...

## 5. 结论与启示
...
```

### 质量检查清单

分析完成后，必须验证：

- [ ] 论文标题正确（不是其他论文）
- [ ] arXiv ID 匹配
- [ ] 所有技术参数来自实际 PDF
- [ ] 架构图与论文描述一致
- [ ] 性能指标准确无误
```

## 使用示例

### 正确的调用方式：

```python
Task(
    subagent_type="general-purpose",
    description="分析VLA论文",
    prompt=f"""
## ⚠️ 重要：防止分析错误

### 步骤 0：确认论文标题（强制执行）

1. 读取 PDF 第 1 页：`{pdf_path}` pages: "1"
2. 提取论文标题并输出确认信息
3. **预期标题**: InternVLA-A1: Unifying Understanding, Generation and Action for Robotic Manipulation
4. **arXiv ID**: 2601.02456
5. **如果标题不匹配，立即停止并报错**

### 任务信息

- PDF 文件路径: `{pdf_path}`
- 预期论文标题: InternVLA-A1: Unifying Understanding, Generation and Action for Robotic Manipulation
- arXiv ID: 2601.02456
- 总页数: 25 页

[继续其他分析指令...]
"""
)
```

## 改进措施总结

### 1. 强制标题验证
- 每次分析前必须先读取第1页
- 输出确认信息
- 标题不匹配时立即停止

### 2. 明确的上下文隔离
- 在 prompt 开头明确说明要分析的论文
- 包含 arXiv ID 和预期标题
- 强调所有内容必须来自指定的 PDF

### 3. 输出格式改进
- 在 after_read_paper.md 开头包含 arXiv 信息
- 便于用户快速确认分析的是正确的论文

### 4. 质量检查清单
- 分析完成后的验证步骤
- 确保所有信息来源正确

## 错误案例记录

### 案例 1: InternVLA-A1 被误分析为 GR00T-Embodied

**日期**: 2025-02-26
**PDF**: task1_vla_update/arxiv-2601.02456/download_ref/2601.02456.pdf
**实际标题**: InternVLA-A1: Unifying Understanding, Generation and Action for Robotic Manipulation
**错误分析**: GR00T-Embodied

**原因**:
- Subagent prompt 中没有要求先确认论文标题
- 可能受到上下文中其他信息的干扰
- 缺少验证机制

**修复方法**:
- 添加强制的标题验证步骤
- 在 prompt 开头明确预期标题
- 要求 subagent 输出确认信息

**防止措施**:
- 使用本模板的标准 prompt
- 每次分析前都执行步骤 0
- 主 agent 在收到结果后也应验证标题

## 主 Agent 的职责

除了使用正确的 prompt 外，主 agent 在收到 subagent 结果后也应该：

1. **验证标题**: 检查生成的 after_read_paper.md 中的标题是否正确
2. **交叉检查**: 对比 arXiv ID 和预期标题
3. **发现问题时立即重新分析**: 如果发现错误，使用改进的 prompt 重新调用 subagent

示例代码：
```python
# 分析完成后验证
result_file = f"{output_dir}/after_read_paper.md"
with open(result_file, 'r') as f:
    content = f.read()
    if expected_title not in content:
        print(f"⚠️ 警告：标题不匹配！")
        print(f"预期: {expected_title}")
        print(f"需要重新分析")
```

## 总结

**核心原则**:
- **验证优先**: 先确认标题，再开始分析
- **明确上下文**: 在 prompt 中明确要分析的论文信息
- **双重检查**: Subagent 和主 agent 都要验证标题

通过这些改进措施，可以有效防止未来再次出现分析错误论文的问题。
