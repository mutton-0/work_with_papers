# [Knowledge] VLA (Vision-Language-Action) 架构与方法

## 目录

1. [背景介绍](#背景介绍)
2. [VLA核心架构](#vla核心架构)
3. [视觉编码器 (Vision Encoder)](#视觉编码器)
4. [投影器 (Projector)](#投影器)
5. [语言模型骨干 (LLM Backbone)](#语言模型骨干)
6. [动作解码器 (Action Decoder)](#动作解码器)
7. [主流VLA模型对比](#主流vla模型对比)
8. [训练策略](#训练策略)
9. [最新进展](#最新进展)

---

## 背景介绍

VLA (Vision-Language-Action) 模型是多模态大型语言模型在具身智能领域的应用,旨在实现从视觉感知、语言理解到动作生成的端到端学习。

### 发展历程

- **2023年初**: RT-2 (DeepMind) 首次提出VLA概念,将视觉-语言模型扩展到机器人控制
- **2023年中**: OpenVLA (斯坦福) 开源,推动社区发展
- **2024年**: Alpamayo, Pi-0.5 等模型引入推理链和流匹配技术
- **2025年**: 结合RL后训练,实现闭环性能突破

### 核心挑战

1. **多模态对齐**: 如何将视觉、语言、动作三种模态对齐到统一空间
2. **动作表示**: 连续动作空间 vs 离散token化
3. **泛化能力**: 如何从有限数据泛化到新场景、新任务
4. **实时性**: 在线推理速度要求

---

## VLA核心架构

### 标准架构

典型的VLA模型遵循以下流程:

```
视觉输入 (Images/Video)
    ↓
视觉编码器 (Vision Encoder)
    ↓
投影器 (Projector)
    ↓
语言模型骨干 (LLM Backbone) ← 文本指令
    ↓
动作解码器 (Action Decoder)
    ↓
动作输出 (Robot Actions)
```

### 架构对比

| 模型 | 视觉编码器 | 投影器 | LLM骨干 | 动作解码 | 特点 |
|------|-----------|--------|---------|----------|------|
| **RT-2** | ViT | Linear | T5 | 离散token | 首个VLA模型 |
| **OpenVLA** | SigLIP | MLP | Llama-7B | 离散token | 开源基线 |
| **Pi-0.5** | SigLIP-400M | MLP + Flow | PaliGemma-2B | 混合表示 | 流匹配解码 |
| **Alpamayo-R1** | TriPlane | 固定Query | Mamba-2B | 单车模型 | 推理链+RL |

---

## 视觉编码器

### 1. CLIP/SigLIP系列

#### CLIP (OpenAI, 2021)

**核心思想**: 通过对比学习对齐图像-文本表示

**架构**:
```python
class CLIPVisionEncoder:
    def __init__(self):
        self.patch_embedding = Conv2d(3, 768, kernel_size=14, stride=14)
        self.transformer = ViT(depth=12, dim=768, heads=12)

    def forward(self, image):
        # image: [B, 3, 224, 224]
        patches = self.patch_embedding(image)  # [B, 768, 16, 16]
        patches = patches.flatten(2).transpose(1, 2)  # [B, 256, 768]
        features = self.transformer(patches)  # [B, 256, 768]
        return features
```

**特点**:
- 训练数据: 4亿图文对
- 参数量: ViT-L/14 约 300M
- 输出维度: 1024 (用于336x336分辨率)

#### SigLIP (Google, 2023)

**改进**: 将Softmax改为Sigmoid损失,去除batch间依赖

```python
# CLIP损失 (需要batch内所有样本)
logits = image_embeds @ text_embeds.T / temperature
loss = cross_entropy(logits, labels)

# SigLIP损失 (独立样本对)
pair_logits = scale * similarity + bias
pair_prob = sigmoid(pair_logits)
loss = binary_cross_entropy(pair_prob, labels)
```

**优势**:
- 参数更少: SigLIP-400M 仅400M参数
- 训练更稳定: 不受batch size限制
- 性能更强: 在多个VL任务上超越CLIP

**在VLA中的应用**:
- OpenVLA: 使用SigLIP-400M作为视觉编码器
- Pi-0.5: 同样采用SigLIP-400M

### 2. 高分辨率处理

#### AnyRes策略 (LLaVA-NeXT)

**问题**: 固定分辨率(224x224或336x336)损失细节

**方案**: 动态切分+拼接

```python
def anyres_split(image, target_size=336, configs=[(2,2), (1,2), (1,3), (1,4)]):
    h, w = image.shape[-2:]
    aspect_ratio = w / h

    # 根据宽高比选择最佳切分方案
    if aspect_ratio > 2:
        grid = (1, 4)  # 横向长图
    elif aspect_ratio < 0.5:
        grid = (4, 1)  # 纵向长图
    else:
        grid = (2, 2)  # 方图

    # 切分图像
    patches = []
    for i in range(grid[0]):
        for j in range(grid[1]):
            patch = image[:, :,
                         i*target_size:(i+1)*target_size,
                         j*target_size:(j+1)*target_size]
            patches.append(patch)

    # 同时保留缩略图
    thumbnail = resize(image, (target_size, target_size))
    patches.append(thumbnail)

    return patches  # [(grid[0]*grid[1]+1) x 3 x 336 x 336]
```

**Token数量**:
- 2×2切分: (4 + 1) × 576 = 2880 tokens
- 1×4切分: (4 + 1) × 576 = 2880 tokens
- 相比单张: 576 tokens → 增加5倍

### 3. TriPlane编码 (Alpamayo-R1)

**核心创新**: 分辨率与token数解耦

**原理**:

传统方法(耦合):
```
输入图像 → 切Patch → 每个Patch = 1 Token
分辨率↑ → Patch数↑ → Token数↑
```

TriPlane方法(解耦):
```
多摄像头图像 → 投影到3D空间 → 压缩为三平面 → 固定Token数
```

**数学表达**:

对于网格尺寸$$S_x, S_y, S_z$$和patch大小$$p_x, p_y, p_z$$,token数量为:

$$\text{Token数} = \underbrace{\left(\frac{S_x - p_x}{p_x} + 1\right)\left(\frac{S_y - p_y}{p_y} + 1\right)}_{\text{xy平面}} + \underbrace{\left(\frac{S_x - p_x}{p_x} + 1\right)\left(\frac{S_z - p_z}{p_z} + 1\right)}_{\text{xz平面}} + \underbrace{\left(\frac{S_y - p_y}{p_y} + 1\right)\left(\frac{S_z - p_z}{p_z} + 1\right)}_{\text{yz平面}}$$

**示例**:
- $$S_x = S_y = 96$$, $$S_z = 48$$, $$p_x = p_y = p_z = 8$$
- Token数 = $$\frac{96-8}{8}+1)^2 \times 2 + (\frac{96-8}{8}+1) \times (\frac{48-8}{8}+1) = 12^2 \times 2 + 12 \times 6 = 288$$
- 对于7摄像头配置: 每摄像头仅需 288/7 ≈ 41 tokens
- 相比传统方法减少 **3.9倍**

**代码实现**:
```python
class TriPlaneTokenizer:
    def __init__(self, grid_size=(96, 96, 48), patch_size=8):
        self.grid_size = grid_size
        self.patch_size = patch_size

    def encode_images(self, images):
        # images: [N_cam, 3, H, W]

        # 1. 投影到3D空间
        features_3d = self.project_to_3d(images)  # [Sx, Sy, Sz, C]

        # 2. 提取三个平面
        xy_plane = features_3d.mean(dim=2)  # [Sx, Sy, C]
        xz_plane = features_3d.mean(dim=1)  # [Sx, Sz, C]
        yz_plane = features_3d.mean(dim=0)  # [Sy, Sz, C]

        # 3. 对每个平面进行patch化
        xy_tokens = self.patchify(xy_plane)  # [144, C]
        xz_tokens = self.patchify(xz_plane)  # [72, C]
        yz_tokens = self.patchify(yz_plane)  # [72, C]

        # 4. 拼接
        tokens = torch.cat([xy_tokens, xz_tokens, yz_tokens], dim=0)  # [288, C]
        return tokens
```

**优势**:
- 摄像头数量无关: 从6个增加到12个,token数不变
- 分辨率无关: 从720p升级到4K,token数不变
- 保留3D结构: 天然适配自动驾驶场景

---

## 投影器

投影器的作用是将视觉特征映射到LLM的embedding空间。

### 1. Linear Projector

最简单的投影方式。

```python
class LinearProjector(nn.Module):
    def __init__(self, vision_dim=1024, llm_dim=4096):
        super().__init__()
        self.proj = nn.Linear(vision_dim, llm_dim)

    def forward(self, vision_features):
        # vision_features: [B, N, 1024]
        return self.proj(vision_features)  # [B, N, 4096]
```

**特点**:
- 参数量: $$1024 \times 4096 = 4M$$
- 优点: 简单高效
- 缺点: 表达能力有限

**应用**: LLaVA-1.0

### 2. MLP Projector

两层感知机,增加非线性。

```python
class MLPProjector(nn.Module):
    def __init__(self, vision_dim=1024, hidden_dim=4096, llm_dim=4096):
        super().__init__()
        self.fc1 = nn.Linear(vision_dim, hidden_dim)
        self.gelu = nn.GELU()
        self.fc2 = nn.Linear(hidden_dim, llm_dim)

    def forward(self, x):
        x = self.fc1(x)
        x = self.gelu(x)
        x = self.fc2(x)
        return x
```

**特点**:
- 参数量: $$1024 \times 4096 + 4096 \times 4096 = 21M$$
- 优点: 更强的非线性表达
- 性能: 显著优于Linear

**应用**: LLaVA-1.5, OpenVLA, 大部分现代VLA

### 3. Q-Former (已过时)

**架构** (BLIP-2):

```python
class QFormer(nn.Module):
    def __init__(self, num_queries=32, hidden_dim=768):
        super().__init__()
        self.queries = nn.Parameter(torch.randn(1, num_queries, hidden_dim))
        self.transformer = BertModel(config)

    def forward(self, image_features):
        # image_features: [B, 256, 1024]
        B = image_features.size(0)

        # 扩展查询向量
        queries = self.queries.expand(B, -1, -1)  # [B, 32, 768]

        # 交叉注意力
        outputs = self.transformer(
            inputs_embeds=torch.cat([queries, image_features], dim=1)
        )

        # 只返回查询向量部分
        return outputs.last_hidden_state[:, :32]  # [B, 32, 768]
```

**特点**:
- 压缩能力强: 256个patch → 32个token
- 参数量大: ~100M
- 训练慢: 需要两阶段训练

**为什么被淘汰**:
- 收敛慢: 相同数据量下性能不如MLP
- 无明显优势: 在数据充足情况下,MLP性能持平或更好
- 过于复杂: 两阶段训练增加工程复杂度

### 4. Perceiver Resampler

**架构** (Flamingo, Qwen-VL):

```python
class PerceiverResampler(nn.Module):
    def __init__(self, num_latents=64, dim=1024, depth=6):
        super().__init__()
        self.latents = nn.Parameter(torch.randn(num_latents, dim))
        self.layers = nn.ModuleList([
            PerceiverLayer(dim) for _ in range(depth)
        ])

    def forward(self, x):
        # x: [B, N, D]
        B = x.size(0)
        latents = self.latents.unsqueeze(0).expand(B, -1, -1)

        for layer in self.layers:
            latents = layer(latents, x)

        return latents  # [B, 64, 1024]

class PerceiverLayer(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.cross_attn = CrossAttention(dim)
        self.self_attn = SelfAttention(dim)
        self.ffn = FFN(dim)

    def forward(self, latents, context):
        # 交叉注意力: latent作为query,context作为kv
        latents = latents + self.cross_attn(latents, context)
        latents = latents + self.self_attn(latents)
        latents = latents + self.ffn(latents)
        return latents
```

**特点**:
- 固定输出: 无论输入多少token,输出固定64个
- 适合高分辨率/视频: 有效压缩冗余信息
- 参数适中: ~30M (1层cross-attention)

**应用**: Qwen-VL系列, MiniCPM-V

### 投影器对比总结

| 方法 | 参数量 | 压缩比 | 训练难度 | 性能 | 代表模型 |
|------|--------|--------|---------|------|----------|
| Linear | 4M | 1:1 | 简单 | 中 | LLaVA-1.0 |
| MLP | 21M | 1:1 | 简单 | 高 | LLaVA-1.5, OpenVLA |
| Q-Former | 100M | 8:1 | 困难 | 中 | BLIP-2, InstructBLIP |
| Perceiver | 30M | 4:1 | 中等 | 高 | Qwen-VL, Flamingo |

**选择建议**:
- 资源充足: MLP (训练最快,性能最好)
- 需要压缩: Perceiver Resampler
- 视频/多图: Perceiver Resampler
- 极致简单: Linear

---

## 语言模型骨干

### 主流LLM选择

#### 1. Llama系列

```python
# OpenVLA配置
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    torch_dtype=torch.bfloat16
)
# 参数: 7B
# 上下文: 4096 tokens
# 训练数据: 2T tokens
```

**特点**:
- 开源: 完全开源,易于修改
- 性能强: 指令遵循能力出色
- 生态好: 大量工具和优化

**应用**: OpenVLA, RT-2 (Llama-7B)

#### 2. PaliGemma

```python
# Pi-0.5配置
model = PaliGemmaForConditionalGeneration.from_pretrained(
    "google/paligemma-3b-pt-224"
)
# 参数: 2.2B (Gemma) + 400M (SigLIP)
# 特点: VLM预训练,无需从头对齐
```

**优势**:
- 原生多模态: 已在图文对上预训练
- 冻结友好: 视觉编码器可冻结,不损失性能
- 轻量高效: 2.2B参数即可达到7B模型效果

**应用**: Pi-0.5

#### 3. Qwen系列

```python
# Qwen-2.5配置
model = Qwen2ForCausalLM.from_pretrained(
    "Qwen/Qwen2.5-7B",
    torch_dtype=torch.bfloat16
)
# 参数: 7B
# 上下文: 32K tokens (支持长上下文)
# 多语言: 中英文双语
```

**特点**:
- 上下文长: 32K tokens,适合长轨迹
- 推理强: 数学、代码推理能力出色
- 效率高: 推理速度快

### LLM在VLA中的角色

```python
def vla_forward(self, images, text_instruction):
    # 1. 视觉编码
    vision_features = self.vision_encoder(images)  # [B, N, D_v]

    # 2. 投影到LLM空间
    vision_tokens = self.projector(vision_features)  # [B, N, D_llm]

    # 3. 文本编码
    text_tokens = self.llm.embed_tokens(text_instruction)  # [B, M, D_llm]

    # 4. 拼接
    input_embeds = torch.cat([vision_tokens, text_tokens], dim=1)  # [B, N+M, D_llm]

    # 5. LLM处理
    hidden_states = self.llm(inputs_embeds=input_embeds)  # [B, N+M, D_llm]

    # 6. 动作解码
    actions = self.action_head(hidden_states[:, -1])  # [B, action_dim]

    return actions
```

**LLM的三个作用**:
1. **上下文整合**: 融合视觉和语言信息
2. **推理能力**: 理解任务目标,规划动作序列
3. **泛化能力**: 利用预训练知识泛化到新任务

---

## 动作解码器

动作解码是VLA最关键的环节。主要有三种表示方法:

### 1. 离散Token化

**方法**: 将连续动作离散化为vocabulary

```python
class DiscreteActionDecoder(nn.Module):
    def __init__(self, llm_dim=4096, action_dim=7, num_bins=256):
        super().__init__()
        self.num_bins = num_bins
        self.action_dim = action_dim

        # 每个自由度独立离散化
        self.lm_head = nn.Linear(llm_dim, num_bins * action_dim)

    def forward(self, hidden_states):
        logits = self.lm_head(hidden_states)  # [B, num_bins * action_dim]
        logits = logits.view(-1, self.action_dim, self.num_bins)  # [B, 7, 256]

        # 每个自由度独立采样
        action_indices = logits.argmax(dim=-1)  # [B, 7]

        # 反离散化
        actions = (action_indices.float() / self.num_bins - 0.5) * 2
        return actions  # [B, 7], 范围[-1, 1]
```

**离散化方案**:

线性离散化:
$$\text{bin}(a) = \left\lfloor \frac{a - a_{\min}}{a_{\max} - a_{\min}} \times N_{\text{bins}} \right\rfloor$$

其中$$a \in [a_{\min}, a_{\max}]$$为连续动作,$$N_{\text{bins}}$$为离散化数量(常用256)。

**优点**:
- 简单: 直接复用LLM的token预测机制
- 稳定: 训练稳定,易于收敛

**缺点**:
- 精度受限: 256个bin限制了动作精度
- 独立性假设: 忽略了动作维度间的相关性

**应用**: RT-2, OpenVLA

### 2. 连续回归

**方法**: 直接回归连续动作

```python
class ContinuousActionDecoder(nn.Module):
    def __init__(self, llm_dim=4096, action_dim=7, action_horizon=10):
        super().__init__()
        self.proj = nn.Linear(llm_dim, action_dim * action_horizon)

    def forward(self, hidden_states):
        # hidden_states: [B, D]
        actions = self.proj(hidden_states)  # [B, action_dim * horizon]
        actions = actions.view(-1, action_horizon, action_dim)  # [B, 10, 7]
        actions = torch.tanh(actions)  # 限制到[-1, 1]
        return actions
```

**训练损失**:

$$\mathcal{L}_{\text{action}} = \frac{1}{H} \sum_{t=1}^{H} \| a_t^{\text{pred}} - a_t^{\text{gt}} \|_2^2$$

其中$$H$$为action horizon(动作序列长度),$$a_t$$为时刻$$t$$的动作。

**优点**:
- 精度高: 连续表示,无离散化误差
- 简单: 标准回归loss

**缺点**:
- 多模态困难: 难以表示多样化动作分布
- 训练不稳定: 容易过拟合

### 3. 流匹配 (Flow Matching)

**核心思想**: 学习从噪声到动作的确定性映射

```python
class FlowMatchingDecoder(nn.Module):
    def __init__(self, llm_dim=4096, action_dim=7, num_steps=10):
        super().__init__()
        self.num_steps = num_steps

        # 去噪网络
        self.denoiser = nn.Sequential(
            nn.Linear(llm_dim + action_dim + 1, 512),  # +1 for time
            nn.SiLU(),
            nn.Linear(512, 512),
            nn.SiLU(),
            nn.Linear(512, action_dim)
        )

    def forward_train(self, condition, actions_gt):
        # condition: [B, D_llm]
        # actions_gt: [B, action_dim]

        B = actions_gt.size(0)

        # 1. 随机采样时间步
        t = torch.rand(B, 1, device=actions_gt.device)  # [B, 1]

        # 2. 插值路径: x_t = t * x_1 + (1-t) * x_0
        noise = torch.randn_like(actions_gt)  # x_0 ~ N(0,I)
        x_t = t * actions_gt + (1 - t) * noise  # [B, action_dim]

        # 3. 预测速度场 v_t
        v_pred = self.denoiser(torch.cat([condition, x_t, t], dim=-1))

        # 4. 目标速度场
        v_target = actions_gt - noise  # dx/dt along straight path

        # 5. Flow matching loss
        loss = F.mse_loss(v_pred, v_target)
        return loss

    def forward_inference(self, condition, num_steps=10):
        # 1. 从噪声开始
        x = torch.randn(condition.size(0), self.action_dim, device=condition.device)

        # 2. ODE求解 (Euler method)
        dt = 1.0 / num_steps
        for i in range(num_steps):
            t = torch.ones(x.size(0), 1, device=x.device) * (i * dt)
            v = self.denoiser(torch.cat([condition, x, t], dim=-1))
            x = x + v * dt  # Euler step

        return x  # [B, action_dim]
```

**Flow Matching公式**:

训练目标是学习速度场$$v_\theta(x_t, t)$$,使得:

$$\mathcal{L}_{\text{FM}} = \mathbb{E}_{t, x_0, x_1} \left[ \| v_\theta(x_t, t) - (x_1 - x_0) \|^2 \right]$$

其中:
- $$x_0 \sim \mathcal{N}(0, I)$$为噪声
- $$x_1$$为目标动作
- $$x_t = tx_1 + (1-t)x_0$$为插值路径
- $$t \sim \text{Uniform}(0, 1)$$

推理时通过ODE求解:

$$\frac{dx_t}{dt} = v_\theta(x_t, t), \quad x_0 \sim \mathcal{N}(0, I)$$

**优点**:
- 多模态: 可以表示复杂的动作分布
- 稳定: 比Diffusion更稳定
- 快速: 10步即可收敛,比Diffusion快5倍

**缺点**:
- 复杂: 需要额外的去噪网络
- 推理慢: 需要多步迭代(相比离散化)

**应用**: Pi-0.5 (联合训练离散+流匹配)

### 4. 混合方案 (Pi-0.5)

Pi-0.5创新性地结合离散token和流匹配:

```python
class HybridDecoder(nn.Module):
    def __init__(self, llm_dim=4096, action_dim=7):
        super().__init__()
        # 离散头: 用于训练时提供监督
        self.discrete_head = nn.Linear(llm_dim, 256 * action_dim)

        # 流匹配头: 用于推理时精确解码
        self.flow_decoder = FlowMatchingDecoder(llm_dim, action_dim)

    def forward_train(self, hidden_states, actions_gt):
        # 同时计算两个loss
        loss_discrete = self.discrete_head(hidden_states, actions_gt)
        loss_flow = self.flow_decoder.forward_train(hidden_states, actions_gt)

        # 联合训练 (注意梯度隔离)
        return loss_discrete + loss_flow

    def forward_inference(self, hidden_states):
        # 推理时只用流匹配
        return self.flow_decoder.forward_inference(hidden_states)
```

**关键设计**: 梯度隔离

```python
# 阻止流匹配梯度流向LLM
with torch.no_grad():
    llm_features = self.llm(inputs)

# 流匹配只更新自己的参数
flow_loss = self.flow_decoder(llm_features.detach(), actions)
```

**为什么这样设计**:
1. 离散token训练快: 收敛速度快,提供良好初始化
2. 流匹配精度高: 推理时提供连续精确动作
3. 梯度隔离: 避免随机初始化的flow decoder破坏LLM权重

---

## 主流VLA模型对比

### RT-2 (Google DeepMind, 2023)

**论文**: RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control

**架构**:
```
Image (300x300)
  ↓
ViT-B/16
  ↓
[196, 768]
  ↓
Linear Projection
  ↓
[196, 2048]
  ↓
T5-Base (220M) ← "pick up apple"
  ↓
Discrete Action Tokens (256 bins × 7 DoF)
```

**特点**:
- 首个VLA: 证明VLM可以迁移到机器人控制
- 小模型: T5-Base仅220M参数
- 数据规模: 混合网络数据(6B图文对)和机器人数据(130K轨迹)

**性能**:
- 新任务泛化: 相比RT-1提升62%
- 语义理解: 能理解"pick up the extinct animal"这样的抽象指令

### OpenVLA (Stanford, 2024)

**论文**: OpenVLA: An Open-Source Vision-Language-Action Model

**架构**:
```
Image (224x224)
  ↓
SigLIP-400M
  ↓
[256, 1152]
  ↓
MLP (2-layer)
  ↓
[256, 4096]
  ↓
Llama-7B ← "pick up the apple"
  ↓
Discrete Tokens (256 bins × 7 DoF)
```

**代码示例**:
```python
from transformers import AutoModelForVision2Seq, AutoProcessor

# 加载模型
model = AutoModelForVision2Seq.from_pretrained(
    "openvla/openvla-7b",
    torch_dtype=torch.bfloat16
)
processor = AutoProcessor.from_pretrained("openvla/openvla-7b")

# 推理
inputs = processor(
    images=image,
    text="pick up the apple"
).to(device)

actions = model.generate(**inputs)
```

**训练数据**:
- Open-X-Embodiment: 970K轨迹,来自22个机器人
- 桥接数据: Bridge-V2 (60K), RT-1 (130K)

**性能**:
- 跨机器人泛化: 在7个未见机器人上平均成功率16.5%
- 开源基线: 社区广泛采用

### Pi-0.5 (Physical Intelligence, 2025)

**论文**: π0.5: a vision-language-action model with open-world generalization

**核心创新**:
1. 联合训练: 离散token + 流匹配
2. VLM数据混合: 机器人数据 + 通用VLM数据
3. 梯度隔离: 保护预训练权重

**架构**:
```
Image (224x224)
  ↓
SigLIP-400M (frozen)
  ↓
[256, 1152]
  ↓
MLP Projector
  ↓
[256, 2048]
  ↓
PaliGemma-2B
  ↓
  ├─ Discrete Action Tokens (训练时)
  └─ Flow Matching Decoder (推理时)
       ↓
     Continuous Actions [action_horizon, 7]
```

**代码**:
```python
# 训练阶段
outputs = model(
    images=images,
    text=instruction,
    actions_gt=actions
)
loss = outputs.loss_discrete + outputs.loss_flow

# 推理阶段 (仅使用flow decoder)
with torch.no_grad():
    llm_features = model.get_llm_features(images, instruction)
    actions = model.flow_decoder.sample(llm_features, num_steps=10)
```

**性能**:
- LIBERO: 成功率提升25%
- 长horizon: 50步action chunk,覆盖5秒
- 泛化: 在12种机器人形态上训练,零样本迁移到新形态

### Alpamayo-R1 (Waabi, 2025)

**论文**: Alpamayo-R1: Reasoning-Driven Autonomous Driving

**核心创新**:
1. **推理链 (Chain-of-Thought)**: 生成自然语言推理后再输出动作
2. **RL后训练**: 使用GRPO优化推理和动作
3. **物理约束**: 单车模型解码,保证运动学可行性

**架构**:
```
Multi-Camera Images (7 cameras)
  ↓
TriPlane Tokenizer (288 tokens)
  ↓
Mamba-2B Backbone
  ↓
  ├─ Reasoning Tokens (自然语言)
  └─ Action Tokens (离散a,κ)
       ↓
     Bicycle Model Decoder
       ↓
     Trajectory [10, (x,y,θ,v)]
```

**Reasoning示例**:
```
输入: 前方路口,红灯,右侧有车
输出推理:
"观察到红灯,需要减速停车。右侧车道有车辆,保持安全距离。
预计需要在停止线前3米开始制动,减速度约-2m/s²。"

输出动作:
加速度: [-0.5, -1.0, -1.5, -2.0, -2.0, ...]
曲率: [0.0, 0.0, 0.0, 0.0, ...]
```

**单车模型**:

轨迹点递推:

$$x^{i+1} = \begin{pmatrix} x^{i+1} \\ y^{i+1} \\ \theta^{i+1} \\ v^{i+1} \end{pmatrix} = \begin{pmatrix} x^i + \frac{\Delta T}{2}(v^i \cos\theta^i + v^{i+1}\cos\theta^{i+1}) \\ y^i + \frac{\Delta T}{2}(v^i \sin\theta^i + v^{i+1}\sin\theta^{i+1}) \\ \theta^i + \Delta T \kappa^i v^i + \frac{\Delta T^2}{2}\kappa^i a^i \\ v^i + \Delta T a^i \end{pmatrix}$$

其中:
- $$\Delta T = 0.1$$秒
- $$a$$为加速度 (模型预测)
- $$\kappa$$为曲率 (模型预测)
- $$(x,y)$$为位置
- $$\theta$$为航向角
- $$v$$为速度

**RL后训练**:

使用GRPO (Group Relative Policy Optimization):

$$\mathcal{L}_{\text{GRPO}} = -\mathbb{E}_{\tau \sim \pi_\theta} \left[ \min\left( r(\tau) A(\tau), \text{clip}(r(\tau), 1-\epsilon, 1+\epsilon) A(\tau) \right) \right] + \beta \mathbb{D}_{\text{KL}}(\pi_\theta \| \pi_{\text{ref}})$$

其中:
- $$r(\tau)$$为轨迹$$\tau$$的奖励
- $$A(\tau)$$为advantage
- $$\beta$$为KL惩罚系数
- $$\pi_{\text{ref}}$$为参考策略(SFT后的模型)

**性能**:
- NAVSIM: PDMS达到94.85 (SOTA)
- 推理质量: 与GPT-4o水平相当
- 闭环成功率: 相比无推理版本提升18%

---

## 训练策略

### 1. 三阶段训练 (标准流程)

#### Stage 1: 视觉-语言预训练

**目的**: 对齐视觉编码器和LLM

**数据**: 大规模图文对 (CC3M, COCO, etc.)

**方法**: 只训练projector,冻结其他模块

```python
# 冻结LLM和vision encoder
for param in model.llm.parameters():
    param.requires_grad = False
for param in model.vision_encoder.parameters():
    param.requires_grad = False

# 只训练projector
for param in model.projector.parameters():
    param.requires_grad = True

# 训练
for images, captions in dataloader:
    loss = model(images=images, text=captions).loss
    loss.backward()
    optimizer.step()
```

**超参数**:
- 学习率: 1e-3 (高学习率,快速对齐)
- Batch size: 256
- 训练步数: ~100K steps
- 数据量: 500K-1M 图文对

#### Stage 2: 动作预训练

**目的**: 学习视觉-语言-动作映射

**数据**: 机器人轨迹数据 (Open-X-Embodiment)

**方法**: 解冻LLM,端到端训练

```python
# 解冻LLM (通常用LoRA降低显存)
from peft import LoraConfig, get_peft_model

lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05
)
model.llm = get_peft_model(model.llm, lora_config)

# 训练
for images, text, actions in robot_dataloader:
    pred_actions = model(images=images, text=text)
    loss = F.mse_loss(pred_actions, actions)  # or cross_entropy for discrete
    loss.backward()
    optimizer.step()
```

**超参数**:
- 学习率: 1e-5 (低学习率,保护预训练权重)
- Batch size: 64-128
- 训练步数: ~500K steps
- 数据量: 500K-1M 轨迹

#### Stage 3: 目标任务微调

**目的**: 适配特定机器人/任务

**数据**: 目标环境数据 (1K-10K轨迹)

**方法**: 继续微调或只训练action head

```python
# 选项1: 冻结backbone,只训练action head
for param in model.llm.parameters():
    param.requires_grad = False
for param in model.action_head.parameters():
    param.requires_grad = True

# 选项2: 全量微调 (数据充足时)
for param in model.parameters():
    param.requires_grad = True

# 训练
for images, text, actions in target_dataloader:
    pred_actions = model(images=images, text=text)
    loss = F.mse_loss(pred_actions, actions)
    loss.backward()
    optimizer.step()
```

### 2. 数据混合训练 (Pi-0.5)

**核心思想**: 同时训练VLM任务和VLA任务,保留通用能力

```python
# 构建混合dataloader
robot_dataloader = DataLoader(robot_dataset, batch_size=32)
vlm_dataloader = DataLoader(vlm_dataset, batch_size=64)

for (robot_batch, vlm_batch) in zip(robot_dataloader, vlm_dataloader):
    # VLA任务
    robot_loss = model(
        images=robot_batch['images'],
        text=robot_batch['instruction'],
        actions=robot_batch['actions']
    ).loss

    # VLM任务
    vlm_loss = model(
        images=vlm_batch['images'],
        text=vlm_batch['captions']
    ).loss

    # 联合优化
    total_loss = robot_loss + 0.5 * vlm_loss  # VLM权重可调
    total_loss.backward()
    optimizer.step()
```

**数据配比**:
- 机器人数据: VLM数据 = 1:1 或 1:2
- 动态调整: 根据任务loss自适应调整权重

**优势**:
- 保留泛化: VLM数据防止模型遗忘通用知识
- 加速收敛: VLM数据提供额外监督信号
- 零样本能力: 保留图像理解和语言能力

### 3. RL后训练 (Alpamayo-R1)

**目的**: 优化闭环性能和推理质量

**算法**: GRPO (Group Relative Policy Optimization)

```python
# 1. 采样轨迹
with torch.no_grad():
    trajectories = []
    for _ in range(num_samples):
        trajectory = model.rollout(env, instruction)
        reward = evaluate_trajectory(trajectory)
        trajectories.append((trajectory, reward))

# 2. 计算advantage
rewards = torch.tensor([r for _, r in trajectories])
advantages = (rewards - rewards.mean()) / (rewards.std() + 1e-8)

# 3. GRPO更新
for (trajectory, reward), advantage in zip(trajectories, advantages):
    # 重新计算log prob
    log_prob = model.get_log_prob(trajectory)
    old_log_prob = model_old.get_log_prob(trajectory)

    # Importance ratio
    ratio = torch.exp(log_prob - old_log_prob)

    # Clipped objective
    loss_clip = -torch.min(
        ratio * advantage,
        torch.clamp(ratio, 1-epsilon, 1+epsilon) * advantage
    )

    # KL penalty
    kl_penalty = beta * F.kl_div(log_prob, old_log_prob)

    # Total loss
    loss = loss_clip.mean() + kl_penalty

    loss.backward()
    optimizer.step()
```

**Reward设计** (自动驾驶):

$$R_{\text{total}} = w_1 R_{\text{safety}} + w_2 R_{\text{progress}} + w_3 R_{\text{comfort}} + w_4 R_{\text{reasoning}}$$

其中:
- $$R_{\text{safety}}$$: 碰撞惩罚 (-10 if collision)
- $$R_{\text{progress}}$$: 前进距离 (+0.1 per meter)
- $$R_{\text{comfort}}$$: 平滑度 (-0.01 * jerk)
- $$R_{\text{reasoning}}$$: LRM评分 (0-1,由GPT-4评分)

**训练技巧**:
- Warm-up: 先SFT,再RL (避免冷启动)
- KL约束: $$\beta=0.1$$,防止偏离太远
- 批量大小: 每轮采样128条轨迹

**性能提升**:
- 成功率: +15% (相比纯SFT)
- 推理质量: 从2.5分提升到4.1分 (满分5)

---

## 最新进展

### 1. 原生VLM (Native VLM)

**核心思想**: 去除独立的vision encoder,直接patch化图像

**代表**: NEO (NVIDIA, 2025), Fuyu

**架构**:
```
Image (任意分辨率)
  ↓
Patch Embedding (Conv2d)
  ↓
Flatten to 1D sequence
  ↓
直接输入LLM (无需projector)
  ↓
混合图像和文本token
```

**优势**:
- 简化架构: 减少模块,降低工程复杂度
- 训练效率: 无需多阶段对齐
- 灵活分辨率: 支持任意分辨率图像

**挑战**:
- Token爆炸: 高分辨率图像产生大量token
- 从头训练: 无法利用CLIP等预训练encoder

**在VLA中的应用** (潜力):
- 多摄像头场景: 直接拼接多个摄像头
- 动态分辨率: 根据任务自适应调整

### 2. 基于Diffusion的轨迹生成

**核心思想**: 将动作生成建模为扩散过程

**方法**: DiffusionDrive, DiffusionPolicy

**训练**:

前向扩散:
$$a_t = \sqrt{1-\beta_t} a_{t-1} + \sqrt{\beta_t} \epsilon, \quad \epsilon \sim \mathcal{N}(0, I)$$

逆向去噪:
$$a_{t-1} = \frac{1}{\sqrt{\alpha_t}} \left( a_t - \frac{1-\alpha_t}{\sqrt{1-\bar{\alpha}_t}} \epsilon_\theta(a_t, t, c) \right)$$

其中$$c$$为条件(vision+language features)。

**截断扩散** (DiffusionDrive):

不从纯噪声开始,而是从锚点(anchor)加噪声:

$$a_T = a_{\text{anchor}} + \sigma_T \epsilon$$

其中$$a_{\text{anchor}}$$是聚类得到的代表性轨迹,$$\sigma_T$$远小于标准扩散。

**优势**:
- 多模态: 自然建模多样化动作分布
- 质量高: 生成平滑、符合物理约束的轨迹

**挑战**:
- 推理慢: 需要多步去噪 (通常20-50步)
- 训练复杂: 需要设计噪声schedule

**加速方案**:
- DDIM: 10步采样
- 截断扩散: 2步采样 (DiffusionDrive)

### 3. 世界模型集成

**核心思想**: 在VLA中集成世界模型,实现模拟-规划-执行闭环

**架构**:
```
VLA Model
  ↓
Generate Action Sequence
  ↓
World Model (预测未来状态)
  ↓
Evaluate Trajectory
  ↓
Re-plan if necessary
```

**世界模型**: GAIA-1, UniSim, DreamerV3

**优势**:
- 安全性: 在模拟中验证动作可行性
- 长horizon规划: 支持多步推理
- 样本效率: 减少真实环境交互

**挑战**:
- 模拟gap: 世界模型不准确导致规划失败
- 计算开销: 需要多次模型前向

### 4. VLA+RL闭环

**流程**:

```
1. SFT on 离线数据 → 基础策略
2. Deploy到环境 → 收集轨迹
3. 标注/评分轨迹 → Reward signal
4. RL优化 → 提升策略
5. 返回步骤2
```

**关键技术**:
- Online RL: PPO, SAC
- Offline RL: IQL, CQL (利用收集的buffer)
- RLHF: 人类偏好学习

**成功案例**:
- Alpamayo-R1: GRPO后训练,提升18%成功率
- RT-X: 结合人类演示和RL,实现复杂操作

---

## 论文表

| 模型 | 机构 | 发表时间 | LLM骨干 | Vision Encoder | 动作表示 | 训练数据 | 代码 |
|------|------|---------|---------|---------------|---------|----------|------|
| RT-2 | DeepMind | 2023.07 | T5-Base (220M) | ViT-B/16 | 离散token | Open-X (1M) | ❌ |
| OpenVLA | Stanford | 2024.06 | Llama-7B | SigLIP-400M | 离散token | Open-X (970K) | ✅ |
| Pi-0.5 | Physical Intelligence | 2025.04 | PaliGemma-2B | SigLIP-400M | 混合(离散+flow) | 12形态机器人 | ❌ |
| Alpamayo-R1 | Waabi | 2025.02 | Mamba-2B | TriPlane | 离散+单车模型 | Cosmos-Reason | ❌ |
| Octo | Berkeley | 2024.08 | - | ViT | 离散token | Open-X (800K) | ✅ |

---

## 实现技巧总结

### 训练稳定性

1. **梯度裁剪**: `torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)`
2. **学习率预热**: 前1000步线性预热
3. **混合精度**: `torch.cuda.amp`
4. **梯度累积**: 小batch size时模拟大batch

### 数据增强

1. **图像增强**: Random crop, color jitter, flip
2. **动作噪声**: 添加高斯噪声增强鲁棒性
3. **时间采样**: 随机采样action chunk起点

### 推理优化

1. **KV Cache**: 缓存历史token的key-value
2. **量化**: INT8量化,速度提升2倍
3. **编译**: `torch.compile(model)`
4. **批处理**: 多个请求打包推理

### 评估指标

1. **成功率** (Success Rate): 任务完成百分比
2. **IQM** (Interquartile Mean): 去除极值的平均成功率
3. **轨迹误差**: 与专家轨迹的L2距离
4. **推理延迟**: 单步动作生成时间

---

## 参考资源

### 开源项目

- [OpenVLA](https://github.com/openvla/openvla): Stanford开源VLA模型
- [Open-X-Embodiment](https://robotics-transformer-x.github.io/): 跨机器人数据集
- [LIBERO](https://libero-project.github.io/): 机器人操作benchmark
- [RoboMimic](https://robomimic.github.io/): 机器人学习框架

### 相关论文

1. **RT-2**: [arxiv.org/abs/2307.15818](https://arxiv.org/abs/2307.15818)
2. **OpenVLA**: [arxiv.org/abs/2406.09246](https://arxiv.org/abs/2406.09246)
3. **Pi-0.5**: [arxiv.org/abs/2504.16054](https://arxiv.org/abs/2504.16054)
4. **Alpamayo-R1**: [arxiv.org/abs/2502.xxxxx](https://arxiv.org/abs/2502.xxxxx)

### 数据集

- **Open-X-Embodiment**: 1M+ 轨迹, 22机器人
- **Bridge-V2**: 60K 轨迹, 单臂操作
- **RT-1 Dataset**: 130K 轨迹, 日常任务
- **LIBERO**: 仿真benchmark, 4任务套件

---

**文档生成**: 基于HuggingFace VLM排行榜 Top 5模型分析

**更新时间**: 2025-02-25

**版本**: v1.0
