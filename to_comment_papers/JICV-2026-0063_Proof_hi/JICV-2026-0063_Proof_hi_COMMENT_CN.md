# JICV-2026-0063 审稿意见中文翻译与审查报告

**论文**：Reinforcement Learning Agent Embedded in Roadside Units to Implement an Adaptive Variable Speed Limit System in a Cooperative Intelligent Transportation Systems Environment

## 总评（翻译）

作者提出了一个嵌入路侧单元（RSU）的 Deep Q-Learning 可变限速（VSL）智能体，仅依靠稀疏网联车（CV）观测重构交通状态，并通过"穷举奖励函数评估 → 代理模型预训练 → SUMO 少样本精调"的三阶段流程进行训练。论文的落地部署视角有价值，迭代式奖励函数分析（图 3）与 Section 5 的增量式多 RSU 评估信息量大，行文组织总体良好，对局限性的讨论也比较诚实。但在发表前仍有若干方法学与呈现问题需要解决。**推荐结论：Major Revision（大修）**。

> 注：参照参考 comment 惯例，正面评价并入总评段，编号意见均为问题/建议。

## 逐条意见（翻译 + 审查结果）

### 1. [Major] 场景单一，部署性宣称过强

**翻译**：全部训练与评估仅基于单一场景——3 车道匀质高速公路、固定的 2 分钟下游阻断（Section 3.1）。鉴于标题和摘要都强调真实部署能力，该宣称显得夸大。作者应至少补充一种其他几何/需求场景，或明确弱化部署性表述。

**审查**：✅ 核实通过。Section 3.1（第 4 页）原文："The simulation scenario used throughout is a 3-lane homogeneous freeway where a downstream boundary blockage of 2 minutes, applied after a 7-minute warm-up period at 70% capacity (2130 veh/h/lane)"；第 12 页 limitations 也自承 "restricted to a single incident type on a homogeneous, straight freeway"。

### 2. [Major] 对比基线不足，代理预训练优势未经消融验证

**翻译**：对比实验（Section 4.1）只包含基于 SPECIALIST 的 Full CV 基准和无控制基线，没有与任何已有 RL-VSL 方法（如 Han et al., 2022；Kušić et al., 2021b）比较。此外 Section 3.5 声称同等算力预算下纯 SUMO 训练"不太可能达到"预训练智能体的水平，属于断言而非证明，需要补充直接在 SUMO 中训练的消融实验。

**审查**：✅ 核实通过。Section 4.1（第 8 页）确认 SPECIALIST 改编版（Fauchet et al., 2022）为 "primary benchmark"，无其他 RL 方法对比；Section 3.5 Step 3b（第 6 页）原文："SUMO training alone from a random policy would be unlikely to match within the same computational budget"，引语准确。

### 3. [Major] 奖励函数选择仅用单一固定随机种子

**翻译**：奖励函数通过在单一固定随机种子下穷举评估 4096 个策略选出（Section 3.2–3.3），存在 R6 过拟合到某一次随机实现的风险，且选择标准本身是定性的。请在多个种子下量化奖励排序的稳健性。

**审查**：✅ 核实通过。Section 3.2（第 4–5 页）原文："All 4096 strategies are exhaustively evaluated in SUMO with a fixed random seed to eliminate stochasticity"（4^6 = 4096）；Section 3.3 中 R1–R6 的分析为定性描述。

### 4. [Minor] 代理模型与状态重构模型细节不足

**翻译**：代理模型 M（Section 3.4）和基于深度学习的状态重构模型（Section 5.2）描述不充分：网络结构、输入归一化、MAE = 0.039（Section 3.4）与 MAE = 0.1389（Section 5.2）的单位均不明确，难以判断代理误差如何传导到策略质量。

**审查**：✅ 核实通过。Section 3.4（第 6 页）只说 surrogate 是 "a deep neural network trained on the Step 1 dataset using MAE as the loss function"，收敛到 MAE = 0.039；Section 5.2（第 11 页）给出重构模型 MAE = 0.1389，"architecturally similar to the surrogate model"。两处均未给出结构细节与单位。

### 5. [Minor] 部分表述强于实际结果

**翻译**：摘要称 "MPR = 30% 起即可有效缓解激波"，但 Section 4.2 报告 MPR = 30% 时激波"被削弱但未完全消除"，MPR 更低时两系统在部分种子下劣于无控制基线，且 MPR ≥ 50% 时 Full CV 系统均值指标更优。请让摘要和结论与这些结果保持一致。

**审查**：✅ 核实通过。摘要原文："effective shockwave mitigation from MPR = 30%"；Section 4.2（第 8 页）原文："At MPR = 30%, the shockwave is attenuated but not fully eliminated"、"At MPR < 30%, both systems show degraded performance relative to the no-control baseline for some seeds"、"At MPR ≥ 50%, the Full CV-based system achieves better mean KPIs"。

### 6. [Minor] 排版与格式问题

**翻译**：Section 2.3（第 3 页）在"68 个可行动作"表述后残留孤立的 "4^4 = 256"；第 9 页图 6 出现在图 5 之前；Section 2.2 与 2.3 中状态/动作 "shape" 定义应编号为正式公式；参考文献列表（第 13–14 页）引用格式不统一（如部分条目加粗）。

**审查**：✅ 核实通过。Section 2.3（第 3 页）末尾原文："…to 68 admissible actions in the complete training phase. 4^4 = 256."；第 9 页 Figure 6 图注出现在 Figure 5 图注之前；S_t_shape（Section 2.2）/ a_t_shape（Section 2.3）定义无公式编号；第 13–14 页参考文献存在加粗条目（如 Glasson et al., Lopez et al.）与普通条目混排。注：稿件中的模板占位文本（作者单位、"E-mail: xxxxxx"、红色编辑说明）属期刊投稿系统痕迹，按规则不写入 comment。

## 缩写核对表

comment 中出现的所有缩写及其在原 PDF 中的全称与出处：

| 缩写 | PDF 中的全称 | 出处 |
| --- | --- | --- |
| RL | Reinforcement Learning | 摘要："Reinforcement Learning (RL)-based" |
| VSL | Variable Speed Limit | 摘要："Variable Speed Limit (VSL)" |
| RSU | Roadside Unit | 摘要："Roadside Unit (RSU)"；注意 Section 1.5 写作 "Road Side Unit (RSU)"，全文两种写法并存，可提示作者统一 |
| CV | Connected Vehicle | 摘要："Connected Vehicle (CV) observations" |
| MPR | Market Penetration Rate | 摘要："CV Market Penetration Rates (MPR)"；Section 1.2 "Market Penetration Rate (MPR)" |
| MAE | Mean Absolute Error | Section 3.4（第 6 页）："using Mean Absolute Error (MAE) as the loss function" |
| DQL | Deep Q-Learning | Section 1.5（第 2 页）："Deep Q-Learning (DQL), which approximates Q-values" |
| C-ITS | Cooperative Intelligent Transportation System | 摘要："Cooperative Intelligent Transportation System (C-ITS)" |
| DL | deep learning | ⚠️ PDF 未正式定义该缩写：正文写 "a deep learning model"（Section 5.2），但 5.2 节标题、图 7 说明及图 8 图例直接用 "DL" 而无 "(DL)" 定义，可作为格式类意见素材 |
| SUMO | （未展开） | ⚠️ PDF 仅以专名引用 "SUMO, (Lopez et al, 2018)"（Section 1 第 1 页），全文未给出全称 Simulation of Urban MObility |
| SPECIALIST | （未展开） | ⚠️ PDF 仅作为算法名引用（Hegyi et al., 2008，Section 4.1），未给出原始缩写展开 |

## 审查总结

| 项目 | 结果 |
| --- | --- |
| 意见总数 | 6（3 Major / 3 Minor），正面评价并入总评段 |
| 核实通过 | 6（总评段中图 3 / Section 5 的正面表述亦核实：Figure 3 见第 5 页；Section 5.1 第 8 页原文 "This incremental design allows the contribution of each mechanism to be isolated"） |
| 发现幻觉并修正 | 0 |
| 缩写核对 | 11 个；8 个在 PDF 中找到明确全称定义，3 个（DL、SUMO、SPECIALIST）PDF 未正式展开，另发现 RSU 全称拼写不一致 |

全部 7 条意见的 Section/图表/页码定位、数字（4096、68、MAE 0.039/0.1389、MPR 阈值）与原文引语均与 PDF 一致，未发现幻觉，COMMENT.md 无需修改。
