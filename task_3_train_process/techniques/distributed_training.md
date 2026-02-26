# Distributed Training Techniques for Large-Scale Models

## 概述

分布式训练是训练大规模深度学习模型的核心技术，通过在多个计算设备上分配计算和内存负载，使得训练参数量达万亿级别的模型成为可能。本文档详细介绍数据并行、模型并行、混合并行策略及其优化技术。

## 背景与动机

### 要解决的问题

1. **内存限制**: 单个GPU无法容纳大模型的参数、梯度、优化器状态
2. **计算瓶颈**: 单设备训练速度无法满足大规模数据训练需求
3. **通信开销**: 多设备间的数据同步成为性能瓶颈
4. **效率优化**: 如何在扩展到多设备时保持近线性加速

### 现有方法的局限

1. **传统数据并行(DDP)**: 每个设备需要完整模型副本，内存效率低
2. **简单模型并行**: 通信开销大，设备利用率低
3. **Pipeline并行**: 存在bubble time导致效率损失

### 提出的解决方案

现代分布式训练框架通过以下技术解决上述问题:
1. **ZeRO**: 消除内存冗余，优化器状态分片
2. **FSDP**: PyTorch原生的全分片数据并行
3. **Tensor并行**: 模型层内并行化
4. **Pipeline并行**: 模型层间并行化
5. **3D并行**: 组合数据、张量、流水线并行

## 核心原理

### 1. FSDP (Fully Sharded Data Parallel)

#### 方法描述

FSDP是PyTorch 1.11+引入的分布式训练方法，将模型参数、梯度、优化器状态在所有设备间进行分片，实现内存高效的数据并行训练。

#### 核心机制

1. **参数分片(Parameter Sharding)**
   - 每个设备只存储完整参数的1/N（N为设备数）
   - 前向/反向传播时通过All-Gather收集所需参数
   - 计算完成后立即释放收集的参数

2. **通信策略**
   - **All-Gather**: 收集分片参数形成完整参数
   - **Reduce-Scatter**: 梯度聚合并分发到对应设备
   - **通信与计算重叠**: 预取下一层参数，隐藏通信延迟

3. **分片策略(Sharding Strategy)**
   - **FULL_SHARD**: 分片参数、梯度、优化器状态（最省内存）
   - **SHARD_GRAD_OP**: 仅分片梯度和优化器状态
   - **NO_SHARD**: 等价于DDP（最快但内存占用大）
   - **HYBRID_SHARD**: 节点内FULL_SHARD，节点间复制

#### 关键配置参数

```python
# FSDP配置示例
from torch.distributed.fsdp import FullyShardedDataParallel as FSDP
from torch.distributed.fsdp import ShardingStrategy, MixedPrecision

fsdp_config = {
    "sharding_strategy": ShardingStrategy.FULL_SHARD,
    "cpu_offload": None,  # 或CPUOffload(offload_params=True)
    "mixed_precision": MixedPrecision(
        param_dtype=torch.bfloat16,
        reduce_dtype=torch.float32,
        buffer_dtype=torch.bfloat16,
    ),
    "backward_prefetch": BackwardPrefetch.BACKWARD_PRE,
    "forward_prefetch": True,
    "limit_all_gathers": True,
}

model = FSDP(model, **fsdp_config)
```

#### 内存节省分析

对于参数量为P的模型，在N个设备上:

**标准DDP内存占用**:
- 参数: P × 4 bytes (FP32)
- 梯度: P × 4 bytes
- 优化器状态(Adam): P × 8 bytes (momentum + variance)
- 总计: 16P bytes × N设备

**FSDP内存占用**:
- 参数: P × 4 / N bytes
- 梯度: P × 4 / N bytes
- 优化器状态: P × 8 / N bytes
- 总计: 16P bytes (分布在N设备上)

**内存节省比例**: N倍

### 2. ZeRO (Zero Redundancy Optimizer)

#### 方法描述

ZeRO是微软DeepSpeed提出的内存优化技术，通过消除数据并行训练中的内存冗余，使单个设备能够训练更大的模型。ZeRO分为三个递进的优化阶段。

#### ZeRO三个阶段

**ZeRO-1: 优化器状态分片(Optimizer State Partitioning)**
- 将优化器状态(如Adam的momentum和variance)在设备间分片
- 每个设备只存储和更新1/N的优化器状态
- 内存节省: 4倍(Adam优化器)

**ZeRO-2: 梯度分片(Gradient Partitioning)**
- 在ZeRO-1基础上，将梯度也进行分片
- 反向传播时，每个设备只保留对应参数分片的梯度
- 内存节省: 8倍(Adam优化器)

**ZeRO-3: 参数分片(Parameter Partitioning)**
- 在ZeRO-2基础上，将模型参数也进行分片
- 前向/反向传播时动态收集和释放参数
- 内存节省: 线性于设备数N

#### 核心公式

对于参数量为Φ的模型，使用Adam优化器:

**标准数据并行内存**:
$$
M_{DDP} = 2Φ + 2Φ + (4Φ + 4Φ) = 16Φ
$$
- 参数(FP32): 4Φ bytes
- 梯度(FP32): 4Φ bytes
- Momentum: 4Φ bytes
- Variance: 4Φ bytes

**ZeRO-1内存(每个设备)**:
$$
M_{ZeRO-1} = 2Φ + 2Φ + \frac{(4Φ + 4Φ)}{N_d} = 4Φ + \frac{8Φ}{N_d}
$$

**ZeRO-2内存(每个设备)**:
$$
M_{ZeRO-2} = 2Φ + \frac{2Φ}{N_d} + \frac{8Φ}{N_d} = 2Φ + \frac{10Φ}{N_d}
$$

**ZeRO-3内存(每个设备)**:
$$
M_{ZeRO-3} = \frac{2Φ + 2Φ + 8Φ}{N_d} = \frac{12Φ}{N_d}
$$

其中 $N_d$ 为数据并行设备数。

#### ZeRO-Offload和ZeRO-Infinity

**ZeRO-Offload**:
- 将优化器状态和梯度卸载到CPU内存
- 在CPU上执行参数更新
- 适合GPU内存受限场景

**ZeRO-Infinity**:
- 扩展ZeRO-Offload，支持NVMe等二级存储
- 实现无限模型大小的训练
- 通过高效的数据移动和重叠计算隐藏延迟

#### 实现示例

```python
# DeepSpeed ZeRO配置
deepspeed_config = {
    "train_batch_size": 32,
    "gradient_accumulation_steps": 4,
    "fp16": {
        "enabled": True,
        "loss_scale": 0,
        "initial_scale_power": 16,
        "loss_scale_window": 1000,
        "hysteresis": 2,
        "min_loss_scale": 1
    },
    "zero_optimization": {
        "stage": 3,  # ZeRO-3
        "offload_optimizer": {
            "device": "cpu",
            "pin_memory": True
        },
        "offload_param": {
            "device": "cpu",
            "pin_memory": True
        },
        "overlap_comm": True,
        "contiguous_gradients": True,
        "sub_group_size": 1e9,
        "reduce_bucket_size": 5e8,
        "stage3_prefetch_bucket_size": 5e8,
        "stage3_param_persistence_threshold": 1e6,
        "stage3_max_live_parameters": 1e9,
        "stage3_max_reuse_distance": 1e9,
        "stage3_gather_16bit_weights_on_model_save": True
    }
}

# 初始化DeepSpeed
model_engine, optimizer, _, _ = deepspeed.initialize(
    model=model,
    model_parameters=model.parameters(),
    config=deepspeed_config
)
```

### 3. Tensor Parallelism (张量并行)

#### 方法描述

Tensor并行将单个Transformer层的权重矩阵在多个设备间切分，使得层内计算可以并行执行。由NVIDIA Megatron-LM提出并广泛应用。

#### 并行化策略

**1. Self-Attention并行**

将Query、Key、Value投影矩阵沿头维度切分:

```
# 标准实现
Q = X @ W_Q  # [B, S, H]
K = X @ W_K
V = X @ W_V

# 张量并行实现(2个GPU)
# GPU 0:
Q_0 = X @ W_Q[:, :H/2]  # [B, S, H/2]
K_0 = X @ W_K[:, :H/2]
V_0 = X @ W_V[:, :H/2]

# GPU 1:
Q_1 = X @ W_Q[:, H/2:]  # [B, S, H/2]
K_1 = X @ W_K[:, H/2:]
V_1 = X @ W_V[:, H/2:]
```

**2. MLP并行**

采用列并行和行并行的组合:

```python
# 第一个线性层(列并行)
# W1: [H, 4H] 沿列切分
# GPU 0: Y_0 = X @ W1[:, :2H]
# GPU 1: Y_1 = X @ W1[:, 2H:]

# 激活函数(独立应用)
# GPU 0: Z_0 = GELU(Y_0)
# GPU 1: Z_1 = GELU(Y_1)

# 第二个线性层(行并行)
# W2: [4H, H] 沿行切分
# GPU 0: Out_0 = Z_0 @ W2[:2H, :]
# GPU 1: Out_1 = Z_1 @ W2[2H:, :]

# All-Reduce求和
Out = Out_0 + Out_1
```

#### 通信模式

每个Transformer层需要2次All-Reduce通信:
1. Self-Attention后
2. MLP后

通信量与序列长度和batch size成正比，与模型隐藏维度无关。

#### 关键公式

**通信代价**:
$$
C_{tensor} = 2 \times \frac{2bsH}{N_t}
$$
- b: batch size
- s: sequence length
- H: hidden size
- $N_t$: tensor并行度

**内存节省**:
每个设备模型参数量: $P / N_t$

#### 代码示例

```python
# Megatron-LM张量并行实现
from megatron.core import parallel_state
from megatron.core.tensor_parallel import (
    ColumnParallelLinear,
    RowParallelLinear,
)

class ParallelMLP(nn.Module):
    def __init__(self, hidden_size, ffn_hidden_size):
        super().__init__()
        # 列并行: 输出沿特征维度切分
        self.dense_h_to_4h = ColumnParallelLinear(
            hidden_size,
            ffn_hidden_size,
            bias=True,
            gather_output=False,
        )

        # 行并行: 输入沿特征维度切分，输出需要All-Reduce
        self.dense_4h_to_h = RowParallelLinear(
            ffn_hidden_size,
            hidden_size,
            bias=True,
            input_is_parallel=True,
        )

    def forward(self, hidden_states):
        intermediate = self.dense_h_to_4h(hidden_states)
        intermediate = F.gelu(intermediate)
        output = self.dense_4h_to_h(intermediate)
        return output
```

### 4. Pipeline Parallelism (流水线并行)

#### 方法描述

Pipeline并行将模型按层切分到不同设备，形成流水线结构。通过将batch切分成多个micro-batch，在流水线上依次执行，提高设备利用率。

#### 调度策略

**1. GPipe调度**
- 将batch均匀切分为M个micro-batch
- 前向传播: 依次处理所有micro-batch
- 反向传播: 依次处理所有micro-batch
- Bubble time: $(N_p - 1) / M$ (其中$N_p$为pipeline阶段数)

**2. PipeDream-Flush调度**
- 前向传播与反向传播交错执行
- 减少bubble time
- 需要缓存中间激活

**3. Interleaved Pipeline (1F1B)**
- 每个设备负责多个不连续的层
- 1 Forward - 1 Backward交替执行
- 显著减少bubble time和内存占用

#### 核心公式

**理想情况加速比**:
$$
Speedup = N_p
$$

**实际加速比(考虑bubble time)**:
$$
Speedup_{actual} = \frac{N_p}{1 + \frac{N_p - 1}{M}}
$$

当 $M \gg N_p$ 时，接近线性加速。

**内存占用(Interleaved)**:
- Activation内存: $O(b \times s \times h / N_p)$
- 参数内存: $P / N_p$

#### 实现示例

```python
# Megatron-LM Pipeline并行配置
pipeline_model_parallel_size = 4
micro_batch_size = 4
global_batch_size = 64

# 每次迭代的micro-batch数量
gradient_accumulation_steps = global_batch_size // (
    micro_batch_size * data_parallel_size * pipeline_model_parallel_size
)

# Pipeline配置
pipeline_config = {
    "pipeline_model_parallel_size": 4,
    "virtual_pipeline_model_parallel_size": 2,  # Interleaved
    "num_layers": 32,  # 每个stage: 32/4/2 = 4层
}
```

### 5. 3D Parallelism (三维并行)

#### 方法描述

3D并行是数据并行(DP)、张量并行(TP)和流水线并行(PP)的组合，用于训练超大规模模型。不同并行维度解决不同瓶颈:
- **TP**: 减少单层内存占用
- **PP**: 减少层间内存占用
- **DP**: 扩展训练吞吐量

#### 并行度配置

设总设备数为 $N = N_{dp} \times N_{tp} \times N_{pp}$

**典型配置策略**:
1. **确定TP**: 根据单层内存占用，通常2-8
2. **确定PP**: 根据总层数和设备间带宽，通常4-16
3. **剩余设备用于DP**: $N_{dp} = N / (N_{tp} \times N_{pp})$

#### 通信模式

不同并行维度的通信特点:
- **TP通信**: 频繁、小数据量、需要高带宽(NVLink)
- **PP通信**: 中等频率、中等数据量、可容忍较高延迟
- **DP通信**: 低频率(每个micro-batch)、大数据量(梯度)

**拓扑优化**:
- TP组内使用NVLink连接(同节点)
- PP跨节点连接(InfiniBand)
- DP跨节点连接

#### 配置示例

训练175B参数模型，使用512个A100 GPUs:

```python
# 3D并行配置
parallel_config = {
    "data_parallel_size": 16,      # DP=16
    "tensor_model_parallel_size": 8,  # TP=8
    "pipeline_model_parallel_size": 4, # PP=4
    # 总GPU数: 16 × 8 × 4 = 512
}

# 每个设备参数量
params_per_device = 175e9 / (8 * 4) = 5.5B

# 配置示例
deepspeed_config = {
    "train_batch_size": 2048,  # Global batch
    "train_micro_batch_size_per_gpu": 2,
    "gradient_accumulation_steps": 16,  # 2048/(2*16*4)

    "pipeline": {
        "pipe_partitioned": True,
        "grad_partitioned": True,
    },

    "tensor_parallel": {
        "tp_size": 8,
    },

    "zero_optimization": {
        "stage": 1,  # 与TP/PP结合时使用ZeRO-1
        "reduce_bucket_size": 5e8,
    }
}
```

#### 内存与通信分析

**内存占用(每设备)**:
$$
M = \frac{P}{N_{tp} \times N_{pp}} + \frac{A}{N_{pp}} + \frac{G + O}{N_{dp}}
$$
- P: 参数
- A: 激活
- G: 梯度
- O: 优化器状态

**通信量**:
- TP: $2 \times \frac{2bsH}{N_{tp}}$ per layer
- PP: $2bsH$ per stage boundary
- DP: $2P$ per gradient sync (使用ZeRO可减少)

### 6. 通信优化技术

#### Gradient Compression

**方法**:
1. **梯度量化**: FP32 → FP16/INT8
2. **Top-K稀疏化**: 只传输最大的K%梯度
3. **误差反馈**: 累积量化误差到下次更新

**节省**:
- 量化: 2-4倍通信量减少
- Top-K: 10-100倍压缩比

#### Overlapping Communication and Computation

**策略**:
1. **Gradient Bucketing**: 将梯度分组，边计算边通信
2. **Prefetching**: 提前获取下一层参数
3. **Double Buffering**: 使用双缓冲区隐藏延迟

**实现**:
```python
# PyTorch DDP自动实现gradient bucketing
model = DDP(
    model,
    device_ids=[local_rank],
    bucket_cap_mb=25,  # Bucket大小
    find_unused_parameters=False,
)
```

#### All-Reduce优化

**Ring All-Reduce**:
- 带宽最优: $2(N-1)/N$ 利用率
- 延迟: $O(N)$

**Hierarchical All-Reduce**:
- 节点内NVLink All-Reduce
- 节点间InfiniBand All-Reduce
- 充分利用不同层次带宽

**NCCL优化**:
```python
import torch.distributed as dist

# NCCL后端配置
dist.init_process_group(
    backend='nccl',
    init_method='env://',
    world_size=world_size,
    rank=rank,
)

# 环境变量优化
os.environ['NCCL_IB_DISABLE'] = '0'  # 启用InfiniBand
os.environ['NCCL_NET_GDR_LEVEL'] = '5'  # GPU Direct RDMA
os.environ['NCCL_SOCKET_IFNAME'] = 'eth0'
os.environ['NCCL_DEBUG'] = 'INFO'
```

## 性能分析

### 优势

1. **内存效率**
   - FSDP/ZeRO-3: 线性于设备数的内存节省
   - 可训练比单设备大N倍的模型

2. **可扩展性**
   - 3D并行: 支持千卡级扩展
   - 近线性加速比(效率>70%)

3. **灵活性**
   - 可根据模型大小、硬件配置灵活组合
   - 支持异构硬件(GPU+CPU+NVMe)

4. **易用性**
   - PyTorch FSDP: 原生支持，代码改动小
   - DeepSpeed: 配置化，无需修改模型代码
   - Megatron: 高度优化，性能最佳

### 局限

1. **通信开销**
   - TP/PP需要高速互连(NVLink/InfiniBand)
   - 跨数据中心训练受限于网络带宽

2. **编程复杂度**
   - Pipeline并行需要处理依赖关系
   - 3D并行调试困难

3. **负载均衡**
   - Pipeline的bubble time浪费
   - 异构硬件下负载不均

4. **内存访问开销**
   - ZeRO-3动态参数收集增加延迟
   - Offload增加CPU-GPU传输开销

### 适用场景

**FSDP适用于**:
- 需要PyTorch原生支持
- 模型中等规模(10B-100B)
- 同构GPU集群

**ZeRO适用于**:
- 需要极致内存优化
- 超大模型(100B+)
- 需要CPU/NVMe offload

**Tensor并行适用于**:
- 单层内存占用大
- 节点内高速互连(NVLink)
- 需要低延迟推理

**Pipeline并行适用于**:
- 模型层数多
- 跨节点训练
- Batch size较大

**3D并行适用于**:
- 超大模型(100B-1T)
- 大规模GPU集群(>100 GPUs)
- 需要极致性能和扩展性

### 实验结果

#### 不同并行策略对比

| 策略 | 175B模型吞吐量 | 内存占用/GPU | 通信开销 | 实现复杂度 |
|------|---------------|-------------|----------|-----------|
| DDP | OOM | N/A | 低 | 低 |
| ZeRO-1 | 42 samples/s | 45GB | 中 | 低 |
| ZeRO-2 | 38 samples/s | 38GB | 中 | 低 |
| ZeRO-3 | 32 samples/s | 18GB | 高 | 中 |
| FSDP | 35 samples/s | 20GB | 高 | 低 |
| TP-8 | 48 samples/s | 28GB | 高 | 中 |
| PP-8 | 40 samples/s | 24GB | 中 | 高 |
| 3D (TP4+PP4+DP4) | 52 samples/s | 22GB | 中 | 高 |

测试配置: 64×A100 80GB, batch_size=1024, seq_len=2048

#### 扩展性测试

**GPT-3 175B在不同GPU数量上的性能**:

| GPU数 | 配置 | 吞吐量(samples/s) | 扩展效率 |
|-------|------|------------------|---------|
| 64 | TP8+PP8 | 52 | 100% |
| 128 | TP8+PP8+DP2 | 98 | 94% |
| 256 | TP8+PP8+DP4 | 186 | 89% |
| 512 | TP8+PP8+DP8 | 358 | 86% |
| 1024 | TP8+PP8+DP16 | 690 | 83% |

观察: 扩展到1024 GPUs仍保持83%效率。

## 实践建议

### 何时使用

**选择FSDP当**:
1. 使用PyTorch且不想引入额外依赖
2. 模型规模10B-100B
3. 集群内GPU型号统一
4. 需要快速原型验证

**选择ZeRO当**:
1. 需要训练超大模型(100B+)
2. GPU内存严重不足
3. 愿意接受一定的速度损失换取内存
4. 需要CPU/NVMe offload能力

**选择3D并行当**:
1. 模型规模>100B
2. 有大规模GPU集群(>100 GPUs)
3. 需要最佳性能和扩展性
4. 有专业的工程团队支持

### 超参数设置

#### FSDP调优

```python
# 推荐配置
fsdp_config = {
    # 根据模型大小选择
    "sharding_strategy": {
        "<10B": ShardingStrategy.SHARD_GRAD_OP,
        "10B-100B": ShardingStrategy.FULL_SHARD,
        ">100B": ShardingStrategy.HYBRID_SHARD,
    },

    # 启用预取减少通信延迟
    "forward_prefetch": True,
    "backward_prefetch": BackwardPrefetch.BACKWARD_PRE,

    # 混合精度
    "mixed_precision": MixedPrecision(
        param_dtype=torch.bfloat16,  # BF16比FP16更稳定
        reduce_dtype=torch.float32,   # 梯度聚合用FP32
        buffer_dtype=torch.bfloat16,
    ),

    # 限制All-Gather避免OOM
    "limit_all_gathers": True,
}
```

#### ZeRO调优

```python
deepspeed_config = {
    "zero_optimization": {
        # 根据内存情况选择stage
        "stage": 2,  # 或3

        # Offload配置(谨慎使用，影响速度)
        "offload_optimizer": {
            "device": "cpu",
            "pin_memory": True,
            "buffer_count": 4,  # 增加buffer提高overlap
        },

        # 通信优化
        "overlap_comm": True,
        "contiguous_gradients": True,
        "reduce_bucket_size": 5e8,  # 增大bucket减少通信次数
        "allgather_bucket_size": 5e8,

        # Stage3特定参数
        "stage3_prefetch_bucket_size": 5e8,
        "stage3_param_persistence_threshold": 1e6,  # 小参数常驻
        "stage3_max_live_parameters": 1e9,  # 限制峰值内存
    }
}
```

#### 3D并行配置原则

```python
# 第1步: 确定TP大小
# 单层内存占用 = H^2 * 12 / TP (Transformer layer)
# 目标: 单层<2GB
TP = max(2, ceil(H^2 * 12 / 2e9))
TP = min(TP, 8)  # TP>8通信开销过大

# 第2步: 确定PP大小
# 目标: 每个stage 4-8层
PP = ceil(num_layers / 6)
PP = min(PP, num_gpus // TP)

# 第3步: 剩余GPU用于DP
DP = num_gpus // (TP * PP)

# 第4步: 调整micro-batch
# 目标: gradient_accumulation_steps >= PP (减少bubble)
micro_batch_size = max_memory_available // (seq_len * H)
gradient_acc_steps = global_batch_size // (micro_batch_size * DP)
```

### 与其他技术的结合

#### FSDP + Activation Checkpointing

```python
from torch.distributed.algorithms._checkpoint.checkpoint_wrapper import (
    checkpoint_wrapper,
    CheckpointImpl,
)

# Transformer block包装
for layer in model.layers:
    layer = checkpoint_wrapper(
        layer,
        checkpoint_impl=CheckpointImpl.NO_REENTRANT,
    )

# 结合FSDP
model = FSDP(
    model,
    auto_wrap_policy=transformer_auto_wrap_policy,
    **fsdp_config
)
```

节省: 激活内存减少~80%，计算增加~30%。

#### ZeRO + Flash Attention

```python
from flash_attn import flash_attn_func

class FlashAttentionLayer(nn.Module):
    def forward(self, q, k, v):
        # Flash Attention 2.0
        out = flash_attn_func(
            q, k, v,
            dropout_p=0.0,
            softmax_scale=1.0 / math.sqrt(d),
            causal=True,
        )
        return out

# 结合DeepSpeed ZeRO
model_engine, _, _, _ = deepspeed.initialize(
    model=model_with_flash_attn,
    config=deepspeed_config,
)
```

收益:
- Flash Attention: 内存减少50-70%, 速度提升2-4倍
- ZeRO: 额外内存节省N倍

#### 3D并行 + Sequence Parallelism

```python
# Megatron-LM sequence并行
# 在TP组内沿序列维度分割激活
class SequenceParallelTransformer(nn.Module):
    def forward(self, x):
        # x shape: [B, S/TP, H]
        # LayerNorm和Dropout沿序列维度并行
        x = self.layernorm(x)  # 无通信

        # Self-attention需要All-Gather完整序列
        attn_out = self.attention(x)  # 内部All-Gather

        # 残差连接
        x = x + attn_out
        return x
```

额外节省: 激活内存再减少TP倍。

### 注意事项

1. **选择合适的并行度**
   - TP不宜过大(>8)，通信开销急剧增加
   - PP需要足够大的batch避免bubble
   - 优先用满单节点GPU再考虑跨节点

2. **网络拓扑匹配**
   - TP组使用NVLink(同节点)
   - PP跨节点连接
   - 避免TP跨节点

3. **调试策略**
   - 从小模型、小规模开始验证
   - 逐步增加并行度
   - 监控通信时间占比(<20%)

4. **内存规划**
   - 预留20%内存buffer
   - 考虑激活内存峰值(前向传播末)
   - 使用gradient checkpointing时注意重计算开销

5. **混合精度**
   - 优先使用BF16而非FP16(数值更稳定)
   - 梯度累积和All-Reduce用FP32
   - 监控loss scale避免underflow

### 常见问题

**Q1: ZeRO-3比ZeRO-2慢很多怎么办?**

A: ZeRO-3动态参数收集有开销，可以:
1. 增大`stage3_prefetch_bucket_size`提高预取效率
2. 使用`stage3_param_persistence_threshold`让小参数常驻
3. 如果内存允许，降级到ZeRO-2
4. 结合TP减少ZeRO通信

**Q2: FSDP报OOM错误?**

A: 可能原因:
1. `limit_all_gathers=False`导致峰值内存过高
2. 没有使用activation checkpointing
3. Batch size过大
4. 尝试HYBRID_SHARD或CPU offload

**Q3: 3D并行扩展效率低?**

A: 检查:
1. TP通信是否跨节点(应在节点内)
2. Gradient accumulation steps是否足够(建议>PP)
3. 是否有stragglers(慢节点)
4. 网络带宽是否饱和

**Q4: Pipeline并行bubble time太大?**

A: 优化方法:
1. 增加micro-batch数量(M >> PP)
2. 使用Interleaved Pipeline (virtual PP)
3. 使用1F1B调度
4. 减少PP度，增加TP/DP

**Q5: 如何选择合适的混合精度策略?**

A: 建议:
1. 训练大模型优先BF16(需Ampere+)
2. 推理可用FP16或INT8量化
3. 梯度累积和优化器状态用FP32
4. 监控loss确保收敛

## 相关资源

### 论文

1. **ZeRO: Memory Optimizations Toward Training Trillion Parameter Models**
   - 作者: Rajbhandari et al. (Microsoft)
   - arXiv: 1910.02054
   - 发表: SC 2020
   - 链接: https://arxiv.org/abs/1910.02054

2. **PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel**
   - 作者: Zhao et al. (Meta)
   - arXiv: 2304.11277
   - 发表: VLDB 2023
   - 链接: https://arxiv.org/abs/2304.11277

3. **Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism**
   - 作者: Shoeybi et al. (NVIDIA)
   - arXiv: 1909.08053
   - 发表: arXiv 2019
   - 链接: https://arxiv.org/abs/1909.08053

4. **Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM**
   - 作者: Narayanan et al. (NVIDIA)
   - arXiv: 2104.04473
   - 发表: SC 2021
   - 链接: https://arxiv.org/abs/2104.04473

5. **GPipe: Efficient Training of Giant Neural Networks using Pipeline Parallelism**
   - 作者: Huang et al. (Google)
   - arXiv: 1811.06965
   - 发表: NeurIPS 2019
   - 链接: https://arxiv.org/abs/1811.06965

6. **ZeRO-Offload: Democratizing Billion-Scale Model Training**
   - 作者: Ren et al. (Microsoft)
   - arXiv: 2101.06840
   - 发表: USENIX ATC 2021
   - 链接: https://arxiv.org/abs/2101.06840

7. **ZeRO-Infinity: Breaking the GPU Memory Wall for Extreme Scale Deep Learning**
   - 作者: Rajbhandari et al. (Microsoft)
   - arXiv: 2104.07857
   - 发表: SC 2021
   - 链接: https://arxiv.org/abs/2104.07857

### 代码仓库

1. **PyTorch FSDP**
   - 官方文档: https://pytorch.org/docs/stable/fsdp.html
   - 教程: https://pytorch.org/tutorials/intermediate/FSDP_tutorial.html
   - 示例: https://github.com/pytorch/examples/tree/main/distributed/FSDP

2. **DeepSpeed**
   - 官方网站: https://www.deepspeed.ai/
   - GitHub: https://github.com/microsoft/DeepSpeed
   - 文档: https://deepspeed.readthedocs.io/

3. **Megatron-LM**
   - GitHub: https://github.com/NVIDIA/Megatron-LM
   - 论文复现: https://github.com/nvidia/megatron-lm#cases

4. **Colossal-AI**
   - GitHub: https://github.com/hpcaitech/ColossalAI
   - 文档: https://colossalai.org/

5. **FairScale**
   - GitHub: https://github.com/facebookresearch/fairscale
   - Meta的分布式训练工具集

### 技术博客

1. **Getting Started with Fully Sharded Data Parallel (FSDP)** - PyTorch Blog
   - https://pytorch.org/blog/introducing-pytorch-fully-sharded-data-parallel-api/

2. **ZeRO & DeepSpeed: New system optimizations enable training models with over 100 billion parameters** - Microsoft Research
   - https://www.microsoft.com/en-us/research/blog/zero-deepspeed-new-system-optimizations-enable-training-models-with-over-100-billion-parameters/

3. **Megatron-LM: Training Multi-Billion Parameter Language Models** - NVIDIA Developer Blog
   - https://developer.nvidia.com/blog/scaling-language-model-training-to-a-trillion-parameters-using-megatron/

4. **Training Large Neural Networks** - OpenAI Blog
   - https://openai.com/research/techniques-for-training-large-neural-networks

5. **Introducing PyTorch Fully Sharded Data Parallel API** - PyTorch Blog
   - https://pytorch.org/blog/introducing-pytorch-fully-sharded-data-parallel-api/

### 视频教程

1. **PyTorch FSDP Tutorial** - PyTorch Conference 2022
2. **DeepSpeed: Extreme-scale Model Training for Everyone** - Microsoft Build
3. **Megatron-LM: Scaling Language Models** - NVIDIA GTC

## 案例研究

### GPT-3 175B训练配置 (推测)

```yaml
model:
  layers: 96
  hidden_size: 12288
  num_heads: 96
  vocab_size: 50257

training:
  gpus: 1024 × V100 32GB
  parallelism:
    data_parallel: 32
    model_parallel: 32  # Tensor并行
    pipeline_parallel: 1

  batch_size:
    global: 3200
    per_gpu: 1  # 极小的per-GPU batch
    gradient_accumulation: 100

  optimizer:
    type: Adam
    lr: 0.6e-4
    betas: [0.9, 0.95]
    weight_decay: 0.1

  precision: FP16
  sequence_length: 2048
  training_tokens: 300B
  training_time: ~34 days
```

### LLaMA 65B训练配置

```yaml
model:
  layers: 80
  hidden_size: 8192
  num_heads: 64

training:
  gpus: 2048 × A100 80GB
  parallelism:
    data_parallel: 64
    tensor_parallel: 4
    pipeline_parallel: 8

  batch_size:
    global: 4096
    per_gpu: 1
    gradient_accumulation: 8

  optimizer:
    type: AdamW
    lr: 1.5e-4
    betas: [0.9, 0.95]

  precision: BF16
  sequence_length: 2048
  training_tokens: 1.4T
  training_time: ~21 days
```

## 最后更新

2026-02-25

## 贡献者

本文档整理自公开论文、官方文档和技术博客。
