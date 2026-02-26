# [Knowledge] 视觉与多模态编码器架构

## 目录

1. [编码器概述](#编码器概述)
2. [CLIP系列编码器](#clip系列编码器)
3. [ViT系列编码器](#vit系列编码器)
4. [Q-Former架构](#q-former架构)
5. [Linear Projector](#linear-projector)
6. [MLP Projector](#mlp-projector)
7. [Perceiver Resampler](#perceiver-resampler)
8. [高分辨率编码方案](#高分辨率编码方案)
9. [视频编码方案](#视频编码方案)
10. [编码器对比与选择](#编码器对比与选择)

---

## 编码器概述

### 多模态模型基本架构

经典MLLM (Multi-modal Large Language Model) 架构:

```
Modality Encoder (视觉/音频等)
    ↓
Connector/Projector (模态对齐)
    ↓
LLM Backbone (语言模型)
    ↓
Output Projector (可选,用于生成)
    ↓
Modality Generator (可选)
```

### 编码器的作用

1. **特征提取**: 将原始信号(图像/视频/音频)转换为高维向量表示
2. **降维压缩**: 减少token数量,降低计算开销
3. **语义对齐**: 将不同模态映射到统一语义空间

### 编码器分类

| 类别 | 代表 | 特点 | 应用 |
|------|------|------|------|
| **Visual-Text Encoder** | CLIP, SigLIP | 图文对齐预训练 | 最常用 |
| **Pure Vision Encoder** | ViT, DINOv2 | 纯视觉自监督 | 高质量特征 |
| **Unified Encoder** | ImageBind, LanguageBind | 多模态统一编码 | 预训练 |
| **Connector** | Q-Former, Resampler | 模态桥接 | 对齐层 |

---

## CLIP系列编码器

### CLIP (Contrastive Language-Image Pre-training)

#### 核心思想

通过对比学习在图像-文本对上进行预训练,学习对齐的多模态表示。

#### 训练目标

对于batch中的N个图文对$$(I_i, T_i)$$,训练目标是最大化正样本对的相似度,最小化负样本对的相似度。

损失函数:

$$\mathcal{L}_{\text{CLIP}} = -\frac{1}{N}\sum_{i=1}^{N} \left[ \log \frac{\exp(s_{i,i}/\tau)}{\sum_{j=1}^{N}\exp(s_{i,j}/\tau)} + \log \frac{\exp(s_{i,i}/\tau)}{\sum_{j=1}^{N}\exp(s_{j,i}/\tau)} \right]$$

其中:
- $$s_{i,j} = \text{sim}(f_I(I_i), f_T(T_j))$$为图像$$i$$和文本$$j$$的相似度
- $$\tau$$为温度超参数(通常0.07)
- $$f_I, f_T$$分别为图像和文本编码器

#### 架构实现

**Vision Encoder** (ViT-L/14):

```python
class CLIPVisionTransformer(nn.Module):
    def __init__(
        self,
        image_size=224,
        patch_size=14,
        width=1024,
        layers=24,
        heads=16
    ):
        super().__init__()

        # Patch embedding
        self.conv1 = nn.Conv2d(
            in_channels=3,
            out_channels=width,
            kernel_size=patch_size,
            stride=patch_size,
            bias=False
        )

        # 位置编码
        scale = width ** -0.5
        self.positional_embedding = nn.Parameter(
            scale * torch.randn((image_size // patch_size) ** 2 + 1, width)
        )

        # CLS token
        self.class_embedding = nn.Parameter(scale * torch.randn(width))

        # Transformer blocks
        self.transformer = Transformer(width, layers, heads)

        # Layer norm
        self.ln_post = nn.LayerNorm(width)

        # Projection to共享空间
        self.proj = nn.Parameter(scale * torch.randn(width, 768))

    def forward(self, x):
        # x: [B, 3, 224, 224]

        # Patch embedding
        x = self.conv1(x)  # [B, width, 16, 16]
        x = x.reshape(x.shape[0], x.shape[1], -1)  # [B, width, 256]
        x = x.permute(0, 2, 1)  # [B, 256, width]

        # 添加CLS token
        x = torch.cat([
            self.class_embedding.unsqueeze(0).unsqueeze(0).expand(x.shape[0], -1, -1),
            x
        ], dim=1)  # [B, 257, width]

        # 添加位置编码
        x = x + self.positional_embedding

        # Transformer
        x = self.transformer(x)

        # 提取CLS token并投影
        x = self.ln_post(x[:, 0, :])
        if self.proj is not None:
            x = x @ self.proj

        return x  # [B, 768]
```

**Text Encoder** (Transformer):

```python
class CLIPTextTransformer(nn.Module):
    def __init__(
        self,
        vocab_size=49408,
        max_length=77,
        width=512,
        layers=12,
        heads=8
    ):
        super().__init__()

        self.token_embedding = nn.Embedding(vocab_size, width)
        self.positional_embedding = nn.Parameter(torch.randn(max_length, width))
        self.transformer = Transformer(width, layers, heads)
        self.ln_final = nn.LayerNorm(width)
        self.text_projection = nn.Parameter(torch.randn(width, 768))

    def forward(self, text):
        # text: [B, max_length]

        x = self.token_embedding(text)  # [B, max_length, width]
        x = x + self.positional_embedding
        x = self.transformer(x)
        x = self.ln_final(x)

        # 提取EOS token
        x = x[torch.arange(x.shape[0]), text.argmax(dim=-1)] @ self.text_projection

        return x  # [B, 768]
```

#### 训练配置

**数据集**:
- 规模: 4亿图文对 (WIT dataset)
- 来源: 网络爬取
- 过滤: 去除NSFW、低质量图像

**超参数**:
```python
config = {
    "batch_size": 32768,  # 大batch size至关重要
    "learning_rate": 5e-4,
    "weight_decay": 0.2,
    "warmup_steps": 10000,
    "total_steps": 400000,
    "temperature": 0.07,
    "optimizer": "AdamW",
    "mixed_precision": "fp16"
}
```

#### CLIP变体

**CLIP-ViT-L/14** (最常用):
- 参数量: 428M
- 分辨率: 224×224
- Patch size: 14×14
- 特征维度: 768
- 输出tokens: 257 (1个CLS + 256个patch)

**CLIP-ViT-L/14@336px**:
- 分辨率: 336×336
- Patch size: 14×14
- 输出tokens: 577 (1个CLS + 576个patch)
- 用途: 高分辨率任务

#### 在MLLM中的应用

```python
# LLaVA-1.5 使用方式
vision_tower = CLIPVisionModel.from_pretrained("openai/clip-vit-large-patch14-336")
vision_tower.requires_grad_(False)  # 通常冻结

# 提取特征
image_features = vision_tower(pixel_values).last_hidden_state  # [B, 577, 1024]

# 去除CLS token (可选)
image_features = image_features[:, 1:]  # [B, 576, 1024]
```

### SigLIP (Sigmoid Loss for Language Image Pre-training)

#### 核心改进

CLIP使用softmax对比损失,需要在batch内计算全局归一化。SigLIP改用sigmoid损失,使每个样本对独立。

#### 损失函数对比

**CLIP损失** (batch内相互依赖):
```python
logits = image_embeds @ text_embeds.T / temperature  # [N, N]
labels = torch.arange(N, device=logits.device)
loss_i = F.cross_entropy(logits, labels)  # image -> text
loss_t = F.cross_entropy(logits.T, labels)  # text -> image
loss = (loss_i + loss_t) / 2
```

**SigLIP损失** (样本对独立):
```python
# 对每个图文对独立计算
for i in range(N):
    for j in range(N):
        logit = scale * similarity(image[i], text[j]) + bias
        label = 1.0 if i == j else -1.0
        loss += -torch.log(torch.sigmoid(logit * label))
```

数学表达:

$$\mathcal{L}_{\text{SigLIP}} = -\sum_{i,j} \log \sigma\left( z_{i,j} \cdot y_{i,j} \right)$$

其中:
- $$z_{i,j} = s \cdot \text{sim}(I_i, T_j) + b$$
- $$y_{i,j} = \begin{cases} 1 & \text{if } i=j \\ -1 & \text{otherwise} \end{cases}$$
- $$s$$为scale参数(可学习)
- $$b$$为bias参数(可学习)

#### 优势分析

**训练稳定性**:
- 不受batch size限制: 小batch也能有效训练
- 无需大规模分布式: 单机8卡即可训练

**参数效率**:
- SigLIP-400M: 仅400M参数
- 性能超越: CLIP-ViT-L (428M)

**计算效率**:
- 无需计算全局softmax
- 内存占用更少

#### SigLIP-400M架构

```python
class SigLIPVisionTransformer(nn.Module):
    def __init__(self):
        super().__init__()
        self.config = {
            "image_size": 384,
            "patch_size": 14,
            "hidden_size": 1152,  # 比CLIP更宽
            "num_layers": 27,     # 比CLIP更深
            "num_heads": 16,
            "mlp_ratio": 3.7      # 非标准比例
        }
```

**关键差异**:
- 移除CLS token: 直接使用全局平均池化
- 注意力偏置: 添加可学习的相对位置偏置
- 层归一化: 使用LayerScale技术

#### 代码示例

```python
from transformers import AutoModel, AutoProcessor

# 加载SigLIP
model = AutoModel.from_pretrained("google/siglip-so400m-patch14-384")
processor = AutoProcessor.from_pretrained("google/siglip-so400m-patch14-384")

# 编码图像
inputs = processor(images=image, return_tensors="pt")
image_features = model.get_image_features(**inputs)  # [B, 1152]

# 编码文本
inputs = processor(text=["a photo of a cat"], return_tensors="pt")
text_features = model.get_text_features(**inputs)  # [B, 1152]

# 计算相似度
similarity = torch.cosine_similarity(image_features, text_features)
```

#### 应用场景

**推荐使用SigLIP的情况**:
1. 资源受限: 显存/算力有限
2. 小batch训练: batch size < 1024
3. 性能优先: 需要最佳zero-shot性能

**典型应用**:
- OpenVLA: 使用SigLIP-400M作为视觉编码器
- Pi-0.5: 同样采用SigLIP-400M
- PaliGemma: 原生集成SigLIP

---

## ViT系列编码器

### 标准ViT (Vision Transformer)

#### 核心思想

将图像切分为固定大小的patch,将每个patch当作token,输入Transformer。

#### 架构实现

**Patch Embedding**:

将图像$$I \in \mathbb{R}^{H \times W \times 3}$$切分为$$N = \frac{HW}{P^2}$$个patch,每个patch大小为$$P \times P$$。

```python
class PatchEmbed(nn.Module):
    def __init__(self, img_size=224, patch_size=16, in_chans=3, embed_dim=768):
        super().__init__()
        self.num_patches = (img_size // patch_size) ** 2

        # 用卷积实现patch embedding
        self.proj = nn.Conv2d(
            in_chans, embed_dim,
            kernel_size=patch_size,
            stride=patch_size
        )

    def forward(self, x):
        # x: [B, 3, 224, 224]
        x = self.proj(x)  # [B, 768, 14, 14]
        x = x.flatten(2).transpose(1, 2)  # [B, 196, 768]
        return x
```

**完整ViT**:

```python
class VisionTransformer(nn.Module):
    def __init__(
        self,
        img_size=224,
        patch_size=16,
        in_chans=3,
        num_classes=1000,
        embed_dim=768,
        depth=12,
        num_heads=12,
        mlp_ratio=4.0
    ):
        super().__init__()

        # Patch embedding
        self.patch_embed = PatchEmbed(img_size, patch_size, in_chans, embed_dim)
        num_patches = self.patch_embed.num_patches

        # CLS token
        self.cls_token = nn.Parameter(torch.zeros(1, 1, embed_dim))

        # 位置编码
        self.pos_embed = nn.Parameter(torch.zeros(1, num_patches + 1, embed_dim))

        # Transformer blocks
        self.blocks = nn.ModuleList([
            Block(embed_dim, num_heads, mlp_ratio) for _ in range(depth)
        ])

        self.norm = nn.LayerNorm(embed_dim)

        # Classification head
        self.head = nn.Linear(embed_dim, num_classes)

    def forward(self, x):
        B = x.shape[0]

        # Patch embedding
        x = self.patch_embed(x)  # [B, 196, 768]

        # 添加CLS token
        cls_tokens = self.cls_token.expand(B, -1, -1)
        x = torch.cat([cls_tokens, x], dim=1)  # [B, 197, 768]

        # 添加位置编码
        x = x + self.pos_embed

        # Transformer
        for block in self.blocks:
            x = block(x)

        x = self.norm(x)

        # 提取CLS token
        cls_output = x[:, 0]

        return self.head(cls_output)
```

#### ViT变体

**ViT-Base/16**:
```python
config = {
    "img_size": 224,
    "patch_size": 16,
    "embed_dim": 768,
    "depth": 12,
    "num_heads": 12,
    "mlp_ratio": 4.0,
    "num_patches": 196,
    "params": "86M"
}
```

**ViT-Large/14**:
```python
config = {
    "img_size": 224,
    "patch_size": 14,
    "embed_dim": 1024,
    "depth": 24,
    "num_heads": 16,
    "mlp_ratio": 4.0,
    "num_patches": 256,
    "params": "307M"
}
```

### DINOv2

#### 核心创新

自监督学习,无需标注数据,学习高质量视觉表示。

#### 训练方法

**Teacher-Student架构**:

```python
# Student网络 (正常训练)
student = VisionTransformer()

# Teacher网络 (EMA更新)
teacher = VisionTransformer()
teacher.load_state_dict(student.state_dict())
for param in teacher.parameters():
    param.requires_grad = False

# 训练循环
for images in dataloader:
    # 多尺度crop
    crops_student = augment(images, scales="small")  # [B, 2, 3, 96, 96]
    crops_teacher = augment(images, scales="large")  # [B, 2, 3, 224, 224]

    # 前向传播
    student_output = student(crops_student.flatten(0, 1))
    teacher_output = teacher(crops_teacher.flatten(0, 1))

    # 计算loss (cross-entropy with centering)
    loss = dino_loss(student_output, teacher_output)

    # 反向传播 (只更新student)
    loss.backward()
    optimizer.step()

    # EMA更新teacher
    with torch.no_grad():
        for param_t, param_s in zip(teacher.parameters(), student.parameters()):
            param_t.data = momentum * param_t.data + (1 - momentum) * param_s.data
```

#### 特点

**优势**:
- 无需标注: 完全自监督
- 特征质量高: 语义分割、检测等任务表现优异
- 适合fine-tune: 易于适配下游任务

**在MLLM中的潜力**:
- 替代CLIP: 更好的局部特征
- 密集预测: 适合检测、分割任务
- 领域适配: 可在特定领域数据上继续训练

---

## Q-Former架构

### 设计动机

CLIP特征(256-576个token)直接输入LLM会导致:
1. 计算开销大: token数多,self-attention复杂度$$O(n^2)$$
2. 冗余信息多: 大量patch特征相似
3. 对齐困难: 视觉和语言模态gap大

Q-Former目标: **用少量可学习query从大量视觉token中提取关键信息**。

### 架构设计

```python
class QFormer(nn.Module):
    def __init__(
        self,
        num_queries=32,
        hidden_dim=768,
        num_layers=12,
        num_heads=12,
        vision_dim=1024
    ):
        super().__init__()

        # 可学习的query embeddings
        self.queries = nn.Parameter(torch.randn(1, num_queries, hidden_dim))

        # Vision projection
        self.vision_proj = nn.Linear(vision_dim, hidden_dim)

        # Q-Former Transformer
        self.layers = nn.ModuleList([
            QFormerLayer(hidden_dim, num_heads) for _ in range(num_layers)
        ])

        # Final layer norm
        self.ln = nn.LayerNorm(hidden_dim)

    def forward(self, vision_features):
        # vision_features: [B, N_patch, vision_dim] (e.g., [B, 576, 1024])

        B = vision_features.size(0)

        # 投影vision features
        vision_embeds = self.vision_proj(vision_features)  # [B, N_patch, hidden_dim]

        # 扩展query
        queries = self.queries.expand(B, -1, -1)  # [B, num_queries, hidden_dim]

        # Q-Former layers
        for layer in self.layers:
            queries = layer(
                queries,           # query
                vision_embeds,     # key/value from vision
                vision_embeds
            )

        queries = self.ln(queries)

        return queries  # [B, 32, hidden_dim] - 大幅压缩!
```

**QFormerLayer** (双流注意力):

```python
class QFormerLayer(nn.Module):
    def __init__(self, hidden_dim, num_heads):
        super().__init__()

        # Self-attention (query之间)
        self.self_attn = MultiHeadAttention(hidden_dim, num_heads)

        # Cross-attention (query attend to vision)
        self.cross_attn = MultiHeadAttention(hidden_dim, num_heads)

        # FFN
        self.ffn = FeedForward(hidden_dim)

        # Layer norms
        self.norm1 = nn.LayerNorm(hidden_dim)
        self.norm2 = nn.LayerNorm(hidden_dim)
        self.norm3 = nn.LayerNorm(hidden_dim)

    def forward(self, queries, vision_embeds, vision_embeds_kv):
        # Self-attention among queries
        queries = queries + self.self_attn(
            self.norm1(queries), queries, queries
        )

        # Cross-attention: queries attend to vision
        queries = queries + self.cross_attn(
            self.norm2(queries),      # query
            vision_embeds,            # key
            vision_embeds_kv          # value
        )

        # FFN
        queries = queries + self.ffn(self.norm3(queries))

        return queries
```

### BLIP-2训练策略

**两阶段训练**:

**Stage 1**: Vision-Language Representation Learning

```python
# 冻结vision encoder和LLM
vision_encoder.requires_grad_(False)
llm.requires_grad_(False)

# 只训练Q-Former
qformer.requires_grad_(True)

# 三个训练目标
for images, texts in dataloader:
    # 1. Image-Text Contrastive (ITC)
    vision_features = vision_encoder(images)
    query_features = qformer(vision_features)
    text_features = text_encoder(texts)
    loss_itc = contrastive_loss(query_features, text_features)

    # 2. Image-grounded Text Generation (ITG)
    loss_itg = lm_loss(qformer, texts, labels=texts)

    # 3. Image-Text Matching (ITM)
    loss_itm = binary_classification(query_features, text_features, is_match)

    loss = loss_itc + loss_itg + loss_itm
    loss.backward()
```

**Stage 2**: Vision-to-Language Generative Learning

```python
# 解冻LLM (或用LoRA)
llm.requires_grad_(True)  # 或只训练LoRA

# 继续训练Q-Former + LLM
for images, instructions, responses in dataloader:
    vision_features = vision_encoder(images)
    query_features = qformer(vision_features)

    # 生成任务
    loss = llm(
        inputs_embeds=torch.cat([query_features, instruction_embeds], dim=1),
        labels=response_ids
    ).loss

    loss.backward()
```

### 为什么被淘汰?

**实验对比** (LLaVA-1.5 vs InstructBLIP):

| 指标 | Q-Former (32 tokens) | MLP (576 tokens) |
|------|---------------------|------------------|
| VQAv2 | 78.1 | **80.0** |
| GQA | 61.2 | **63.3** |
| POPE | 84.5 | **85.9** |
| 训练速度 | 慢 | 快 |
| 参数量 | 188M | 21M |

**结论**:
1. 性能劣势: MLP在相同数据量下性能更好
2. 训练慢: 两阶段训练,收敛慢
3. 无明显优势: 压缩token带来的计算收益被性能损失抵消
4. 工程复杂: 需要精心设计训练策略

**Q-Former适用场景** (仍有价值):
- 极端长序列: 视频、多图场景
- 资源极度受限: 推理时GPU内存不足
- 特定任务: 需要额外的表征学习(如BLIP-2的三目标)

---

## Linear Projector

### 最简单的对齐方案

```python
class LinearProjector(nn.Module):
    def __init__(self, vision_dim=1024, llm_dim=4096):
        super().__init__()
        self.proj = nn.Linear(vision_dim, llm_dim, bias=True)

    def forward(self, vision_features):
        # vision_features: [B, N, 1024]
        return self.proj(vision_features)  # [B, N, 4096]
```

### 数学分析

对于输入特征$$\mathbf{v} \in \mathbb{R}^{d_v}$$,线性投影:

$$\mathbf{h} = \mathbf{W}\mathbf{v} + \mathbf{b}$$

其中$$\mathbf{W} \in \mathbb{R}^{d_h \times d_v}$$,$$\mathbf{b} \in \mathbb{R}^{d_h}$$。

**参数量**: $$d_v \times d_h + d_h$$

示例 (CLIP → LLaMA):
- $$d_v = 1024$$, $$d_h = 4096$$
- 参数量: $$1024 \times 4096 + 4096 \approx 4.2M$$

### 优缺点

**优点**:
1. 简单: 一层线性变换
2. 快速: 无非线性激活,计算开销小
3. 稳定: 易于训练

**缺点**:
1. 表达力有限: 只能学习线性映射
2. 性能不如MLP: 在大多数benchmark上落后2-3个点

### 应用

- LLaVA-1.0: 首次提出,验证简单方案可行性
- 早期MLLM: 作为baseline

---

## MLP Projector

### 双层感知机

```python
class MLPProjector(nn.Module):
    def __init__(
        self,
        vision_dim=1024,
        hidden_dim=4096,
        llm_dim=4096,
        activation="gelu"
    ):
        super().__init__()
        self.fc1 = nn.Linear(vision_dim, hidden_dim)
        self.act = get_activation(activation)
        self.fc2 = nn.Linear(hidden_dim, llm_dim)

    def forward(self, x):
        x = self.fc1(x)
        x = self.act(x)
        x = self.fc2(x)
        return x
```

### 数学表达

$$\mathbf{h} = \mathbf{W}_2 \sigma(\mathbf{W}_1 \mathbf{v} + \mathbf{b}_1) + \mathbf{b}_2$$

其中$$\sigma$$为激活函数(通常GELU):

$$\text{GELU}(x) = x \cdot \Phi(x) = x \cdot \frac{1}{2}\left[1 + \text{erf}\left(\frac{x}{\sqrt{2}}\right)\right]$$

**参数量**: $$d_v \times d_h + d_h + d_h \times d_{llm} + d_{llm}$$

示例 (CLIP → LLaMA):
- $$d_v = 1024$$, $$d_h = 4096$$, $$d_{llm} = 4096$$
- 参数量: $$1024 \times 4096 + 4096 + 4096 \times 4096 + 4096 \approx 21M$$

### 为什么MLP更好?

**理论分析**:
1. **非线性能力**: GELU引入非线性,可以学习更复杂的映射
2. **表示容量**: 中间层提供额外的表示空间
3. **梯度流动**: 两层结构缓解梯度消失

**实验验证** (LLaVA-1.5):

在相同设置下 (CLIP-ViT-L + Vicuna-7B):

| Projector | VQAv2 | GQA | TextVQA | POPE |
|-----------|-------|-----|---------|------|
| Linear | 78.5 | 61.9 | 56.8 | 84.3 |
| **MLP** | **80.0** | **63.3** | **58.2** | **85.9** |

**性能提升**: 平均提升 +2.1个点

### 变体

**三层MLP**:
```python
class DeepMLPProjector(nn.Module):
    def __init__(self, vision_dim=1024, hidden_dim=4096, llm_dim=4096):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(vision_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, llm_dim)
        )
```

**性能**: 相比两层MLP,提升有限(<0.5个点),但参数增加较多。

**结论**: 两层MLP是最佳权衡。

### 应用

- LLaVA-1.5, LLaVA-NeXT: 标准配置
- OpenVLA: 采用MLP projector
- Qwen-VL: 同样使用MLP
- **大部分现代MLLM**: MLP已成为事实标准

---

## Perceiver Resampler

### 设计动机

**问题**: 高分辨率图像或视频产生大量token

例如:
- 336×336图像 (patch=14): 576 tokens
- AnyRes 2×2切分: 2880 tokens
- 10帧视频: 5760 tokens

**目标**: 将任意长度的输入压缩为固定数量的token

### Flamingo架构

**核心思想**: 使用可学习的latent queries通过交叉注意力从输入中提取信息

```python
class PerceiverResampler(nn.Module):
    def __init__(
        self,
        num_latents=64,
        dim=1024,
        depth=6,
        dim_head=64,
        heads=16,
        ff_mult=4
    ):
        super().__init__()

        # 可学习的latent queries
        self.latents = nn.Parameter(torch.randn(num_latents, dim))

        # Perceiver layers
        self.layers = nn.ModuleList([])
        for _ in range(depth):
            self.layers.append(nn.ModuleList([
                # Cross-attention: latents attend to input
                Attention(dim, dim_head, heads, cross_attend=True),
                # Self-attention: latents attend to each other
                Attention(dim, dim_head, heads),
                # Feedforward
                FeedForward(dim, ff_mult)
            ]))

    def forward(self, x):
        # x: [B, N_input, dim] - 输入特征 (可能很长)

        B = x.size(0)

        # 扩展latents
        latents = self.latents.unsqueeze(0).repeat(B, 1, 1)  # [B, num_latents, dim]

        # Perceiver layers
        for cross_attn, self_attn, ff in self.layers:
            # Cross-attention
            latents = cross_attn(latents, context=x) + latents

            # Self-attention
            latents = self_attn(latents) + latents

            # Feedforward
            latents = ff(latents) + latents

        return latents  # [B, 64, dim] - 固定长度!
```

### 数学原理

**Cross-Attention** (信息提取):

$$\text{Latent}^{(l+1)} = \text{Latent}^{(l)} + \text{CrossAttn}(\text{Latent}^{(l)}, \text{Input})$$

其中:

$$\text{CrossAttn}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$

- $$Q$$: Latent features (可学习)
- $$K, V$$: Input features (来自vision encoder)

**Self-Attention** (latent之间交互):

$$\text{Latent}^{(l+1)} = \text{Latent}^{(l)} + \text{SelfAttn}(\text{Latent}^{(l)})$$

### 参数量分析

对于$$N_l$$个latent,维度$$d$$,深度$$L$$:

**Cross-Attention**: $$3d^2$$ (QKV projections) × $$L$$层
**Self-Attention**: $$3d^2$$ × $$L$$层
**FFN**: $$2 \times d \times (d \times ff\_mult)$$ × $$L$$层

示例配置:
- $$N_l = 64$$, $$d = 1024$$, $$L = 6$$, $$ff\_mult = 4$$
- 参数量: $$\approx 30M$$

相比Q-Former (188M),参数少得多!

### Qwen-VL实现

```python
# Qwen-VL配置
resampler = PerceiverResampler(
    num_latents=256,  # 更多latent
    dim=1024,
    depth=1,          # 只用1层 (足够了)
    dim_head=128,
    heads=8
)

# 视频处理
def process_video(video_frames):
    # video_frames: [B, T, C, H, W]
    B, T = video_frames.shape[:2]

    # 每帧独立编码
    frame_features = []
    for t in range(T):
        feat = vision_encoder(video_frames[:, t])  # [B, N_patch, D]
        frame_features.append(feat)

    # 拼接所有帧
    all_features = torch.cat(frame_features, dim=1)  # [B, T*N_patch, D]

    # Resampler压缩
    compressed = resampler(all_features)  # [B, 256, D] - 固定长度!

    return compressed
```

### 性能对比

**多图/视频场景**:

| 方法 | 输入tokens | 输出tokens | 参数量 |
|------|-----------|-----------|--------|
| 直接拼接 | 5760 (10帧×576) | 5760 | 0M |
| Q-Former | 5760 | 32 | 188M |
| **Perceiver** | 5760 | 64-256 | **30M** |

**优势**:
- 有效压缩: 几十倍压缩比
- 参数适中: 比Q-Former少6倍参数
- 性能优异: 相比直接拼接,精度持平或更好

### 应用

- **Flamingo**: 首次提出
- **Qwen-VL**: 广泛应用于视频/多图
- **MiniCPM-V**: 用于高分辨率图像
- **LLaVA-UHD**: 压缩AnyRes产生的多尺度token

---

## 高分辨率编码方案

### 问题分析

**固定分辨率的局限**:
- CLIP-224px: 无法识别小物体、文字
- CLIP-336px: Token数增加76% (256→576)

**需求**:
- OCR任务: 需要识别文档中的小字
- 细粒度理解: 检测图像中的小目标
- 文档理解: 表格、图表等高密度信息

### 方案1: AnyRes (LLaVA-NeXT)

#### 核心思想

根据图像宽高比,动态切分为多个标准分辨率patch。

#### 算法流程

```python
def anyres_process(image, base_size=336, grid_configs=[(1,2), (1,3), (1,4), (2,1), (3,1), (4,1), (2,2)]):
    h, w = image.shape[-2:]
    aspect_ratio = w / h

    # 1. 选择最佳grid
    best_grid = select_grid(aspect_ratio, grid_configs)

    # 2. Resize图像以适配grid
    target_h = best_grid[0] * base_size
    target_w = best_grid[1] * base_size
    image_resized = F.interpolate(image, size=(target_h, target_w))

    # 3. 切分
    patches = []
    for i in range(best_grid[0]):
        for j in range(best_grid[1]):
            patch = image_resized[
                :, :,
                i*base_size:(i+1)*base_size,
                j*base_size:(j+1)*base_size
            ]
            patches.append(patch)

    # 4. 添加缩略图 (global view)
    thumbnail = F.interpolate(image, size=(base_size, base_size))
    patches.append(thumbnail)

    return torch.stack(patches)  # [n_patches+1, 3, base_size, base_size]

def select_grid(aspect_ratio, configs):
    # 选择最接近的配比
    if aspect_ratio > 2.5:
        return (1, 4)  # 宽图
    elif aspect_ratio > 1.5:
        return (1, 3)
    elif aspect_ratio < 0.4:
        return (4, 1)  # 高图
    elif aspect_ratio < 0.67:
        return (3, 1)
    else:
        return (2, 2)  # 方图
```

#### Token数量

设grid为$$m \times n$$,每个patch产生$$N_p$$个token (336px → 576 tokens)

总token数:

$$N_{\text{total}} = (m \times n + 1) \times N_p$$

示例:
- 2×2 grid: $$(4 + 1) \times 576 = 2880$$ tokens
- 1×4 grid: $$(4 + 1) \times 576 = 2880$$ tokens

#### 位置编码处理

**问题**: 多个patch的位置编码如何处理?

**方案1**: 2D绝对位置编码

```python
# 为每个patch添加位置ID
for i, patch_features in enumerate(patches):
    grid_pos = (i // n_cols, i % n_cols)  # (row, col)
    patch_features = patch_features + pos_2d_embed[grid_pos]
```

**方案2**: 插值位置编码

```python
# 原始位置编码: [1, 577, D]
# 目标: [1, n_patches * 577, D]

# 每个patch独立使用同一套位置编码
pos_embeds_repeated = pos_embed.repeat(1, n_patches, 1)
```

**LLaVA-NeXT选择**: 方案2 (简单有效)

#### 性能提升

**OCR任务** (DocVQA):

| 方法 | 分辨率 | Token数 | Accuracy |
|------|--------|---------|----------|
| LLaVA-1.5 | 336 | 576 | 62.3 |
| **LLaVA-NeXT** | AnyRes | ~2880 | **78.2** |

提升 **+15.9个点**!

### 方案2: Dynamic High Resolution (InternVL)

#### 核心思想

支持任意分辨率,动态生成position embedding。

```python
class DynamicViT(nn.Module):
    def __init__(self, patch_size=14, max_size=1024):
        super().__init__()
        self.patch_size = patch_size
        self.patch_embed = PatchEmbed(patch_size=patch_size)

        # 不使用固定的pos_embed,而是动态生成
        self.pos_embed = None

    def interpolate_pos_embed(self, h, w):
        # 根据实际尺寸插值位置编码
        num_patches = (h // self.patch_size) * (w // self.patch_size)

        if self.pos_embed is None or self.pos_embed.shape[1] != num_patches:
            # 从预训练权重插值
            pos_embed = F.interpolate(
                self.pretrained_pos_embed.reshape(1, h_old, w_old, -1).permute(0, 3, 1, 2),
                size=(h // self.patch_size, w // self.patch_size),
                mode='bicubic'
            )
            self.pos_embed = pos_embed.permute(0, 2, 3, 1).reshape(1, num_patches, -1)

    def forward(self, x):
        h, w = x.shape[-2:]
        self.interpolate_pos_embed(h, w)

        x = self.patch_embed(x)
        x = x + self.pos_embed

        for block in self.blocks:
            x = block(x)

        return x
```

#### 优势

- **完全动态**: 支持任意分辨率,不需要预定义grid
- **高效**: 直接处理,无需切分拼接
- **灵活**: 训练和推理可以用不同分辨率

#### 挑战

- **显存开销**: 高分辨率下token数平方增长
- **训练困难**: 需要混合多种分辨率训练

---

## 视频编码方案

### 方案1: 独立编码 + 时序聚合

最简单的方案。

```python
def encode_video_v1(video_frames, vision_encoder):
    # video_frames: [B, T, C, H, W]
    B, T = video_frames.shape[:2]

    # 逐帧编码
    frame_features = []
    for t in range(T):
        feat = vision_encoder(video_frames[:, t])  # [B, N_patch, D]
        frame_features.append(feat)

    # 拼接
    video_features = torch.cat(frame_features, dim=1)  # [B, T*N_patch, D]

    return video_features
```

**问题**:
- Token爆炸: 10帧视频 → 5760 tokens
- 无时序建模: 帧之间独立

### 方案2: 3D卷积编码

直接对视频进行3D卷积。

```python
class Video3DEncoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv3d = nn.Conv3d(
            in_channels=3,
            out_channels=768,
            kernel_size=(3, 16, 16),  # (T, H, W)
            stride=(1, 16, 16)
        )

    def forward(self, video):
        # video: [B, 3, T, H, W]
        x = self.conv3d(video)  # [B, 768, T', H', W']
        x = x.flatten(2).transpose(1, 2)  # [B, T'*H'*W', 768]
        return x
```

**优势**:
- 原生时序: 自然建模时间维度
- 参数共享: 跨时间的权重共享

**挑战**:
- 预训练难: 需要大规模视频数据
- 计算开销: 3D卷积比2D慢

### 方案3: Qwen3-VL方案

#### 核心创新

1. **时间戳对齐**: 为每个时间块添加可读时间戳
2. **动态采样**: 根据视频长度动态采样帧
3. **Patch Merge**: 压缩token数量

```python
def process_video_qwen3(video, fps=2, max_frames=64):
    # 1. 采样帧
    total_frames = video.shape[0]
    frame_indices = np.linspace(0, total_frames-1, max_frames, dtype=int)
    sampled_frames = video[frame_indices]

    # 2. 3D patch embedding
    video_tensor = sampled_frames.transpose(0, 3, 1, 2)  # [T, C, H, W]
    patches = patch_embed_3d(video_tensor)  # [T', H', W', D]

    # 3. 添加3D RoPE
    patches = add_3d_rope(patches)

    # 4. Vision Transformer
    patches = vit_blocks(patches)

    # 5. Patch Merge (4→1)
    patches = patch_merge(patches)  # [T'', H'', W'', D]

    # 6. 计算时间戳
    timestamps = [i / fps for i in range(max_frames)]

    # 7. 构建带时间戳的token序列
    tokens_with_time = []
    for t_idx, time in enumerate(timestamps):
        time_text = f"<{time:.1f} seconds>"
        time_token = tokenize(time_text)
        tokens_with_time.extend(time_token)
        tokens_with_time.extend(patches[t_idx].flatten())

    return tokens_with_time
```

#### 3D RoPE

扩展2D RoPE到3D:

$$\text{RoPE}_{3D}(x, t, h, w) = x \cdot \begin{bmatrix} \cos(m_t \theta_t) \\ \cos(m_h \theta_h) \\ \cos(m_w \theta_w) \end{bmatrix} + x' \cdot \begin{bmatrix} \sin(m_t \theta_t) \\ \sin(m_h \theta_h) \\ \sin(m_w \theta_w) \end{bmatrix}$$

其中:
- $$m_t$$: 时间索引
- $$m_h, m_w$$: 空间索引
- $$\theta_t, \theta_h, \theta_w$$: 不同频率

#### Patch Merge

将$$2 \times 2 \times 2$$的patch合并为1个token:

```python
def patch_merge(patches):
    # patches: [T, H, W, D]
    T, H, W, D = patches.shape

    # Reshape to group
    patches = patches.reshape(T//2, 2, H//2, 2, W//2, 2, D)

    # Concat along feature dim
    patches = patches.permute(0, 2, 4, 1, 3, 5, 6).reshape(T//2, H//2, W//2, 8*D)

    # Project back
    patches = linear_proj(patches)  # [T//2, H//2, W//2, D]

    return patches
```

**压缩率**: $$8:1$$ (时空各减半)

#### Token数量计算

对于分辨率$$(T, H, W)$$,patch size $$(p_t, p_h, p_w)$$,merge次数$$m$$:

$$N_{\text{tokens}} = \frac{T}{p_t \cdot 2^m} \times \frac{H}{p_h \cdot 2^m} \times \frac{W}{p_w \cdot 2^m}$$

示例:
- 输入: 64帧, 224×224
- Patch: (2, 16, 16)
- Merge: 2次
- Token数: $$\frac{64}{2 \cdot 4} \times \frac{224}{16 \cdot 4} \times \frac{224}{16 \cdot 4} = 8 \times 3.5 \times 3.5 \approx 98$$ tokens

相比逐帧编码 (64×196=12544 tokens),压缩**128倍**!

---

## 编码器对比与选择

### 性能对比

**Zero-shot ImageNet分类**:

| 编码器 | 参数量 | 准确率 | 训练数据 |
|--------|--------|--------|----------|
| CLIP-ViT-B/16 | 86M | 68.3% | 400M图文对 |
| CLIP-ViT-L/14 | 304M | 75.5% | 400M图文对 |
| **SigLIP-400M** | **400M** | **83.2%** | 400M图文对 |
| DINOv2-ViT-g | 1.1B | 84.5% | 142M图像(自监督) |

**MLLM性能** (VQAv2):

| 编码器 + Projector | LLM | VQAv2 | GQA | POPE |
|-------------------|-----|-------|-----|------|
| CLIP-L + Linear | Vicuna-7B | 78.5 | 61.9 | 84.3 |
| CLIP-L + MLP | Vicuna-7B | 80.0 | 63.3 | 85.9 |
| SigLIP-400M + MLP | Llama-7B | **81.6** | **64.2** | **86.4** |
| CLIP-L + Q-Former | Vicuna-7B | 78.1 | 61.2 | 84.5 |
| CLIP-L + Perceiver | Vicuna-7B | 79.8 | 63.1 | 85.8 |

### 选择建议

**场景1: 标准图文任务**
- 推荐: **SigLIP-400M + MLP**
- 理由: 性能最优,参数适中

**场景2: 视频/多图**
- 推荐: **CLIP-L + Perceiver Resampler**
- 理由: 有效压缩长序列

**场景3: 高分辨率/OCR**
- 推荐: **SigLIP-SO400M-384px + AnyRes**
- 理由: 原生支持更高分辨率

**场景4: 资源受限**
- 推荐: **SigLIP-Base + Linear**
- 理由: 参数少,速度快

**场景5: 需要fine-tune**
- 推荐: **DINOv2 + MLP**
- 理由: 自监督预训练,易于适配

### 工程实践

**训练技巧**:
1. 冻结vision encoder: 前期只训练projector
2. 学习率设置: vision encoder用低学习率 (1e-6),projector用高学习率 (1e-3)
3. 梯度裁剪: 防止大模型训练不稳定

**推理优化**:
1. 量化: INT8量化vision encoder,速度提升2x
2. 缓存: 对于视频,缓存已编码的帧
3. 批处理: 多张图像并行编码

---

## 参考资源

### 论文

1. **CLIP**: [Learning Transferable Visual Models From Natural Language Supervision](https://arxiv.org/abs/2103.00020)
2. **SigLIP**: [Sigmoid Loss for Language Image Pre-Training](https://arxiv.org/abs/2303.15343)
3. **BLIP-2**: [Bootstrapping Language-Image Pre-training](https://arxiv.org/abs/2301.12597)
4. **Flamingo**: [Tackling Multiple Tasks with a Single Visual Language Model](https://arxiv.org/abs/2204.14198)
5. **Qwen-VL**: [Qwen-VL: A Versatile Vision-Language Model](https://arxiv.org/abs/2308.12966)

### 开源实现

- [OpenCLIP](https://github.com/mlfoundations/open_clip): CLIP开源实现
- [Transformers](https://github.com/huggingface/transformers): SigLIP, CLIP等预训练模型
- [LLaVA](https://github.com/haotian-liu/LLaVA): MLLM参考实现
- [Qwen-VL](https://github.com/QwenLM/Qwen-VL): 多模态模型

---

**文档生成时间**: 2025-02-25
**版本**: v1.0
**更新**: 基于最新Encoder进展整理
