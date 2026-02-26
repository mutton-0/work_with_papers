# 横向比较分析模板

## 使用场景

### 模式 1：完整分析+对比（-comp）
- 每篇论文都有详细的 8 章分析（after_read_paper.md）
- 基于已生成的分析文档进行对比
- 适合深度研究

### 模式 2：仅对比（-only-comp）⭐ 快速模式
- 只下载 PDF，不生成详细分析
- 直接读取 PDF 提取关键信息
- 快速生成对比文档
- 适合快速调研和技术选型

## 输入信息

### -comp 模式
- **分析目录列表**：包含所有已分析论文的目录路径
- **数据来源**：各论文的 `after_read_paper.md`
- **输出目录**：比较文档的保存位置
- **知识库**：`docs/references.yaml`

### -only-comp 模式
- **PDF 目录列表**：包含所有已下载 PDF 的目录路径
- **数据来源**：直接读取 PDF 文件
- **输出目录**：比较文档的保存位置
- **知识库**：`docs/references.yaml`

## 执行步骤

### -comp 模式：基于详细分析的对比

#### 步骤 1：读取所有论文分析

```bash
# 读取每个目录的 after_read_paper.md
for dir in ${COMPARE_DIRS[@]}; do
    # 读取 $dir/analysis/after_read_paper.md
done
```

### -only-comp 模式：快速对比

#### 步骤 1：直接读取 PDF 提取关键信息

```bash
# 读取每个目录的 PDF
for dir in ${COMPARE_DIRS[@]}; do
    # 读取 $dir/download_ref/*.pdf
    # 提取：标题、作者、摘要、主要方法、性能指标
done
```

**提取重点**（每篇论文）：
- 论文标题和基本信息（第1页）
- 核心贡献（摘要+引言）
- 模型架构概览（方法章节，重点读取架构图和表格）
- 主要性能指标（实验章节，重点读取表格）
- 训练配置（如有）

**阅读策略**：
- 第1-3页：标题、摘要、引言
- 方法章节：快速浏览，提取架构信息
- 实验章节：重点读取性能表格
- 结论章节：总结创新点

**不需要**：
- 完整阅读所有内容
- 生成详细的8章分析
- 生成单独的架构图

### 步骤 2：提取关键信息

从每篇论文的分析中提取：
- 基本信息（标题、arXiv ID、日期、机构、作者）
- 核心贡献（主要创新点）
- 模型架构（Vision Encoder、Language Model、参数量）
- 训练细节（数据集、GPU、训练时长）
- 性能指标（各基准测试的结果）
- 技术特点（特殊设计、算法创新）

### 步骤 3：生成横向对比表格

按照固定的对比维度生成表格：
1. 基本信息对比
2. 核心贡献对比
3. 技术路线对比
4. 模型架构对比
5. 性能指标对比
6. 训练资源对比

### 步骤 4：深度分析

基于对比数据，生成：
- 优劣势分析
- 技术演进趋势
- 适用场景推荐
- 选型建议

### 步骤 5：知识库深度整合

基于 `docs/references.yaml`，补充：
- 与知识库中其他方法的关系
- 推荐的延伸阅读
- 相关工具和框架
- 跨 task1/2/3 的资源引用

## 输出格式

### compare.md 完整结构

```markdown
# 论文横向对比分析

**对比论文数量**：N 篇
**对比日期**：YYYY-MM-DD
**对比领域**：[VLA/Encoder/Training]

---

## 1. 基本信息对比

| 论文 | arXiv ID | 发布时间 | 机构 | 主要作者 |
|------|----------|----------|------|----------|
| 论文A | xxxx.xxxxx | 2025-XX-XX | 机构A | 作者A |
| 论文B | yyyy.yyyyy | 2025-YY-YY | 机构B | 作者B |
| ... | ... | ... | ... | ... |

---

## 2. 核心贡献对比

### 2.1 主要创新点汇总

| 论文 | 创新点1 | 创新点2 | 创新点3 | 技术突破 |
|------|---------|---------|---------|----------|
| 论文A | ... | ... | ... | ... |
| 论文B | ... | ... | ... | ... |

### 2.2 技术差异分析

**论文A vs 论文B**：
- 相同点：...
- 不同点：...
- 互补性：...

### 2.3 创新度评估

按创新度排序：
1. 论文X：最具颠覆性（理由）
2. 论文Y：渐进式改进（理由）
3. ...

---

## 3. 技术路线对比

| 论文 | Vision Encoder | Language Model | 融合方式 | 特殊设计 |
|------|---------------|----------------|----------|----------|
| 论文A | ViT-Large | Qwen-7B | Cross-Attention | Dynamic Resolution |
| 论文B | CLIP ViT-L | LLaMA-13B | Linear Projection | Multi-crop |
| ... | ... | ... | ... | ... |

### 3.1 Vision Encoder 选择分析

**ViT 系列**（论文A、论文C）：
- 优势：细粒度特征、原生分辨率支持
- 劣势：需要大规模预训练
- 参考：`docs/references.yaml - task_2_encoder.official_repos.ViT`

**CLIP 系列**（论文B）：
- 优势：语言对齐、零样本能力
- 劣势：固定分辨率、OCR能力弱
- 参考：`docs/references.yaml - task_2_encoder.official_repos.CLIP`

### 3.2 Language Model 选择分析

### 3.3 融合方式对比

---

## 4. 模型架构对比

| 论文 | 总参数量 | Vision参数 | Language参数 | 输入分辨率 | 上下文长度 |
|------|---------|-----------|-------------|-----------|-----------|
| 论文A | 72B | 632M | 70B | 动态 | 32K |
| 论文B | 34B | 304M | 32B | 336×336 | 4K |
| ... | ... | ... | ... | ... | ... |

### 4.1 参数量分析

- **大模型**（>50B）：论文A、论文C（优势、劣势、适用场景）
- **中等模型**（10-50B）：论文B（优势、劣势、适用场景）
- **小模型**（<10B）：论文D（优势、劣势、适用场景）

### 4.2 效率分析

| 论文 | 推理速度 | 显存占用 | FLOPs | 实时性 |
|------|---------|---------|-------|--------|

---

## 5. 性能指标对比

### 5.1 综合基准对比

| 论文 | MMMU | DocVQA | MathVista | ChartQA | 平均分 |
|------|------|--------|-----------|---------|--------|
| 论文A | 58.3 | 92.1 | 68.4 | 88.2 | 76.8 |
| 论文B | 52.1 | 80.5 | 45.2 | 75.3 | 63.3 |
| ... | ... | ... | ... | ... | ... |

### 5.2 细分领域性能

**OCR 和文档理解**：
- 🥇 论文A：92.1% (DocVQA)
- 🥈 论文C：88.5%
- 原因分析：...

**数学推理**：
- 🥇 论文A：68.4% (MathVista)
- 🥈 论文B：58.2%
- 原因分析：...

### 5.3 性能排名汇总

按综合性能排序：
1. 论文A：76.8%（全面领先）
2. 论文C：72.5%（特定任务强）
3. ...

### 5.4 与知识库排行榜的对比

参考 HuggingFace Open VLM Leaderboard（`docs/references.yaml - task_1_vla.primary_sources`）：
- 论文A 在实际排行榜位置：Top 1
- 论文B 在实际排行榜位置：Top 3
- ...

---

## 6. 训练资源对比

| 论文 | GPU型号 | GPU数量 | 训练时长 | 数据规模 | 预训练阶段 | 微调阶段 |
|------|--------|---------|----------|----------|-----------|----------|
| 论文A | A100 | 256 | 2周+3天 | 10B样本 | 是 | 是 |
| 论文B | V100 | 128 | 1周 | 5B样本 | 否 | 是 |
| ... | ... | ... | ... | ... | ... | ... |

### 6.1 训练成本分析

**高成本方案**（论文A）：
- 优势：性能上限高、泛化能力强
- 劣势：资源需求大、训练时间长
- 适用：追求极致性能的场景

**中等成本方案**（论文B）：
- 优势：性价比高、训练周期短
- 劣势：性能天花板较低
- 适用：快速原型验证

### 6.2 训练框架对比

参考 `docs/references.yaml - task_3_train_process`：
- PyTorch FSDP：论文A、论文C使用
- DeepSpeed：论文B使用
- Megatron-LM：论文D使用

---

## 7. 优劣势分析

### 7.1 各论文的独特优势

**论文A 的优势**：
1. 性能全面领先（+5-10%）
2. 动态分辨率支持
3. 多语言能力强（29种语言）

**论文B 的优势**：
1. 训练成本低（仅需论文A的50%）
2. 开源社区活跃
3. 易于部署

### 7.2 各论文的主要局限

**论文A 的局限**：
1. 推理资源需求高（80GB显存）
2. 实时性不足
3. 3D理解能力弱

**论文B 的局限**：
1. 固定分辨率限制
2. OCR能力较弱
3. 多语言支持不足

### 7.3 适用场景对比

**场景 1：生产环境部署**
- 推荐：论文B（资源需求适中、稳定性好）
- 不推荐：论文A（资源需求过高）

**场景 2：研究和基准测试**
- 推荐：论文A（性能最强、SOTA）
- 不推荐：论文D（性能一般）

**场景 3：资源受限环境**
- 推荐：论文E（小模型、高效率）
- 不推荐：论文A（资源需求高）

### 7.4 技术演进趋势

基于这些论文的对比，可以观察到以下趋势：
1. **规模化**：参数量持续增长（7B → 72B）
2. **效率化**：Visual Token Merger、动态分辨率等优化
3. **多模态化**：视频、3D等新模态
4. **专业化**：垂直领域适配（医疗、法律等）

---

## 8. 选型建议与深度对比（基于知识库）

### 8.1 基于 task_1_vla 的分析

**VLA 应用视角**：

如果要将这些模型应用于 VLA（视觉-语言-动作）任务：

**最适合**：论文C（假设）
- 理由：时序建模能力强、动作预测准确
- 参考 LIBERO benchmark（`docs/references.yaml - task_1_vla.primary_sources.LIBERO`）
- 集成 Lerobot（`docs/references.yaml - task_1_vla.primary_sources.Lerobot`）

**次优选择**：论文A
- 理由：视觉理解强、但缺乏动作先验
- 改进方向：集成 V-JEPA 2 作为视频编码器

**不太适合**：论文B
- 理由：主要针对静态图像理解
- 时序建模能力较弱

### 8.2 基于 task_2_encoder 的分析

**Vision Encoder 选择**：

参考知识库中的 Encoder 对比（`docs/references.yaml - task_2_encoder`）：

| 论文 | Vision Encoder | 知识库对应 | 优势 | 适用场景 |
|------|---------------|-----------|------|----------|
| 论文A | ViT-Huge | task_2_encoder.official_repos.ViT | 细粒度特征 | OCR、文档 |
| 论文B | CLIP ViT-L | task_2_encoder.official_repos.CLIP | 语言对齐 | 零样本 |
| 论文C | DINOv2 | task_2_encoder.official_repos.DINOv2 | 自监督 | 迁移学习 |

**推荐阅读**（基于 Vision Encoder）：
- ViT 原始论文：https://arxiv.org/abs/2010.11929
- CLIP 原始论文：https://arxiv.org/abs/2103.00020
- DINOv2 原始论文：https://arxiv.org/abs/2304.07193

### 8.3 基于 task_3_train_process 的分析

**训练策略对比**：

参考训练流程知识库（`docs/references.yaml - task_3_train_process`）：

**分布式训练**：
- 论文A：PyTorch FSDP + ZeRO-3（256 GPUs）
  - 文档：`task_3_train_process.official_docs.PyTorch FSDP`
  - 优势：内存效率高、易于使用

- 论文B：DeepSpeed ZeRO-2（128 GPUs）
  - 文档：`task_3_train_process.official_docs.DeepSpeed`
  - 优势：ZeRO 优化、offload 支持

**参数高效微调**：
- 所有论文都支持 LoRA 微调
- 参考：HuggingFace PEFT 库（`task_3_train_process.official_docs.HuggingFace PEFT`）
- 配置示例：
  ```python
  from peft import LoraConfig
  config = LoraConfig(r=64, lora_alpha=128, target_modules=["q_proj", "v_proj"])
  ```

**实验管理**：
- 推荐工具：Weights & Biases（`common_tools.experiment_tracking`）
- 所有论文都可用 W&B 追踪训练过程

### 8.4 综合选型建议

#### 场景 1：追求极致性能（预算充足）
- **推荐**：论文A
- **理由**：性能全面领先、SOTA
- **训练资源**：256×A100（参考 PyTorch FSDP 文档配置）
- **微调方案**：LoRA（r=64）
- **部署方案**：vLLM + int8 量化

#### 场景 2：生产环境部署（性价比）
- **推荐**：论文B
- **理由**：资源需求适中、社区活跃
- **训练资源**：128×A100 或等效
- **微调方案**：QLoRA（内存效率更高）
- **部署方案**：TensorRT + int4 量化

#### 场景 3：研究原型快速验证
- **推荐**：论文E（小模型）
- **理由**：训练快、迭代周期短
- **训练资源**：8×A100 即可
- **微调方案**：Full Fine-tuning 或 LoRA
- **部署方案**：单卡推理

#### 场景 4：VLA 机器人应用
- **推荐**：论文C + Lerobot 集成
- **理由**：时序建模强、适合动作预测
- **参考**：
  - Lerobot framework：`task_1_vla.primary_sources.Lerobot`
  - LIBERO benchmark：`task_1_vla.primary_sources.LIBERO`
- **实现路径**：
  1. 使用论文C的模型作为视觉理解模块
  2. 集成到 Lerobot 的控制流程
  3. 在 LIBERO 基准上评测

#### 场景 5：多模态理解（不涉及动作）
- **推荐**：论文A 或论文B
- **理由**：视觉-语言对齐好、泛化能力强
- **评测**：使用 VLMEvalKit（`task_1_vla.primary_sources.VLMEvalKit`）

---

## 9. 技术演进与未来方向

### 9.1 技术演进趋势

基于这些论文的发展脉络：
1. **2023-2024**：CLIP-based VLM（论文X）
2. **2024-2025**：ViT-based、大规模预训练（论文A）
3. **2025+**：效率优化、多模态融合（论文C）

### 9.2 未来研究方向

基于对比分析，未来可能的方向：
1. **统一架构**：Any-to-Any 多模态处理
2. **效率提升**：更激进的压缩策略
3. **3D 和具身智能**：集成 3D Vision Encoder
4. **持续学习**：增量学习、防止遗忘

### 9.3 开源资源推荐

基于知识库，推荐以下资源用于进一步学习：
- **排行榜**：HuggingFace Open VLM Leaderboard
- **评测工具**：VLMEvalKit
- **训练框架**：PyTorch FSDP、DeepSpeed、Megatron-LM
- **文献检索**：Papers with Code、Semantic Scholar
- **实验管理**：Weights & Biases

---

## 10. 参考资源汇总

**知识库引用**：`docs/references.yaml`

**相关论文**：
- 基础论文：[列出所有对比的论文]
- 延伸阅读：[列出推荐的相关论文]

**代码仓库**：
- 官方实现：[列出所有官方仓库]
- 第三方工具：[列出相关工具]

**评测基准**：
- MMMU、DocVQA、MathVista 等
- LIBERO、ImageNet、VTAB 等
```

---

## compare.html 格式（可选）

### 内容组织

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>论文横向对比分析</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <h1>论文横向对比分析</h1>

    <!-- 1. 架构并排对比图 -->
    <section>
        <h2>1. 模型架构对比</h2>
        <div class="comparison-container">
            <div class="mermaid">
            <!-- 论文A架构 -->
            </div>
            <div class="mermaid">
            <!-- 论文B架构 -->
            </div>
        </div>
    </section>

    <!-- 2. 性能雷达图 -->
    <section>
        <h2>2. 性能对比雷达图</h2>
        <canvas id="performanceChart"></canvas>
        <script>
        // 使用 Chart.js 绘制雷达图
        new Chart(ctx, {
            type: 'radar',
            data: {
                labels: ['MMMU', 'DocVQA', 'MathVista', 'ChartQA'],
                datasets: [
                    {label: '论文A', data: [58.3, 92.1, 68.4, 88.2]},
                    {label: '论文B', data: [52.1, 80.5, 45.2, 75.3]}
                ]
            }
        });
        </script>
    </section>

    <!-- 3. 技术路线演进图 -->
    <section>
        <h2>3. 技术演进时间线</h2>
        <div class="mermaid">
        timeline
            title 多模态大模型技术演进
            2023 : CLIP-based VLM
            2024 : 大规模预训练
            2025 : 效率优化时代
        </div>
    </section>

    <!-- 4. 参数量-性能散点图 -->
    <section>
        <h2>4. 参数量与性能关系</h2>
        <canvas id="scatterChart"></canvas>
    </section>
</body>
</html>
```

---

## 质量要求

### compare.md 质量标准

- ✅ 所有对比数据来自实际论文
- ✅ 对比维度一致、公平
- ✅ 客观评价，不偏袒任何论文
- ✅ 基于知识库进行深度分析
- ✅ 提供具体的选型建议
- ✅ 全文中文撰写
- ✅ 公式符合飞书格式
- ✅ 跨 task1/2/3 引用资源

### compare.html 质量标准

- ✅ 架构图并排展示（便于对比）
- ✅ 使用交互式图表（Chart.js、Mermaid）
- ✅ 所有文字中文化
- ✅ 响应式设计（支持不同屏幕）
- ✅ 可在浏览器中直接打开

---

## 使用提示

### 主 Agent 的执行流程

当脚本输出 `COMPARE_MODE=true` 时：

1. **读取所有分析文档**
   ```bash
   for dir in ${COMPARE_DIRS}; do
       Read "$dir/analysis/after_read_paper.md"
   done
   ```

2. **调用 subagent 生成比较分析**
   ```python
   Task(
       subagent_type="general-purpose",
       description="生成横向比较分析",
       prompt=f"""
       请基于以下论文分析生成横向对比文档...

       分析目录：
       {compare_dirs}

       输出文件：
       - {task_dir}/compare.md
       - {task_dir}/compare.html

       参考模板：comparison_template.md
       参考知识库：docs/references.yaml
       """
   )
   ```

3. **验证生成结果**
   - 检查 compare.md 是否包含所有章节
   - 验证对比数据的准确性
   - 确认知识库引用的完整性

---

## 示例输出

参见测试案例目录中的示例文件。

---

## -only-comp 模式的 Prompt 模板

### 使用场景

当脚本输出 `ONLY_COMPARE_MODE=true` 时，使用此模板。

### Prompt 结构

```markdown
你需要快速对比多篇论文，生成横向对比文档。

## 任务信息

**模式**：仅对比模式（-only-comp）
**论文数量**：N 篇
**PDF 目录列表**：
- dir1/download_ref/*.pdf
- dir2/download_ref/*.pdf
- ...

**输出目录**：<task_dir>/

**知识库**：`docs/references.yaml`

---

## 执行步骤

### 步骤 1：快速读取每篇 PDF 提取关键信息

对每篇论文，读取以下关键页面：

**第 1-3 页**（标题、摘要、引言）：
- 论文标题
- arXiv ID
- 作者和机构
- 发布时间
- 核心贡献（3-5 条）
- 主要创新点

**方法章节**（快速浏览）：
- 模型架构类型
- Vision Encoder 类型
- Language Model 类型（如有）
- 关键参数（参数量、输入分辨率等）
- 特殊设计

**实验章节**（重点读取表格）：
- 主要性能指标
- 基准测试结果
- 与竞品对比数据

**训练配置**（如有）：
- GPU 数量和类型
- 训练时长
- 数据集规模

**结论章节**（快速浏览）：
- 主要结论
- 局限性
- 未来方向

### 步骤 2：生成横向对比文档

创建文件：`<task_dir>/compare.md`

**参考模板结构**（10个章节）：
1. 基本信息对比
2. 核心贡献对比
3. 技术路线对比
4. 模型架构对比
5. 性能指标对比
6. 训练资源对比
7. 优劣势分析
8. 选型建议与深度对比（基于知识库）
9. 技术演进与未来方向
10. 参考资源汇总

**注意事项**：
- 数据必须来自实际 PDF
- 客观公正对比
- 基于知识库 `docs/references.yaml` 深度分析
- 跨 task1/2/3 引用资源

### 步骤 3：生成对比流程图

创建文件：`<task_dir>/compare.html`

**内容**：
- 架构并排对比图
- 性能雷达图
- 技术演进时间线
- 全部中文化

---

## -only-comp 与 -comp 的区别

| 特性 | -comp（完整模式） | -only-comp（快速模式） |
|------|-----------------|---------------------|
| 逐个深度分析 | ✅ 是（8章） | ❌ 否 |
| 生成 after_read_paper.md | ✅ 每篇都有 | ❌ 无 |
| 生成 analyse.html | ✅ 每篇都有 | ❌ 无 |
| 生成 compare.md | ✅ 是 | ✅ 是 |
| 生成 compare.html | ✅ 可选 | ✅ 是 |
| 数据来源 | 详细分析文档 | 直接读取 PDF |
| 处理时间 | 较长（完整分析） | 较短（快速提取） |
| 适用场景 | 深度研究 | 快速调研 |
| 对比深度 | 非常详细 | 适中 |

---

## 完整 Prompt 示例（-only-comp 模式）

```python
Task(
    subagent_type="general-purpose",
    description="快速对比分析（only-comp）",
    prompt=f"""
你需要快速对比 {n} 篇论文，生成横向对比文档。

## 任务信息

**模式**：仅对比模式（-only-comp）
**论文数量**：{n} 篇
**PDF 路径列表**：
1. {pdf_path_1}
2. {pdf_path_2}
3. ...

**输出目录**：{task_dir}/

**知识库**：`docs/references.yaml`

---

## 执行步骤

### 步骤 1：快速读取每篇 PDF 提取关键信息

对每篇论文执行：

1. **读取第 1-3 页**（标题、摘要、引言）
   - 提取：标题、arXiv ID、作者、机构、发布时间、核心贡献

2. **读取方法章节**（快速浏览）
   - 提取：架构类型、Vision Encoder、Language Model、关键参数

3. **读取实验章节**（重点读取表格）
   - 提取：性能指标、基准测试结果

4. **读取训练配置**（如有）
   - 提取：GPU、训练时长、数据规模

5. **读取结论**（快速浏览）
   - 提取：主要结论、局限性

**注意**：
- 每篇论文快速提取即可，不需要完整阅读
- 重点关注表格和图表中的数据
- 提取的信息必须准确

### 步骤 2：生成横向对比文档

创建文件：`{task_dir}/compare.md`

**完整章节结构（10章）**：
1. 基本信息对比
2. 核心贡献对比
3. 技术路线对比
4. 模型架构对比
5. 性能指标对比
6. 训练资源对比
7. 优劣势分析
8. 选型建议与深度对比（基于知识库）
9. 技术演进与未来方向
10. 参考资源汇总

**参考模板**：`.claude/skills/task_auto/comparison_template.md`

**知识库引用**：
- 跨 task1/2/3 使用相关资源
- 引用格式：`docs/references.yaml - task_X.category.resource`
- 推荐相关论文和工具

**质量要求**：
- ✅ 全文中文撰写
- ✅ 客观公正对比
- ✅ 基于知识库深度分析
- ✅ 提供具体选型建议

### 步骤 3：生成对比流程图

创建文件：`{task_dir}/compare.html`

**内容**：
- 架构并排对比图（Mermaid）
- 性能雷达图（Chart.js）
- 技术演进时间线
- 交互式对比表格
- 全部中文化

---

## 完成标准

- ✅ 已读取所有 PDF 的关键信息
- ✅ 生成 compare.md（10章完整结构）
- ✅ 生成 compare.html（交互式对比图）
- ✅ 基于知识库深度分析
- ✅ 跨 task1/2/3 引用资源
- ✅ 提供具体选型建议

完成后请告知：
1. 对比的主要发现
2. 各自的优势领域
3. 选型建议概要
4. 文件生成状态
"""
)
```

---

## 质量要求对比

### -comp 模式（完整模式）
- **优势**：对比深度高，细节丰富，有详细的8章分析支撑
- **劣势**：处理时间长，需要完整分析每篇论文
- **适合**：深度研究、学术写作、全面理解

### -only-comp 模式（快速模式）
- **优势**：速度快，适合快速调研和技术选型
- **劣势**：对比深度相对较浅，缺少详细分析文档
- **适合**：初步调研、快速选型、时间紧张

**建议**：
- 初次调研：使用 `-only-comp` 快速了解
- 深入研究：使用 `-comp` 完整分析
- 技术选型：根据时间预算选择
