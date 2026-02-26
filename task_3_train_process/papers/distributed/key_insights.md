# Key Insights from Distributed Training Research

## Executive Summary

This document summarizes the most important findings and practical insights from major distributed training papers. It serves as a quick reference for choosing and configuring distributed training strategies.

## 1. Memory Optimization Hierarchy

### ZeRO Progressive Stages

**ZeRO-1: Optimizer State Partitioning**
- Memory reduction: 4x (for Adam optimizer)
- Speed impact: Minimal (<5% overhead)
- When to use: Default choice for most training scenarios

**ZeRO-2: + Gradient Partitioning**
- Memory reduction: 8x
- Speed impact: ~10-15% overhead
- When to use: When model still doesn't fit with ZeRO-1

**ZeRO-3: + Parameter Partitioning**
- Memory reduction: Linear with number of GPUs (Nd)
- Speed impact: ~20-30% overhead
- When to use: Extremely large models (>100B parameters)

**Key Insight**: Start with ZeRO-2 for best balance of memory and speed. Only use ZeRO-3 when absolutely necessary.

### FSDP vs ZeRO

| Aspect | FSDP | ZeRO |
|--------|------|------|
| Integration | Native PyTorch | Requires DeepSpeed |
| Ease of use | Simple API | Config-based |
| Performance | Comparable | Slightly better at scale |
| Features | Basic | Advanced (offload, etc.) |
| Maturity | Newer | Battle-tested |

**Key Insight**: Use FSDP for PyTorch-native simplicity, ZeRO for maximum optimization and large-scale training.

## 2. Parallelism Strategy Selection

### Decision Tree

```
Model Parameters > 100B?
├─ Yes → 3D Parallelism (DP + TP + PP)
│   ├─ TP degree: 4-8 (within node)
│   ├─ PP degree: 4-16 (across nodes)
│   └─ DP degree: Remaining GPUs
│
└─ No → Model fits in single GPU with ZeRO-2?
    ├─ Yes → Data Parallel + ZeRO-1/2
    │   └─ Fastest training, simplest setup
    │
    └─ No → Two options:
        ├─ TP (2-8) + DP → For models 10B-100B
        └─ FSDP/ZeRO-3 → For memory-constrained scenarios
```

### Tensor Parallelism (TP)

**When to use**:
- Single layer doesn't fit in GPU memory
- Have fast interconnect (NVLink) within nodes
- Model size 10B-100B parameters

**Optimal TP degree**:
- 2-4 for 10B-30B models
- 4-8 for 30B-100B models
- Avoid >8 (communication overhead dominates)

**Key Insight**: TP requires high-bandwidth interconnect. Only use within a single node with NVLink.

### Pipeline Parallelism (PP)

**When to use**:
- Model has many layers
- Training across multiple nodes
- Large batch size available

**Optimal configuration**:
- Micro-batch count M >> PP degree (ideally M ≥ 4×PP)
- Use interleaved pipeline (virtual PP) to reduce bubbles
- 4-8 layers per pipeline stage

**Key Insight**: PP efficiency depends on batch size. Bubble time = (PP-1)/M, so larger batches are crucial.

### 3D Parallelism

**Formula for configuration**:
```python
# Step 1: Determine TP
TP = min(8, ceil(hidden_size^2 * 12 / 2e9))

# Step 2: Determine PP
PP = ceil(num_layers / 6)  # Target 4-8 layers per stage

# Step 3: DP fills remaining
DP = total_gpus / (TP * PP)

# Step 4: Validate
gradient_acc_steps >= PP  # Critical for efficiency
```

**Key Insight**: TP and PP primarily save memory; DP primarily increases throughput.

## 3. Communication Optimization

### Bandwidth Hierarchy

Understanding hardware bandwidth is critical:

1. **GPU-GPU (NVLink)**: 300-600 GB/s
   - Use for: Tensor Parallelism
   - Location: Within single node

2. **Node-Node (InfiniBand)**: 100-200 Gb/s (12.5-25 GB/s)
   - Use for: Pipeline Parallelism, Data Parallelism
   - Location: Across nodes

3. **CPU-GPU (PCIe)**: 16-32 GB/s
   - Use for: Offloading (last resort)
   - Impact: Significant latency

**Key Insight**: Match parallelism strategy to hardware topology. TP within nodes, PP/DP across nodes.

### Overlap Strategies

**Critical optimizations**:
1. **Gradient bucketing**: Enables communication-computation overlap in DDP
2. **Prefetching**: Fetch parameters for layer N+1 while computing layer N
3. **Double buffering**: Use separate buffers for compute and communication

**Implementation checklist**:
```python
# FSDP
fsdp_config = {
    "forward_prefetch": True,  # ✓ Essential
    "backward_prefetch": BackwardPrefetch.BACKWARD_PRE,  # ✓ Essential
    "limit_all_gathers": True,  # ✓ Prevents OOM
}

# DeepSpeed
deepspeed_config = {
    "zero_optimization": {
        "overlap_comm": True,  # ✓ Essential
        "contiguous_gradients": True,  # ✓ Reduces fragmentation
    }
}
```

**Key Insight**: Communication overlap can reduce effective communication time by 50-70%.

## 4. Memory-Compute Tradeoffs

### Activation Checkpointing

**Memory savings**: 60-80% reduction in activation memory
**Compute cost**: 30-50% increase in training time
**Sweet spot**: Checkpoint every 2-4 Transformer layers

```python
# Recommended configuration
checkpoint_every_n_layers = min(4, num_layers // 8)
```

**Key Insight**: Always use activation checkpointing for models >10B. Memory savings far outweigh compute cost.

### Mixed Precision

**BF16 vs FP16**:
- **BF16**: More stable, no loss scaling needed, requires Ampere+ GPUs
- **FP16**: Faster on older GPUs, needs careful loss scaling

**Best practice**:
```python
mixed_precision = {
    "param_dtype": torch.bfloat16,    # Model weights
    "reduce_dtype": torch.float32,    # Gradient accumulation
    "buffer_dtype": torch.bfloat16,   # Buffers
}
```

**Key Insight**: Use BF16 for training large models (more stable). Reserve FP16 for inference or older hardware.

## 5. Scaling Laws and Efficiency

### Expected Scaling Efficiency

| Configuration | GPUs | Expected Efficiency | Bottleneck |
|---------------|------|---------------------|------------|
| DP only | 8-64 | 90-95% | Gradient sync |
| DP + ZeRO-2 | 64-256 | 85-90% | Gradient reduce-scatter |
| TP8 + PP4 + DP8 | 256-1024 | 70-85% | Inter-node communication |
| TP8 + PP16 + DP32 | 1024+ | 60-75% | Pipeline bubbles |

**Key Insight**: Expect 10-15% efficiency loss per additional parallelism dimension.

### Batch Size Scaling

**Linear scaling rule**: When doubling data parallel degree, double both:
1. Global batch size
2. Learning rate

**Practical limits**:
- Batch size per GPU: 1-4 samples (large models)
- Global batch size: 1000-4000 samples (most LLMs)
- Gradient accumulation: 4-32 steps

**Key Insight**: Small per-GPU batches (1-2) are normal for large models. Use gradient accumulation to maintain large effective batch.

## 6. Common Pitfalls and Solutions

### Pitfall 1: TP Across Nodes

**Problem**: TP requires frequent small communications (All-Reduce per layer)
**Impact**: 5-10x slowdown when using cross-node TP
**Solution**: Always confine TP to single node with NVLink

### Pitfall 2: Insufficient Micro-batches for PP

**Problem**: PP with M=PP has 50% bubble time
**Impact**: 50% GPU idleness
**Solution**: Ensure M ≥ 4×PP (e.g., PP=8 needs M≥32)

### Pitfall 3: ZeRO-3 Without Prefetching

**Problem**: ZeRO-3 parameter fetching adds 30% overhead without prefetching
**Impact**: Much slower than ZeRO-2 despite similar memory usage
**Solution**: Always enable `stage3_prefetch_bucket_size` and tune `stage3_max_live_parameters`

### Pitfall 4: Not Monitoring Communication Time

**Problem**: Communication overhead grows unnoticed
**Impact**: Poor scaling efficiency
**Solution**: Monitor communication-to-compute ratio
```python
# Target: <20% communication time
comm_time / (comm_time + compute_time) < 0.2
```

### Pitfall 5: Suboptimal Bucket Sizes

**Problem**: Default bucket sizes (25MB) may not be optimal
**Impact**: 10-20% performance loss
**Solution**: Tune based on model size
```python
# Recommended bucket sizes
if model_params > 10B:
    reduce_bucket_size = 500e6  # 500MB
else:
    reduce_bucket_size = 25e6   # 25MB (default)
```

## 7. Quick Reference: Hyperparameter Ranges

### FSDP Configuration

```python
# Conservative (stable, lower performance)
conservative_config = {
    "sharding_strategy": ShardingStrategy.SHARD_GRAD_OP,
    "limit_all_gathers": True,
    "forward_prefetch": False,
}

# Aggressive (maximum performance)
aggressive_config = {
    "sharding_strategy": ShardingStrategy.FULL_SHARD,
    "limit_all_gathers": True,
    "forward_prefetch": True,
    "backward_prefetch": BackwardPrefetch.BACKWARD_PRE,
}

# Balanced (recommended)
balanced_config = {
    "sharding_strategy": ShardingStrategy.HYBRID_SHARD,
    "limit_all_gathers": True,
    "forward_prefetch": True,
    "backward_prefetch": BackwardPrefetch.BACKWARD_POST,
}
```

### DeepSpeed ZeRO Configuration

```python
# Memory-optimized (for largest models)
memory_config = {
    "stage": 3,
    "offload_optimizer": {"device": "cpu"},
    "offload_param": {"device": "cpu"},
    "stage3_max_live_parameters": 1e9,
    "stage3_max_reuse_distance": 1e9,
}

# Speed-optimized (for faster training)
speed_config = {
    "stage": 2,
    "offload_optimizer": None,
    "overlap_comm": True,
    "contiguous_gradients": True,
    "reduce_bucket_size": 500e6,
}
```

### 3D Parallelism Guidelines

| Model Size | TP | PP | DP | Notes |
|------------|----|----|----|----|
| 10-30B | 2-4 | 1 | Rest | TP sufficient |
| 30-70B | 4-8 | 2-4 | Rest | Add light PP |
| 70-175B | 8 | 4-8 | Rest | Full 3D |
| 175B-500B | 8 | 8-16 | Rest | Heavy PP |
| 500B+ | 8 | 16-32 | Rest | Extreme PP |

## 8. Practical Recipes

### Recipe 1: LLaMA 65B on 64 A100s

```python
config = {
    "parallelism": {
        "tensor_parallel": 8,
        "pipeline_parallel": 4,
        "data_parallel": 2,  # 64 = 8*4*2
    },
    "batch_size": {
        "global": 1024,
        "micro": 2,
        "gradient_accumulation": 64,  # 1024/(2*2*4)
    },
    "precision": "bf16",
    "activation_checkpointing": True,
}
```

### Recipe 2: GPT-3 175B on 256 A100s

```python
config = {
    "parallelism": {
        "tensor_parallel": 8,
        "pipeline_parallel": 8,
        "data_parallel": 4,  # 256 = 8*8*4
    },
    "batch_size": {
        "global": 2048,
        "micro": 2,
        "gradient_accumulation": 32,  # 2048/(2*4*8)
    },
    "precision": "bf16",
    "activation_checkpointing": True,
    "flash_attention": True,
}
```

### Recipe 3: BLOOM 176B on 384 A100s

```python
config = {
    "parallelism": {
        "tensor_parallel": 4,
        "pipeline_parallel": 12,
        "data_parallel": 8,  # 384 = 4*12*8
    },
    "batch_size": {
        "global": 2048,
        "micro": 2,
        "gradient_accumulation": 16,  # 2048/(2*8*8)
    },
    "precision": "bf16",
    "activation_checkpointing": True,
}
```

## 9. Monitoring and Debugging

### Key Metrics to Track

1. **GPU Utilization**: Should be >80%
   - Low utilization → Communication bottleneck or pipeline bubbles

2. **Memory Usage**: Track peak and average
   - Sudden spikes → OOM risk
   - Low usage → Over-sharding

3. **Communication Time**: Should be <20% of iteration time
   - High ratio → Reduce parallelism or increase computation

4. **Throughput**: Samples/second or tokens/second
   - Should scale linearly with DP degree

5. **Loss and Gradient Norms**: Verify training stability
   - Diverging loss → Learning rate too high or numerical issues

### Debugging Commands

```bash
# Monitor GPU utilization
nvidia-smi dmon -s pucvmet -d 1

# Profile communication with NCCL
export NCCL_DEBUG=INFO
export NCCL_DEBUG_SUBSYS=ALL

# Profile with PyTorch profiler
python -m torch.distributed.run --nproc_per_node=8 \
    train.py --profile

# Check for stragglers
watch -n 1 'nvidia-smi --query-gpu=index,utilization.gpu --format=csv'
```

## 10. Future Trends

### Emerging Techniques (2024-2026)

1. **Automatic Parallelization**: Tools like Alpa automatically find optimal strategies
2. **Heterogeneous Training**: CPU+GPU+TPU in single training job
3. **Communication Compression**: INT4/INT8 gradient quantization becoming standard
4. **Disaggregated Architectures**: Separate compute and memory resources
5. **Sequence Parallelism**: Further reduce activation memory in TP groups

### What's Coming Next

- **FP8 Training**: Next-gen precision format (already in H100)
- **In-Network Computing**: SmartNICs for gradient aggregation
- **Better Pipeline Scheduling**: Eliminating bubbles completely
- **Cross-Cloud Training**: Training across multiple cloud providers

## Summary: Top 10 Takeaways

1. Start with ZeRO-2 for best memory-speed balance
2. Use BF16 for training stability
3. Always enable activation checkpointing for models >10B
4. Confine TP to single node with NVLink
5. Ensure micro-batch count ≥ 4×PP degree
6. Enable communication-computation overlap
7. Monitor communication time (target <20%)
8. Use 3D parallelism for models >100B
9. Tune bucket sizes for your model
10. Profile before optimizing - measure, don't guess

---

Last updated: 2026-02-25

**Note**: This document synthesizes insights from 10+ major papers and production deployments. Specific numbers may vary based on hardware and model architecture.
