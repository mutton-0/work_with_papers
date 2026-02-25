# SigLIP (Sigmoid Loss for Language Image Pre-Training)

## 基本信息

**完整名称**: Sigmoid Loss for Language Image Pre-Training
**论文**: Sigmoid Loss for Language Image Pre-Training
**arXiv ID**: 2303.15343
**发表**: ICCV 2023
**机构**: Google Research
**主要作者**: Xiaohua Zhai, Basil Mustafa, Alexander Kolesnikov, Lucas Beyer

## 论文和资源

### 论文
- ✅ [SigLIP_Sigmoid_Loss.pdf](papers/SigLIP_Sigmoid_Loss.pdf)
- arXiv: https://arxiv.org/abs/2303.15343

### 代码
- 官方实现: https://github.com/google-research/big_vision
- HuggingFace: https://huggingface.co/docs/transformers/model_doc/siglip

### 权重
- HuggingFace Hub: `google/siglip-*`
- 多种规模和分辨率版本

## 核心创新

1. **Sigmoid损失替代Softmax**: 简化对比学习，无需全局归一化
2. **更高效的训练**: 可使用更小的batch size
3. **更好的性能**: 在多个基准上超过CLIP
4. **Pair-wise损失**: 独立处理每个图文对

## 架构概览

```
图像                           文本
  ↓                             ↓
Vision Encoder              Text Encoder
(ViT)                      (Transformer)
  ↓                             ↓
图像特征 [B, D]              文本特征 [B, D]
  ↓                             ↓
       Pair-wise相似度
             ↓
      Sigmoid Binary Loss
       (每对独立判断)
```

### 关键差异 vs CLIP

**CLIP**:
- Softmax over全局batch
- 需要大batch size (32k+)
- 对比所有负样本

**SigLIP**:
- Sigmoid over每个pair
- 可用小batch size
- 独立的二分类

## 损失函数对比

### CLIP损失
```
L_CLIP = -log(exp(sim(i,t)/τ) / Σ_j exp(sim(i,t_j)/τ))
```
- 需要normalize over整个batch
- 计算复杂度高
- 需要大batch size

### SigLIP损失
```
L_SigLIP = -log(sigmoid(z·y·sim(i,t)))
```
- z: temperature parameter
- y: +1 (正对) or -1 (负对)
- 每对独立计算
- 简单高效

## 模型变体

| 模型 | Vision | 分辨率 | 参数量 | Zero-shot ImageNet |
|------|--------|--------|--------|-------------------|
| SigLIP Base | ViT-B/16 | 224 | 150M | 82.0% |
| SigLIP Large | ViT-L/16 | 256 | 400M | 84.5% |
| SigLIP So400m | ViT-So400m | 384 | 800M | 86.2% |

## 性能指标

### 零样本分类
- ImageNet: 84.5% (ViT-L/16@256)
- ImageNet-V2: 77.2%
- ImageNet-Sketch: 61.8%
- 平均38个数据集: 超过CLIP

### 图文检索
- COCO: 59.4% Image→Text Recall@1
- Flickr30K: 90.1% Image→Text Recall@1

### 优势
- 在小batch size下也能达到好性能
- 训练稳定性更好
- 收敛速度更快

## 训练细节

### 数据
- **规模**: WebLI数据集，约10B图文对
- **质量**: 高质量的alt-text数据
- **多样性**: 多语言支持

### 训练配置
- **Batch size**: 可用16k (相比CLIP的32k)
- **优化器**: AdamW
- **学习率**: Cosine schedule
- **温度参数**: 可学习的z参数
- **负样本**: batch内所有其他图文对

## 在VLA中的应用

SigLIP作为CLIP的改进版本：
- **更易训练**: 降低训练门槛
- **更好性能**: 零样本能力更强
- **更高效**: 适合资源受限场景
- **应用场景**:
  - 替代CLIP作为视觉编码器
  - 多模态预训练
  - 零样本学习

## 优缺点

### 优势
- 训练更高效（小batch也能工作）
- 性能优于CLIP
- 实现简单
- 训练稳定

### 局限
- 需要大规模高质量数据
- 相比CLIP生态较新
- 社区支持相对少

## 与CLIP对比

| 维度 | CLIP | SigLIP |
|------|------|--------|
| 损失函数 | Softmax (全局) | Sigmoid (pair-wise) |
| Batch size | 需要32k+ | 16k可用 |
| 训练难度 | 较高 | 较低 |
| 性能 | 基线 | +2-3% |
| 训练速度 | 基线 | 更快 |

## 后续工作

- SigLIP在多个MLLM中被采用
- 与DINOv2结合的探索
- 多语言扩展

## 待完成

- [ ] 详细架构分析 (analysis/architecture.md)
- [ ] 训练方法详解 (analysis/training.md)
- [ ] 性能分析 (analysis/performance.md)
- [ ] 架构流程图 (analysis/flowchart.html)
- [ ] 与CLIP对比 (analysis/clip_comparison.md)
- [ ] 代码分析 (code/key_modules.md)
- [ ] 使用示例 (code/usage_example.py)

---

最后更新: 2026-02-25
