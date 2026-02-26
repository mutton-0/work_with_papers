# 视觉编码器优化指南

## 概述

本文档汇总主流视觉编码器（ViT、CLIP、DINOv2、SigLIP、EVA）的优化建议。

## 1. ViT (Vision Transformer)

### 核心特点
- Patch-based处理
- 自注意力机制
- 位置编码

### 优化建议

**模型配置**：

| 变体 | 参数量 | Patch Size | 隐藏维度 | 层数 | 头数 |
|------|--------|-----------|---------|------|------|
| ViT-B/16 | 86M | 16×16 | 768 | 12 | 12 |
| ViT-L/16 | 307M | 16×16 | 1024 | 24 | 16 |
| ViT-H/14 | 632M | 14×14 | 1280 | 32 | 16 |

**训练优化**：

```python
# ViT训练配置
config = {
    'patch_size': 16,
    'embed_dim': 768,
    'depth': 12,
    'num_heads': 12,
    'mlp_ratio': 4.0,
    'qkv_bias': True,
    'drop_rate': 0.0,
    'attn_drop_rate': 0.0,
}

# 学习率调度
lr_schedule = {
    'base_lr': 1e-3,
    'warmup_epochs': 5,
    'min_lr': 1e-5,
    'decay_type': 'cosine',
}
```

**推理加速**：

```python
import torch

# Flash Attention加速
model.set_use_flash_attention(True)

# INT8量化
from torch.quantization import quantize_dynamic
model_int8 = quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)

# 减少输入分辨率
# 384×384 → 224×224 (速度×2.5, 精度-1.2%)
```

## 2. CLIP (Contrastive Language-Image Pre-training)

### 核心特点
- 对比学习
- 图像-文本对齐
- Zero-shot能力

### 优化建议

**对比学习配置**：

```python
class CLIPLoss(nn.Module):
    def __init__(self, temperature=0.07):
        super().__init__()
        self.temperature = temperature
    
    def forward(self, image_features, text_features):
        # L2归一化
        image_features = F.normalize(image_features, dim=-1)
        text_features = F.normalize(text_features, dim=-1)
        
        # 计算相似度
        logits = torch.matmul(image_features, text_features.t()) / self.temperature
        
        # 对比损失
        labels = torch.arange(len(logits)).to(logits.device)
        loss_i = F.cross_entropy(logits, labels)
        loss_t = F.cross_entropy(logits.t(), labels)
        
        return (loss_i + loss_t) / 2
```

**温度参数优化**：

$$
\tau \in [0.01, 0.1]
$$

- $\tau = 0.07$：标准配置
- $\tau = 0.05$：更锐利的分布（难样本挖掘）
- $\tau = 0.1$：更平滑的分布（泛化）

**数据增强**：

```python
from torchvision import transforms

train_transform = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.9, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(0.4, 0.4, 0.4),
    transforms.RandomGrayscale(p=0.2),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])
```

## 3. DINOv2 (Self-Distillation with No Labels)

### 核心特点
- 自监督学习
- 知识蒸馏
- 高质量特征

### 优化建议

**蒸馏配置**：

```python
class DINOLoss(nn.Module):
    def __init__(self, out_dim, teacher_temp=0.04, student_temp=0.1):
        super().__init__()
        self.teacher_temp = teacher_temp
        self.student_temp = student_temp
        self.center = torch.zeros(1, out_dim)
    
    def forward(self, student_output, teacher_output):
        # Teacher sharpening
        teacher_out = F.softmax((teacher_output - self.center) / self.teacher_temp, dim=-1)
        
        # Student smoothing
        student_out = F.log_softmax(student_output / self.student_temp, dim=-1)
        
        # Cross-entropy
        loss = -torch.sum(teacher_out * student_out, dim=-1).mean()
        
        # 更新center
        self.center = self.center * 0.9 + teacher_output.mean(dim=0, keepdim=True) * 0.1
        
        return loss
```

**Multi-crop训练**：

```python
# 全局视图：2个 @ 224×224
global_crops = [RandomResizedCrop(224, scale=(0.4, 1.0))]

# 局部视图：8个 @ 96×96
local_crops = [RandomResizedCrop(96, scale=(0.05, 0.4)) for _ in range(8)]

# Teacher只看全局，Student看全部
teacher_crops = global_crops
student_crops = global_crops + local_crops
```

## 4. SigLIP (Sigmoid Loss for Language-Image Pre-training)

### 核心特点
- Sigmoid损失（替代Softmax）
- 更好的批次效率
- 简化训练

### 优化建议

**Sigmoid损失**：

```python
class SigLIPLoss(nn.Module):
    def __init__(self, temperature=10.0, bias=-10.0):
        super().__init__()
        self.temperature = temperature
        self.bias = bias
    
    def forward(self, image_features, text_features, labels):
        # 归一化
        image_features = F.normalize(image_features, dim=-1)
        text_features = F.normalize(text_features, dim=-1)
        
        # 相似度
        logits = torch.matmul(image_features, text_features.t())
        logits = logits * self.temperature + self.bias
        
        # Sigmoid BCE损失
        loss = F.binary_cross_entropy_with_logits(logits, labels)
        
        return loss
```

**优势**：
- 不需要全局批次归一化
- 支持更小的批次大小
- 训练更稳定

**配置对比**：

| 参数 | CLIP | SigLIP |
|------|------|--------|
| 损失函数 | Softmax | Sigmoid |
| 批次大小 | 32K+ | 2K+ |
| 温度 | 0.07 | 10.0 |
| 偏置 | - | -10.0 |

## 5. EVA (Exploring the Limits of Masked Visual Representation Learning)

### 核心特点
- Masked Image Modeling (MIM)
- 大规模预训练
- CLIP教师指导

### 优化建议

**掩码策略**：

```python
def random_masking(x, mask_ratio=0.75):
    """
    x: (B, N, D) 输入patch序列
    mask_ratio: 掩码比例
    """
    B, N, D = x.shape
    len_keep = int(N * (1 - mask_ratio))
    
    # 随机shuffle
    noise = torch.rand(B, N, device=x.device)
    ids_shuffle = torch.argsort(noise, dim=1)
    ids_restore = torch.argsort(ids_shuffle, dim=1)
    
    # 保留前len_keep个
    ids_keep = ids_shuffle[:, :len_keep]
    x_masked = torch.gather(x, dim=1, index=ids_keep.unsqueeze(-1).repeat(1, 1, D))
    
    # 生成mask
    mask = torch.ones([B, N], device=x.device)
    mask[:, :len_keep] = 0
    mask = torch.gather(mask, dim=1, index=ids_restore)
    
    return x_masked, mask, ids_restore
```

**重建损失**：

```python
def reconstruction_loss(pred, target, mask):
    """
    pred: (B, N, D) 预测
    target: (B, N, D) 目标（CLIP特征）
    mask: (B, N) 掩码位置
    """
    # 仅计算被掩码位置的损失
    loss = F.mse_loss(pred, target, reduction='none')
    loss = (loss * mask.unsqueeze(-1)).sum() / mask.sum()
    return loss
```

## 编码器选择指南

### 按任务选择

| 任务 | 推荐编码器 | 原因 |
|------|----------|------|
| 图像分类 | ViT, DINOv2 | 高精度特征 |
| Zero-shot分类 | CLIP, SigLIP | 文本对齐 |
| 目标检测 | DINOv2, EVA | 局部特征好 |
| 图像检索 | CLIP | 语义理解 |
| VLM backbone | EVA, CLIP | 多模态能力 |

### 按资源选择

**GPU内存受限**：
- ViT-B/16 (86M)
- CLIP-B/16 (86M)

**计算受限**：
- ViT-B/16 @ 224×224
- SigLIP-B/16

**追求性能**：
- EVA-CLIP-G (1.1B)
- DINOv2-G (1.1B)

## 实现示例

### ViT特征提取

```python
import torch
from transformers import AutoModel, AutoImageProcessor

# 加载模型
model = AutoModel.from_pretrained('google/vit-base-patch16-224')
processor = AutoImageProcessor.from_pretrained('google/vit-base-patch16-224')

# 提取特征
image = load_image('image.jpg')
inputs = processor(images=image, return_tensors='pt')

with torch.no_grad():
    outputs = model(**inputs)
    features = outputs.last_hidden_state[:, 0]  # CLS token

print(f"Features shape: {features.shape}")  # (1, 768)
```

### CLIP Zero-shot分类

```python
import torch
from transformers import CLIPModel, CLIPProcessor

model = CLIPModel.from_pretrained('openai/clip-vit-base-patch16')
processor = CLIPProcessor.from_pretrained('openai/clip-vit-base-patch16')

# 准备输入
image = load_image('cat.jpg')
text = ['a photo of a cat', 'a photo of a dog', 'a photo of a bird']

inputs = processor(text=text, images=image, return_tensors='pt', padding=True)

# 推理
with torch.no_grad():
    outputs = model(**inputs)
    logits_per_image = outputs.logits_per_image
    probs = logits_per_image.softmax(dim=1)

print(f"Probabilities: {probs}")  # [[0.95, 0.03, 0.02]]
```

## 训练技巧总结

### 通用技巧

1. **数据增强**：强增强（CLIP）vs 弱增强（ViT）
2. **学习率调度**：Cosine with warmup
3. **批次大小**：越大越好（对比学习）
4. **混合精度**：BF16/FP16加速
5. **梯度累积**：模拟大批次

### 特定技巧

**ViT**：
- LayerScale稳定训练
- Stochastic Depth正则化

**CLIP**：
- 大批次（32K+）
- 温度参数调优

**DINOv2**：
- EMA teacher
- Multi-crop策略

**SigLIP**：
- Sigmoid损失
- 小批次友好

**EVA**：
- CLIP教师指导
- 高掩码比例（75%）

## 参考资源

### 论文

- ViT: arXiv:2010.11929
- CLIP: arXiv:2103.00020
- DINOv2: arXiv:2304.07193
- SigLIP: arXiv:2303.15343
- EVA: arXiv:2211.07636

### 代码

- ViT: https://github.com/google-research/vision_transformer
- CLIP: https://github.com/openai/CLIP
- DINOv2: https://github.com/facebookresearch/dinov2
- EVA: https://github.com/baaivision/EVA

---

**文档版本**：v1.0  
**更新时间**：2026-02-26  
**作者**：Claude Code Analysis Team
