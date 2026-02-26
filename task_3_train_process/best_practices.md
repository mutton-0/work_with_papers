# 大模型训练最佳实践

最后更新: 2026-02-25

本文档汇总了从GPT-3、LLaMA 2、CLIP、Gemini等模型训练经验中提炼的最佳实践，以及分布式训练、PEFT、效率优化等领域的前沿技术。

## 目录

1. [训练前准备](#训练前准备)
2. [架构设计](#架构设计)
3. [数据工程](#数据工程)
4. [训练配置](#训练配置)
5. [分布式策略](#分布式策略)
6. [效率优化](#效率优化)
7. [训练稳定性](#训练稳定性)
8. [监控与调试](#监控与调试)
9. [参数高效微调](#参数高效微调)
10. [场景化建议](#场景化建议)

---

## 训练前准备

### 1.1 硬件选择

#### GPU选择建议

| 模型规模 | 推荐GPU | 数量估算 | 内存要求 |
|---------|---------|---------|---------|
| <1B | RTX 3090/4090 | 1-4 | 24GB |
| 1-10B | A100 40GB | 4-16 | 40GB |
| 10-100B | A100 80GB | 16-128 | 80GB |
| >100B | H100 80GB | 128-1024 | 80GB |

#### 关键考虑因素
1. **内存带宽**: HBM带宽影响训练速度，H100 > A100 > V100
2. **互连带宽**: NVLink > PCIe，单节点内优先NVLink
3. **网络**: InfiniBand (200Gbps+) 对多节点训练至关重要
4. **精度支持**: A100/H100支持BF16，V100仅支持FP16

### 1.2 数据准备

#### 数据清洗检查清单
- [x] 去重 (MinHash + LSH，目标>70%去重率)
- [x] 质量过滤 (使用分类器，保留top 50-80%)
- [x] 长度过滤 (移除过短<50 tokens或过长>10K tokens文本)
- [x] 语言识别 (保留目标语言，移除混杂内容)
- [x] PII删除 (个人身份信息、敏感数据)
- [x] 格式标准化 (统一编码UTF-8，标准化空白符)

#### 数据集组成建议 (语言模型)
```
通用语料 (70-80%):
  - Common Crawl (过滤后): 60%
  - Wikipedia: 10%
  - Books: 10%

高质量语料 (15-25%, 重复采样2-3x):
  - Academic papers: 5%
  - Code repositories: 5%
  - QA pairs: 5%
  - Curated web: 5%

对话/指令 (SFT阶段):
  - 10K-30K高质量示例 > 100K低质量示例
```

#### 多模态数据准备
```
图文对齐 (CLIP风格):
  - 400M-10B图文对
  - 最小增强 (random crop only)
  - Alt-text质量过滤
  - 去重 (图像哈希 + 文本哈希)

交错序列 (Gemini风格):
  - 文本-图像-文本交错
  - 保持时序对齐
  - 多模态数据占20-40%
```

### 1.3 代码组织

#### 推荐项目结构
```
project/
├── configs/              # 配置文件
│   ├── model/           # 模型配置
│   ├── data/            # 数据配置
│   └── training/        # 训练超参数
├── src/
│   ├── models/          # 模型定义
│   ├── data/            # 数据加载
│   ├── training/        # 训练循环
│   └── utils/           # 工具函数
├── scripts/
│   ├── pretrain.sh      # 预训练脚本
│   ├── finetune.sh      # 微调脚本
│   └── eval.sh          # 评估脚本
└── notebooks/           # 分析notebook
```

#### 实验管理
- 使用 Weights & Biases 或 MLflow 追踪实验
- Git管理代码，记录每次运行的commit hash
- 保存完整的config文件到checkpoint目录
- 实验命名规范: `{model}_{size}_{date}_{experiment_id}`

---

## 架构设计

### 2.1 Transformer架构选择

#### 推荐配置 (基于LLaMA 2, Gemini经验)

**7B模型**:
```python
layers = 32
hidden_dim = 4096
intermediate_dim = 11008  # SwiGLU (2.7x hidden_dim)
num_attention_heads = 32
num_kv_heads = 8         # GQA, 4:1 ratio
head_dim = 128           # hidden_dim / num_attention_heads
vocab_size = 32000
max_seq_length = 4096
```

**70B模型**:
```python
layers = 80
hidden_dim = 8192
intermediate_dim = 28672  # SwiGLU
num_attention_heads = 64
num_kv_heads = 8         # GQA, 8:1 ratio
head_dim = 128
vocab_size = 32000
max_seq_length = 4096
```

### 2.2 关键设计选择

#### 位置编码
- **推荐**: RoPE (Rotary Position Embedding)
  - 更好的长度外推能力
  - 相对位置建模
  - 无需学习，参数0
- **备选**: ALiBi (Attention with Linear Biases)
  - 适合超长上下文

#### 激活函数
- **推荐**: SwiGLU
  - 性能优于GELU和ReLU
  - 计算量增加但值得
  - Formula: `SwiGLU(x, W, V) = Swish(xW) ⊗ (xV)`
- **备选**: GELU (经典选择)

#### 归一化
- **推荐**: RMSNorm
  - 比LayerNorm更简单高效
  - 不计算均值，只归一化方差
  - Formula: `RMSNorm(x) = x / RMS(x) * γ`
- **位置**: Pre-norm (归一化在注意力/MLP之前)

#### 注意力优化
- **推荐**: Grouped-Query Attention (GQA)
  - Query heads : KV heads = 4:1 或 8:1
  - 8x减少KV cache，显著加速推理
  - 训练性能基本无损失
- **必须**: Flash Attention 2
  - 2-4x加速
  - 内存从O(N²)降到O(N)

### 2.3 多模态架构

#### 视觉编码器选择
- **VLA模型**: CLIP ViT-L/14 或 SigLIP-L
- **密集任务**: DINOv2-g
- **零样本**: SigLIP (最佳性能)

#### 融合策略
- **Native multimodal** (Gemini风格): 最佳但训练成本高
- **Cross-attention** (Flamingo风格): 灵活，易于训练
- **Linear projection** (LLaVA风格): 最简单，效果好

---

## 数据工程

### 3.1 数据去重

#### MinHash + LSH方法
```python
# 推荐配置
num_perm = 128           # MinHash排列数
jaccard_threshold = 0.8  # 相似度阈值
ngram = 5                # n-gram大小

# 预期效果
去重率: 60-80% (Common Crawl)
性能提升: +2-3% (预训练loss)
```

#### 图像去重
```python
# 使用感知哈希 (pHash)
hash_size = 16
threshold = 10  # Hamming距离

# 近似去重 (FAISS)
使用ResNet/CLIP特征 + 余弦相似度
threshold = 0.95
```

### 3.2 数据质量过滤

#### 文本质量分类器
```python
# 训练分类器区分高质量/低质量文本
特征:
  - 困惑度 (使用小型LM)
  - 重复n-gram比例
  - 特殊字符密度
  - 平均单词长度
  - 句子完整性

阈值: 保留top 50-80% (根据数据规模)
```

#### 图文对齐过滤 (CLIP风格)
```python
# 使用CLIP计算图文相似度
similarity_threshold = 0.28  # CLIP论文推荐值
过滤掉相似度低的样本
```

### 3.3 数据增强

#### 语言模型: 最小增强
```
推荐: 无增强或轻微增强
  - Random masking (仅MLM预训练)
  - Span corruption (T5风格)
避免: 回译、同义词替换等 (效果有限)
```

#### 多模态: 图像增强
```python
# CLIP推荐 (最简单最有效)
transforms = [
    RandomResizedCrop(224, scale=(0.9, 1.0)),
    RandomHorizontalFlip(),
    Normalize(mean=[0.48145466, 0.4578275, 0.40821073],
              std=[0.26862954, 0.26130258, 0.27577711])
]

# 避免: 过度增强 (颜色抖动、旋转等)
# 原因: 破坏图文对应关系
```

### 3.4 数据采样

#### 高质量数据重复采样
```python
# GPT-3经验
Common Crawl: 采样1次 (epoch=1)
WebText2: 采样2.9次 (epoch=2.9)
Books: 采样1.5次
Wikipedia: 采样3.4次

# 原则: 高质量数据多次采样
质量评分 > 8/10: 3-5x采样
质量评分 6-8/10: 1-2x采样
质量评分 < 6/10: 0.5-1x采样
```

#### 多语言混合
```python
# 根据资源丰富度调整比例
英语: 60-70%
其他高资源语言: 20-30%
低资源语言: 5-10% (过采样)
```

---

## 训练配置

### 4.1 优化器选择

#### AdamW (标准选择)
```python
optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=3e-4,              # 基础LR，根据模型规模调整
    betas=(0.9, 0.95),    # β1=0.9, β2=0.95-0.999
    eps=1e-8,
    weight_decay=0.1      # 标准值
)
```

#### LAMB (大batch训练)
```python
# 用于batch size > 8K的场景
from apex.optimizers import FusedLAMB

optimizer = FusedLAMB(
    model.parameters(),
    lr=5e-3,              # 可以使用更高LR
    betas=(0.9, 0.999),
    eps=1e-6,
    weight_decay=0.01
)
```

#### Lion (内存受限)
```python
# 内存节省33% vs AdamW
from lion_pytorch import Lion

optimizer = Lion(
    model.parameters(),
    lr=1e-4,              # Lion需要更小的LR (约AdamW的1/3)
    betas=(0.9, 0.99),
    weight_decay=0.1      # Lion对weight decay更敏感
)
```

### 4.2 学习率调度

#### 标准Cosine Decay配置
```python
from torch.optim.lr_scheduler import CosineAnnealingLR

# 阶段1: Warmup (2000-4000 steps)
warmup_steps = 2000
warmup_init_lr = 0  # 从0开始

# 阶段2: Cosine decay
max_lr = 3e-4        # 峰值LR
min_lr = max_lr * 0.1  # 最终LR为峰值的10%
total_steps = 100000

# LR计算
def get_lr(step):
    if step < warmup_steps:
        return max_lr * step / warmup_steps
    else:
        progress = (step - warmup_steps) / (total_steps - warmup_steps)
        return min_lr + 0.5 * (max_lr - min_lr) * (1 + cos(pi * progress))
```

#### 学习率缩放规则
```python
# 基于模型规模
base_lr = 3e-4
model_size_scaling = {
    "< 1B": base_lr,
    "1-10B": base_lr * 0.5,     # 1.5e-4
    "10-100B": base_lr * 0.3,   # 1e-4
    "> 100B": base_lr * 0.1     # 3e-5
}

# 基于batch size (线性缩放)
effective_batch = global_batch_size / base_batch_size
lr = base_lr * sqrt(effective_batch)  # 或 linear scaling
```

### 4.3 Batch Size选择

#### 语言模型 (token-based)
```python
# 推荐batch size (tokens)
模型规模 < 1B: 256K - 512K tokens
模型规模 1-10B: 1M - 2M tokens
模型规模 10-100B: 2M - 4M tokens
模型规模 > 100B: 4M - 8M tokens

# 实现方式
micro_batch_size = 4  # 每GPU
gradient_accumulation_steps = 8
num_gpus = 64
effective_batch = micro_batch_size * gradient_accumulation_steps * num_gpus * seq_length
# 例: 4 * 8 * 64 * 2048 = 4.2M tokens
```

#### 对比学习 (sample-based)
```python
# CLIP推荐
batch_size = 32768  # 非常大的batch

# 实现
micro_batch = 128  # 每GPU
num_gpus = 256
effective_batch = micro_batch * num_gpus = 32768

# 使用分布式对比学习
使用all-gather收集所有GPU的embeddings
在全局batch上计算对比loss
```

### 4.4 序列长度

#### 递增训练策略
```python
# 从短序列开始，逐步增加
阶段1 (0-50%): seq_len = 1024
阶段2 (50-80%): seq_len = 2048
阶段3 (80-100%): seq_len = 4096

# 优势: 加速训练，降低内存
# 注意: 位置编码需支持外推 (使用RoPE)
```

#### 长上下文训练
```python
# Gemini 1.5: 1M tokens
策略:
  1. 基础训练: 4K-8K context
  2. 上下文扩展: 渐进式增加到32K-128K
  3. 长上下文微调: 1M tokens (小数据集)

技术:
  - Flash Attention (必须)
  - Ring Attention (跨GPU分布KV cache)
  - 位置编码外推 (RoPE with scaling)
```

---

## 分布式策略

### 5.1 并行策略选择

#### 决策树
```
模型规模 < 10B:
  └─> Data Parallel (DDP/FSDP)
      配置: FSDP with FULL_SHARD

模型规模 10B-100B:
  └─> Data Parallel + Tensor Parallel
      配置: DP × TP(4-8)
      示例: 64 GPUs = DP(8-16) × TP(4-8)

模型规模 > 100B:
  └─> 3D Parallelism (DP + TP + PP)
      配置: DP × TP × PP
      示例: 256 GPUs = DP(4) × TP(8) × PP(8)
```

### 5.2 FSDP配置 (推荐: <10B模型)

```python
from torch.distributed.fsdp import FullyShardedDataParallel as FSDP
from torch.distributed.fsdp import ShardingStrategy

model = FSDP(
    model,
    sharding_strategy=ShardingStrategy.FULL_SHARD,  # ZeRO-3风格
    mixed_precision=bf16_policy,
    backward_prefetch=BackwardPrefetch.BACKWARD_PRE,  # 预取，加速
    forward_prefetch=True,
    limit_all_gathers=True,
    use_orig_params=False  # 节省内存
)

# 内存节省: ~8-16x (取决于GPU数量)
# 性能: 85-95%效率
```

### 5.3 ZeRO配置 (DeepSpeed)

```python
# ZeRO-2 (推荐平衡点)
{
    "zero_optimization": {
        "stage": 2,  # Partition optimizer states + gradients
        "offload_optimizer": {
            "device": "cpu",  # 可选: Offload到CPU
            "pin_memory": true
        },
        "overlap_comm": true,
        "contiguous_gradients": true,
        "reduce_bucket_size": 5e8,  # 500MB
        "allgather_bucket_size": 5e8
    },
    "fp16": {
        "enabled": false
    },
    "bf16": {
        "enabled": true
    }
}

# 内存节省: 8x vs DDP
# 性能: 90-95%效率
```

### 5.4 3D并行配置 (> 100B模型)

#### LLaMA 65B示例 (64 A100)
```python
TP = 8   # Tensor parallel within node (NVLink)
PP = 4   # Pipeline parallel across nodes
DP = 2   # Data parallel
Total GPUs = TP × PP × DP = 8 × 4 × 2 = 64

micro_batch_size = 2
gradient_accumulation_steps = 4  # >= PP degree
global_batch_size = micro_batch_size × gradient_accumulation × DP
                  = 2 × 4 × 2 = 16 samples
```

#### GPT-3 175B示例 (256 A100)
```python
TP = 8   # Tensor parallel
PP = 8   # Pipeline parallel
DP = 4   # Data parallel
Total GPUs = 8 × 8 × 4 = 256

micro_batch_size = 2
gradient_accumulation_steps = 8
global_batch_size = 2 × 8 × 4 = 64 samples
```

### 5.5 通信优化

#### NCCL优化
```bash
# 环境变量
export NCCL_DEBUG=INFO
export NCCL_IB_DISABLE=0              # 启用InfiniBand
export NCCL_IB_GID_INDEX=3
export NCCL_SOCKET_IFNAME=eth0
export NCCL_IB_HCA=mlx5_0:1,mlx5_1:1  # 指定IB设备

# 性能调优
export NCCL_MIN_NRINGS=8              # 增加ring数量
export NCCL_BUFFSIZE=8388608          # 8MB buffer
export NCCL_P2P_LEVEL=LOC             # GPU Direct
```

#### Gradient Bucketing
```python
# DDP配置
model = DDP(
    model,
    bucket_cap_mb=25,        # Bucket大小 (25MB for <10B, 100MB for >10B)
    gradient_as_bucket_view=True,  # 节省内存
    static_graph=True        # 如果图不变，启用优化
)
```

---

## 效率优化

### 6.1 混合精度训练

#### BF16 (推荐: A100/H100)
```python
from torch.cuda.amp import autocast, GradScaler

# 优势: 与FP32相同的动态范围，无需loss scaling
scaler = GradScaler(enabled=False)  # BF16不需要scaler

with autocast(dtype=torch.bfloat16):
    output = model(input)
    loss = criterion(output, target)

loss.backward()
optimizer.step()

# 效果:
# - 内存: 50%节省
# - 速度: 2-3x加速
# - 稳定性: 优于FP16
```

#### FP16 (V100等老GPU)
```python
from torch.cuda.amp import autocast, GradScaler

scaler = GradScaler()  # 需要loss scaling

with autocast(dtype=torch.float16):
    output = model(input)
    loss = criterion(output, target)

scaler.scale(loss).backward()
scaler.step(optimizer)
scaler.update()

# 效果:
# - 内存: 50%节省
# - 速度: 2x加速
# - 注意: 可能loss爆炸，需要仔细调试
```

### 6.2 Flash Attention (必须使用!)

```python
from flash_attn import flash_attn_qkvpacked_func

# 替换标准attention
# Standard: O(N²) memory
# Flash: O(N) memory, 2-4x faster

# 安装
pip install flash-attn --no-build-isolation

# 在Transformer中使用
def forward(self, x):
    qkv = self.qkv_proj(x)  # [batch, seq_len, 3*hidden_dim]
    qkv = rearrange(qkv, 'b s (three h d) -> b s three h d', three=3, h=self.num_heads)

    # Flash Attention
    out = flash_attn_qkvpacked_func(
        qkv,
        causal=self.is_causal,
        softmax_scale=1.0 / sqrt(self.head_dim)
    )
    return out

# 效果:
# - 内存: O(N²) → O(N)
# - 速度: 2-4x加速
# - 质量: 数值上等价
```

### 6.3 Gradient Checkpointing

```python
from torch.utils.checkpoint import checkpoint

# 方案1: 全层checkpoint
def forward(self, x):
    for layer in self.layers:
        x = checkpoint(layer, x, use_reentrant=False)
    return x

# 方案2: 选择性checkpoint (推荐)
# 每隔N层checkpoint一次
checkpoint_every_n = 3
for i, layer in enumerate(self.layers):
    if i % checkpoint_every_n == 0:
        x = checkpoint(layer, x)
    else:
        x = layer(x)

# 效果:
# - 内存节省: 60-80% (activation memory)
# - 速度损失: 20-30% (需要重计算)
# - 推荐: 内存紧张时使用
```

### 6.4 编译优化

```python
# PyTorch 2.0+
import torch

model = torch.compile(
    model,
    mode="max-autotune",  # 或 "reduce-overhead", "default"
    fullgraph=True,
    backend="inductor"
)

# 效果:
# - 速度: 10-30%加速 (取决于模型)
# - 首次运行慢 (编译开销)
# - 适合: 生产环境，长时间训练
```

---

## 训练稳定性

### 7.1 梯度裁剪

```python
# 推荐配置
torch.nn.utils.clip_grad_norm_(
    model.parameters(),
    max_norm=1.0,         # 标准值，适用于大多数模型
    norm_type=2.0         # L2 norm
)

# 分模型规模
< 1B模型: max_norm = 1.0
1-10B模型: max_norm = 1.0
10-100B模型: max_norm = 0.5-1.0
> 100B模型: max_norm = 0.3-0.5  # 更保守

# 监控: 如果经常触发裁剪 (>50%的steps)，考虑降低LR
```

### 7.2 Loss监控

#### 正常Loss曲线特征
```
预训练初期 (0-10% steps):
  - Loss快速下降
  - 可能有小波动 (正常)

预训练中期 (10-80% steps):
  - Loss稳定缓慢下降
  - 斜率逐渐减小

预训练后期 (80-100% steps):
  - Loss非常缓慢下降
  - 可能有plateau (正常)
```

#### 异常情况处理

**Loss突然上升 (spike)**:
```python
原因:
  1. 梯度爆炸
  2. 学习率过高
  3. 数据异常 (极长序列，特殊字符)
  4. 数值不稳定 (FP16)

解决:
  1. 加强梯度裁剪 (降低max_norm)
  2. 降低学习率 (0.5x-0.8x)
  3. 切换到BF16
  4. 跳过异常batch (loss > threshold)
  5. 从之前checkpoint恢复
```

**Loss不下降**:
```python
原因:
  1. 学习率过高/过低
  2. Batch size过小
  3. 数据质量差
  4. 模型初始化问题

解决:
  1. 调整LR (试试0.5x或2x)
  2. 增大batch size (通过gradient accumulation)
  3. 检查数据 (采样一些batch查看)
  4. 重新初始化模型
```

**Loss变为NaN**:
```python
原因:
  1. FP16数值溢出
  2. 梯度爆炸
  3. 学习率过高

解决:
  1. 切换到BF16 (首选)
  2. 使用gradient scaling (FP16)
  3. 降低学习率
  4. 加强梯度裁剪
  5. 检查数据是否有NaN
```

### 7.3 训练曲线监控

```python
# 关键指标
必须监控:
  - Training loss (每step)
  - Validation loss (每N steps)
  - Learning rate (每step)
  - Gradient norm (每step)
  - GPU memory utilization

建议监控:
  - Throughput (samples/sec, tokens/sec)
  - Perplexity (exp(loss))
  - Gradient statistics (mean, std, max)
  - Weight statistics (mean, std)
  - Attention weights (采样可视化)

# 异常检测
if grad_norm > 10 * running_avg_grad_norm:
    log_warning("Gradient spike detected")

if loss > 2 * running_avg_loss:
    log_warning("Loss spike detected")
    # 可选: skip this batch
```

---

## 监控与调试

### 8.1 实验追踪

#### Weights & Biases配置
```python
import wandb

wandb.init(
    project="my-llm-training",
    name=f"{model_size}_{date}_{experiment_id}",
    config={
        "model": model_config,
        "training": training_config,
        "data": data_config
    }
)

# 每step记录
wandb.log({
    "train/loss": loss.item(),
    "train/lr": current_lr,
    "train/grad_norm": grad_norm,
    "system/gpu_memory_gb": torch.cuda.max_memory_allocated() / 1e9
}, step=global_step)

# 每N steps记录
if step % eval_interval == 0:
    wandb.log({
        "eval/loss": eval_loss,
        "eval/perplexity": exp(eval_loss)
    }, step=global_step)
```

### 8.2 Profiling

```python
from torch.profiler import profile, ProfilerActivity

# 运行profiler (前几个steps)
with profile(
    activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA],
    record_shapes=True,
    profile_memory=True,
    with_stack=True
) as prof:
    for _ in range(10):  # Profile 10 steps
        output = model(input)
        loss = criterion(output, target)
        loss.backward()
        optimizer.step()

# 分析结果
print(prof.key_averages().table(sort_by="cuda_time_total"))

# 导出Chrome trace
prof.export_chrome_trace("trace.json")
# 在 chrome://tracing 中打开

# 寻找瓶颈
瓶颈类型:
  1. Data loading: 增加num_workers, 使用prefetch
  2. Forward pass: 使用Flash Attention, 编译优化
  3. Backward pass: Gradient checkpointing, 混合精度
  4. Communication: NCCL优化, bucket size调整
```

### 8.3 内存分析

```python
# 打印内存占用
import torch

def print_memory_usage():
    allocated = torch.cuda.memory_allocated() / 1e9
    reserved = torch.cuda.memory_reserved() / 1e9
    max_allocated = torch.cuda.max_memory_allocated() / 1e9
    print(f"Allocated: {allocated:.2f} GB")
    print(f"Reserved: {reserved:.2f} GB")
    print(f"Max allocated: {max_allocated:.2f} GB")

# 内存估算公式
# Model parameters: 4 bytes * num_params (FP32) or 2 bytes (FP16/BF16)
# Optimizer states: 8 bytes * num_params (AdamW) or 4 bytes (Lion)
# Gradients: same as parameters
# Activations: depends on batch size and sequence length

# 示例: 7B模型, BF16
parameters = 7e9 * 2 = 14 GB
optimizer = 7e9 * 8 = 56 GB
gradients = 7e9 * 2 = 14 GB
activations = ~20-40 GB (batch dependent)
total = ~100-120 GB per GPU (without FSDP/ZeRO)

# 使用FSDP/ZeRO-3 后
total_per_gpu = total / num_gpus
```

### 8.4 Checkpoint策略

```python
# 推荐配置
checkpoint_config = {
    "save_interval": 1000,           # 每1000 steps保存
    "keep_last_n": 3,                # 保留最近3个checkpoint
    "save_best": True,               # 保存最佳val loss checkpoint
    "save_optimizer": True,          # 保存optimizer state
    "async_save": True,              # 异步保存 (不阻塞训练)
}

# 保存内容
checkpoint = {
    "model_state_dict": model.state_dict(),
    "optimizer_state_dict": optimizer.state_dict(),
    "scheduler_state_dict": scheduler.state_dict(),
    "global_step": global_step,
    "epoch": epoch,
    "config": config,
    "git_commit": git_commit_hash,
    "training_time": total_training_time
}

# 恢复训练
checkpoint = torch.load("checkpoint.pt")
model.load_state_dict(checkpoint["model_state_dict"])
optimizer.load_state_dict(checkpoint["optimizer_state_dict"])
start_step = checkpoint["global_step"]
```

---

## 参数高效微调

### 9.1 方法选择

#### 快速决策表

| 场景 | 推荐方法 | Rank/规模 | 理由 |
|------|---------|----------|------|
| 通用微调 | LoRA | r=8-16 | 平衡性最好 |
| 内存极限 | QLoRA | r=16-64 | 90%内存节省 |
| 最优性能 | AdaLoRA | budget=same | 自适应分配 |
| 多任务部署 | Adapter | m=256 | 易于切换 |
| 生成任务 | Prefix-Tuning | L=20-50 | 生成能力强 |
| 极简场景 | BitFit | - | 仅调bias |

### 9.2 LoRA配置

```python
from peft import LoraConfig, get_peft_model

# 推荐配置
lora_config = LoraConfig(
    r=16,                          # Rank (8=baseline, 16=standard, 32-64=high)
    lora_alpha=32,                 # Scaling factor (通常2*r)
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                    "gate_proj", "up_proj", "down_proj"],  # LLaMA
    lora_dropout=0.05,             # Dropout (0.05-0.1)
    bias="none",                   # 不训练bias
    task_type="CAUSAL_LM"
)

model = get_peft_model(base_model, lora_config)
model.print_trainable_parameters()
# trainable params: 4M (0.06%) || all params: 7B (100%)

# 训练超参数
optimizer = AdamW(model.parameters(), lr=3e-4)  # 比full FT高10x
warmup_steps = 100
batch_size = 4  # 可以用小batch
gradient_accumulation_steps = 4
```

### 9.3 QLoRA配置 (内存受限)

```python
from transformers import BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

# 4-bit量化配置
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",           # NormalFloat4 (推荐)
    bnb_4bit_use_double_quant=True,      # 双重量化
    bnb_4bit_compute_dtype=torch.bfloat16
)

# 加载模型 (4-bit)
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-70b-hf",
    quantization_config=bnb_config,
    device_map="auto"  # 自动分配
)

# 准备模型
model = prepare_model_for_kbit_training(model)

# LoRA配置 (可以用更大的rank)
lora_config = LoraConfig(r=64, lora_alpha=128, ...)
model = get_peft_model(model, lora_config)

# 内存占用: 70B模型仅需48GB (单卡A100)
# vs Full FT: 780GB (16x A100)
```

### 9.4 训练技巧

#### LoRA特定技巧
```python
# 1. 初始化很重要
# Matrix A: Kaiming uniform (默认)
# Matrix B: Zero initialization (critical!)

# 2. Learning rate
# LoRA可以用更高LR (1e-4 to 5e-4)
# 因为只训练小部分参数

# 3. 合并权重 (推理时)
merged_model = model.merge_and_unload()
# W' = W + (B @ A) * (alpha / r)
# 推理无额外开销

# 4. 多任务LoRA
# 训练多个LoRA adapters
# 切换adapter无需重新加载base model
model.set_adapter("task_1")  # 快速切换
```

---

## 场景化建议

### 10.1 预训练大模型 (10B-100B)

#### 配置模板
```python
# 模型: 13B参数
architecture = {
    "layers": 40,
    "hidden_dim": 5120,
    "num_heads": 40,
    "num_kv_heads": 8,  # GQA
    "intermediate_dim": 13824,  # SwiGLU
    "max_seq_length": 4096,
    "vocab_size": 32000,
    "rope_theta": 10000
}

# 数据: 2T tokens
data = {
    "CommonCrawl": 1.4T tokens (70%),
    "Books": 200B tokens (10%),
    "Code": 200B tokens (10%),
    "Wikipedia": 100B tokens (5%),
    "Academic": 100B tokens (5%)
}

# 训练配置
training = {
    "global_batch_size": "4M tokens",
    "sequence_length": 4096,
    "learning_rate": 1.5e-4,
    "min_lr": 1.5e-5,
    "warmup_steps": 2000,
    "total_steps": 120000,  # ~2T tokens / 4M batch
    "optimizer": "AdamW",
    "betas": (0.9, 0.95),
    "weight_decay": 0.1,
    "grad_clip": 1.0,
    "precision": "BF16"
}

# 硬件: 64x A100 80GB
parallelism = {
    "TP": 8,  # Within node
    "PP": 1,  # No pipeline
    "DP": 8,  # Data parallel
    "activation_checkpointing": True,
    "flash_attention": True
}

# 预期
training_time = "14-21 days"
cost = "$200K-$400K" (cloud pricing)
throughput = "~30K tokens/sec/GPU"
```

### 10.2 微调预训练模型

#### LoRA微调 (推荐)
```python
# 场景: 在13B模型上微调特定任务

# LoRA配置
lora_r = 16
trainable_params = "~8M (0.06%)"

# 数据: 10K-50K高质量示例
data_size = "30K examples"
format = "instruction + input + output"

# 训练
batch_size = 4  # micro-batch per GPU
gradient_accumulation = 4
learning_rate = 3e-4  # 高于full FT
epochs = 3
training_time = "4-12 hours on 8x A100"

# 硬件: 8x A100 40GB足够
parallelism = "FSDP or DDP"
memory_per_gpu = "~35GB"
```

#### Full Fine-tuning
```python
# 仅在必要时使用 (LoRA不够时)

# 数据: >100K examples
# 学习率: 1e-5 to 3e-5 (低于LoRA)
# 硬件: 与预训练相当
# 时间: 比LoRA长10-50x
```

### 10.3 多模态训练 (CLIP风格)

#### 配置模板
```python
# Vision Encoder: ViT-L/14 (304M params, frozen or trainable)
# Text Encoder: Transformer (63M params)
# Projection: 768 → 512

# 数据: 400M - 10B 图文对
data = {
    "source": "Web crawl (alt-text)",
    "filtering": "CLIP similarity > 0.28",
    "augmentation": "Random crop + flip only",
    "size": "400M pairs"
}

# 训练配置
training = {
    "batch_size": 32768,  # Very large!
    "learning_rate": 3e-3,  # 高LR for contrastive
    "warmup_steps": 2000,
    "epochs": 32,
    "optimizer": "Adam",
    "precision": "FP16 or BF16",
    "temperature": 0.07  # Learnable
}

# 分布式: 256 GPUs
parallelism = "Pure Data Parallel"
communication = "All-gather embeddings for global batch"

# 训练时间: 12-18 days on 256 V100
```

### 10.4 长上下文训练

#### Context Length Extension
```python
# 从4K扩展到128K

# 阶段1: 基础训练 (4K)
stage_1 = {
    "context": 4096,
    "data": "2T tokens",
    "time": "80% of training"
}

# 阶段2: 上下文扩展 (32K)
stage_2 = {
    "context": 32768,
    "data": "100B tokens",
    "RoPE_scaling": 8.0,  # 32K / 4K
    "flash_attention": "Mandatory",
    "time": "15% of training"
}

# 阶段3: 长上下文微调 (128K)
stage_3 = {
    "context": 131072,
    "data": "10B tokens (high quality)",
    "RoPE_scaling": 32.0,
    "time": "5% of training"
}

# 技术要求
requirements = [
    "Flash Attention 2",
    "RoPE with scaling",
    "Gradient checkpointing (必须)",
    "Possibly Ring Attention for >128K"
]
```

---

## 总结: Top 10最重要的实践

### 1. 数据质量 > 数据数量
高质量数据少量重复采样优于大量低质量数据。去重、过滤、评估质量。

### 2. 使用BF16 (如果硬件支持)
比FP16更稳定，无需loss scaling。A100/H100必用。

### 3. 必须使用Flash Attention
2-4x加速，内存从O(N²)到O(N)。无任何理由不用。

### 4. 梯度裁剪 (max_norm=1.0)
防止训练崩溃的最后一道防线。所有大模型训练必须。

### 5. 充分的Warmup (≥2000 steps)
避免训练初期的不稳定。学习率从0缓慢上升。

### 6. 监控梯度范数
异常的梯度范数是问题的早期信号。持续监控。

### 7. Checkpoint频繁保存
硬件故障、loss spike随时可能发生。每1000步保存。

### 8. 合理的并行策略
- <10B: FSDP/DDP
- 10-100B: FSDP + TP
- >100B: 3D并行

### 9. 使用LoRA微调而非Full FT
除非有特殊原因，LoRA几乎总是更好的选择。

### 10. 从小规模实验开始
在小模型、小数据上验证配置后再scale up。失败要趁早。

---

## 参考资源

### 工具和框架
- **PyTorch FSDP**: https://pytorch.org/docs/stable/fsdp.html
- **DeepSpeed**: https://www.deepspeed.ai/
- **Megatron-LM**: https://github.com/NVIDIA/Megatron-LM
- **HuggingFace Transformers**: https://huggingface.co/docs/transformers
- **PEFT (LoRA)**: https://github.com/huggingface/peft
- **Flash Attention**: https://github.com/Dao-AILab/flash-attention

### 论文
- **Scaling Laws**: Kaplan et al., 2020
- **Chinchilla**: Hoffmann et al., 2022
- **GPT-3**: Brown et al., 2020
- **LLaMA**: Touvron et al., 2023
- **LLaMA 2**: Touvron et al., 2023
- **CLIP**: Radford et al., 2021
- **LoRA**: Hu et al., 2021
- **QLoRA**: Dettmers et al., 2023
- **Flash Attention**: Dao et al., 2022

### 博客和教程
- **OpenAI Blog**: https://openai.com/blog
- **Meta AI Blog**: https://ai.facebook.com/blog
- **Google Research Blog**: https://ai.googleblog.com
- **HuggingFace Blog**: https://huggingface.co/blog

---

最后更新: 2026-02-25
维护者: VLA Training Knowledge Base
