---
name: tsk_comment_paper
description: Generate English SCI peer-review comments for a paper PDF. Usage: tsk_comment_paper -l <pdf_path> -d|-dir <output_dir_name> [-worldnumber|-wn <N>]. Produces <pdf_name>_COMMENT.md (and .docx via pandoc) under work_with_paper/to_comment_papers/<output_dir_name>/.
---

# tsk_comment_paper — SCI 论文审稿 comment 生成

## 参数解析

从用户参数字符串中解析（参数可能被 `{}` 包裹，去掉花括号）：

- `-l <pdf>`：必填。待审稿 PDF 路径（相对项目根或绝对路径）。`pdf_dir_name` = PDF 文件名去掉 `.pdf` 后缀（如 `JICV-2026-0063_Proof_hi`）。
- `-d` 或 `-dir <output_dir_name>`：输出子文件夹名。**缺省或为 `$output_dir_name` 之类占位符时，默认取 `pdf_dir_name`**。
- `-worldnumber` 或 `-wn <N>`：预期总字数（英文单词数）。默认 **500**。目标区间为 **N-100 ~ N**（如 500 → 400~500 词）。
- `-acc <0|1>` / `-refuse <0|1>`：可选，倾向微调，只影响**开头总评段和推荐结论**，不改变具体意见的事实内容：
  - `-acc 1`：在公正评审的基础上整体口吻稍偏正面——总评多肯定贡献，推荐结论往接收方向偏一档（如本来 Major Revision → 倾向给 Minor Revision，或在 Major Revision 措辞中明确表示问题可修复、期待修改稿）；部分边界意见可从 Major 降为 Minor。
  - `-refuse 1`：反之，口吻稍偏负面——总评更强调不足，推荐结论往拒稿方向偏一档（如 Major Revision → 倾向 Reject 或明确表示疑虑较大）；部分边界意见可从 Minor 升为 Major。
  - 两者都不加（或为 0）：正常公正撰写。两者同时为 1 视为无效，按正常写并提醒用户。
  - 无论哪种倾向，意见必须仍基于论文真实内容，不得编造或隐瞒明显缺陷，只调语气与推荐档位。

输出路径：`work_with_paper/to_comment_papers/<output_dir_name>/<pdf_dir_name>_COMMENT.md`（文件夹不存在则创建）。

## 步骤

1. **读论文**：用 Read 工具读 PDF（超过 10 页需分批用 `pages` 参数，每次最多 20 页）。通读全文，重点：贡献声明、方法、实验设置、结果、图表、写作质量。
2. **写 comment**（英文），风格参照 `work_with_paper/to_comment_papers/refer_comment/` 下的参考审稿意见：
   - **开头一段总评**：一两句概括论文做了什么，一两句总体评价，并给出明确推荐（Accept / Minor Revision / Major Revision / Reject）。总评只写整体印象，**不引用具体的 Fig./Section/Equation 编号**，细节定位留给编号意见。
   - **5–7 条编号的具体意见**。参照参考 comment 的惯例，**编号意见全部是问题或改进建议**，正面评价只写在开头总评段，不单独列条目。每条：
     - 开头标注倾向标签：`**[Major]**` / `**[Minor]**`；
     - 具体、可操作，**定位尽量到细颗粒度**：逻辑/方法类问题尽量给出章节号（Section x.x）；typo/格式类问题定位到具体公式、图表或页码位置（如 Equation 6、Fig. 11 y-label、page 9）；引用原文措辞时加引号；
     - 覆盖面参考：novelty/contribution、literature review、方法细节与公式解释、实验对比与 baseline、结果解释与 claim 的支撑、可复现性、typo/写作问题（typo 类合并为一条 Minor）；
     - **不要评论**期刊模板/投稿系统产生的痕迹（如匿名化的作者信息占位符、"E-mail: xxxxxx"、红色编辑说明、页眉页脚水印、行号），只关注作者可控的内容与写作问题。
   - 总词数控制在 N-100 ~ N（写完后数一下 word count，不达标就增删）。
   - 语气专业、礼貌但直接，用 "The authors state…", "It is unclear…", "I would recommend…" 这类审稿惯用句式。
3. **写入 md 文件**：文件首行为论文标题（加粗），然后是总评段和编号意见。
4. **幻觉审查（必做）**：写完 comment 后，逐条对照 PDF 原文核实：
   - 每条意见引用的 Section / Figure / Table / 页码 / 数字 / 原文引语，都要在 PDF 中找到对应出处；
   - **缩写核对**：comment 中出现的每个简写/缩写（如 MAE、MPR、TTS），必须在 PDF 中找到其原文全称并记入中文报告（缩写 → 全称 → 出处）；若 PDF 全文未给出全称，在报告中明确指出（这本身可作为一条 Minor 意见素材）；
   - 发现幻觉（引用不存在、数字不符、位置错误、断章取义）→ 直接修正 COMMENT.md 后重新导出 docx；
   - 核实结果记入中文报告（见下一步），每条标注 ✅核实通过（附原文出处）或 ⚠️已修正（说明原错误与修正）。
5. **生成中文翻译报告**：`<pdf_dir_name>_COMMENT_CN.md`，与 COMMENT.md 同目录，包含：
   - 总评段与推荐结论的中文翻译；
   - 每条意见：倾向标签 + 中文翻译 + 审查结果（出处定位到 Section/页码）；
   - 「缩写核对表」：comment 中用到的所有缩写及其在 PDF 中的全称与出处；
   - 结尾「审查总结」：核实通过条数、修正条数、整体结论。
6. **导出 docx**：在同一输出文件夹执行：
   ```bash
   pandoc "<pdf_dir_name>_COMMENT.md" -o "<pdf_dir_name>_COMMENT.docx"
   ```
7. **归档稿件**：把被审 PDF 复制到输出文件夹（已存在同名文件则跳过）：
   ```bash
   cp -n "<pdf 原路径>" "work_with_paper/to_comment_papers/<output_dir_name>/"
   ```
8. **汇报**：给出 md、docx、中文报告与稿件副本的路径、实际词数、推荐结论、每条意见的倾向统计和审查结果（几条通过/几条修正）。

## 注意

- comment 正文必须全英文；标签用 [Major]/[Minor]/[Positive]。
- 不要编造论文中不存在的内容；每条意见必须能对应到 PDF 里的实际内容。
- 若 pandoc 不可用，提示 `brew install pandoc`，md 照常生成。
