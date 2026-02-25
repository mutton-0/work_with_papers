# ViT (Vision Transformer)

## 基本信息

**完整名称**: Vision Transformer
**论文**: An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale
**arXiv ID**: 2010.11929
**发表**: ICLR 2021
**机构**: Google Research, Brain Team
**主要作者**: Alexei Dosovitskiy et al.

## 论文和资源

### 论文
- ✅ [ViT_An_Image_is_Worth_16x16_Words.pdf](papers/ViT_An_Image_is_Worth_16x16_Words.pdf)
- arXiv: https://arxiv.org/abs/2010.11929

### 代码
- 官方实现: https://github.com/google-research/vision_transformer
- HuggingFace: https://huggingface.co/docs/transformers/model_doc/vit

### 权重
- ImageNet-21K预训练: 多种规模 (Base, Large, Huge)
- HuggingFace Model Hub: `google/vit-*`

## 核心创新

1. **纯Transformer架构**: 首次将Transformer成功应用于图像识别，无需卷积层
2. **Patch Embedding**: 将图像分割为16x16的patch，作为序列输入
3. **位置编码**: 可学习的1D位置编码
4. **CLS Token**: 用于分类的特殊token

## 架构概览

```
图像输入 (224x224x3)
  ↓
Patch Embedding (16x16 patches → 196 tokens)
  ↓
加入CLS token + 位置编码
  ↓
Transformer Encoder (L层)
  - Multi-Head Self-Attention
  - MLP (FFN)
  ↓
提取CLS token
  ↓
分类头 (MLP)
  ↓
类别输出
```

## 模型变体

| 模型 | 层数 | 隐藏维度 | MLP维度 | Heads | 参数量 |
|------|------|---------|---------|-------|--------|
| ViT-Base | 12 | 768 | 3072 | 12 | 86M |
| ViT-Large | 24 | 1024 | 4096 | 16 | 304M |
| ViT-Huge | 32 | 1280 | 5120 | 16 | 632M |

## 性能指标

### ImageNet分类
- ViT-Huge (ImageNet-21K预训练): 88.55% Top-1 Accuracy
- ViT-Large (ImageNet-21K预训练): 87.76% Top-1 Accuracy
- ViT-Base (ImageNet-21K预训练): 84.15% Top-1 Accuracy

## 训练细节

- **预训练数据**: ImageNet-21K (14M images), JFT-300M (300M images)
- **优化器**: Adam (β1=0.9, β2=0.999)
- **学习率**: Base LR with linear warmup and decay
- **数据增强**: RandAugment, MixUp
- **正则化**: Weight decay, Dropout, Stochastic depth

## 在VLA中的应用

ViT作为视觉编码器广泛应用于VLA模型：
- InternVL系列使用ViT作为基础encoder
- 多个MLLM使用ViT提取视觉特征
- 通常与CLIP等多模态预训练结合

## 优缺点

### 优势
- 纯Transformer架构，易于扩展
- 在大规模数据上表现优异
- 与NLP Transformer统一架构，便于多模态融合

### 局限
- 需要大量数据才能收敛
- 对图像分辨率敏感
- 计算成本较高

## 后续工作

- DeiT: 数据高效的训练策略
- Swin Transformer: 层次化设计
- BEiT: 自监督预训练
- MAE: 掩码自编码器

## 待完成

- [ ] 详细架构分析 (analysis/architecture.md)
- [ ] 训练方法详解 (analysis/training.md)
- [ ] 性能分析 (analysis/performance.md)
- [ ] 架构流程图 (analysis/flowchart.html)
- [ ] 代码分析 (code/key_modules.md)
- [ ] 使用示例 (code/usage_example.py)

---

最后更新: 2026-02-25
