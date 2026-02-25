# Distributed Training Research - Quick Navigation Index

## Navigation Guide

This index helps you quickly find the information you need from the distributed training research collection.

## Document Overview

### Main Documents

| Document | Purpose | Size | Best For |
|----------|---------|------|----------|
| [distributed_training.md](../../techniques/distributed_training.md) | Complete technical reference | 26 KB | In-depth learning |
| [key_insights.md](key_insights.md) | Practical insights | 13 KB | Quick decisions |
| [paper_list.md](paper_list.md) | Paper references | 6 KB | Finding papers |
| [README.md](README.md) | Overview | 2 KB | Getting started |
| [COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md) | Task summary | 7 KB | Understanding scope |

## Quick Lookup by Topic

### Memory Optimization

**Want to reduce memory usage?**
- ZeRO stages comparison: [distributed_training.md - Section 2](../../techniques/distributed_training.md#2-zero-zero-redundancy-optimizer)
- FSDP strategies: [distributed_training.md - Section 1](../../techniques/distributed_training.md#1-fsdp-fully-sharded-data-parallel)
- Decision tree: [key_insights.md - Section 1](key_insights.md#1-memory-optimization-hierarchy)

**Papers:**
- ZeRO: arXiv:1910.02054
- FSDP: arXiv:2304.11277
- ZeRO-Offload: arXiv:2101.06840

### Model Parallelism

**Want to split your model across GPUs?**
- Tensor parallelism: [distributed_training.md - Section 3](../../techniques/distributed_training.md#3-tensor-parallelism-张量并行)
- Pipeline parallelism: [distributed_training.md - Section 4](../../techniques/distributed_training.md#4-pipeline-parallelism-流水线并行)
- 3D parallelism: [distributed_training.md - Section 5](../../techniques/distributed_training.md#5-3d-parallelism-三维并行)

**Papers:**
- Megatron-LM: arXiv:1909.08053
- GPipe: arXiv:1811.06965
- 3D Parallelism: arXiv:2104.04473

### Choosing a Strategy

**Not sure which approach to use?**
- Decision tree: [key_insights.md - Section 2](key_insights.md#2-parallelism-strategy-selection)
- Strategy comparison: [distributed_training.md - Performance Analysis](../../techniques/distributed_training.md#性能分析)
- Use cases: [distributed_training.md - Section "适用场景"](../../techniques/distributed_training.md#适用场景)

### Configuration

**Need configuration examples?**
- FSDP configs: [key_insights.md - Section 7](key_insights.md#7-quick-reference-hyperparameter-ranges)
- ZeRO configs: [distributed_training.md - ZeRO Implementation](../../techniques/distributed_training.md#实现示例)
- 3D parallelism: [key_insights.md - Section 8](key_insights.md#8-practical-recipes)

### Troubleshooting

**Having issues?**
- Common pitfalls: [key_insights.md - Section 6](key_insights.md#6-common-pitfalls-and-solutions)
- Debugging: [key_insights.md - Section 9](key_insights.md#9-monitoring-and-debugging)
- Performance issues: [distributed_training.md - 注意事项](../../techniques/distributed_training.md#注意事项)

## Quick Reference by Model Size

### Small Models (1B-10B)
**Recommendation:** Data Parallel + ZeRO-1
- Config: [key_insights.md - Recipe section](key_insights.md#recipe-1-llama-65b-on-64-a100s)
- Why: Simple, fast, efficient
- Papers: ZeRO (1910.02054)

### Medium Models (10B-100B)
**Recommendation:** Tensor Parallel + Data Parallel
- Config: [distributed_training.md - 3D配置示例](../../techniques/distributed_training.md#配置示例)
- Why: Balance memory and speed
- Papers: Megatron-LM (1909.08053), FSDP (2304.11277)

### Large Models (100B-500B)
**Recommendation:** 3D Parallelism (TP + PP + DP)
- Config: [key_insights.md - Recipe 2](key_insights.md#recipe-2-gpt-3-175b-on-256-a100s)
- Why: Maximum scalability
- Papers: 3D Parallelism (2104.04473)

### Extremely Large Models (>500B)
**Recommendation:** 3D Parallelism + ZeRO-3
- Config: [distributed_training.md - ZeRO-3配置](../../techniques/distributed_training.md#zero调优)
- Why: Extreme memory optimization
- Papers: ZeRO-Infinity (2104.07857)

## Quick Reference by Hardware

### Single Node (8 GPUs with NVLink)
**Recommendation:** Tensor Parallel or FSDP
- Best: TP=8 for models that fit
- Alternative: FSDP with FULL_SHARD
- See: [key_insights.md - TP section](key_insights.md#tensor-parallelism-tp)

### Multiple Nodes (InfiniBand)
**Recommendation:** Data Parallel or Pipeline Parallel
- Best: DP with ZeRO-2 for efficiency
- Alternative: PP=4-8 for very large models
- See: [key_insights.md - PP section](key_insights.md#pipeline-parallelism-pp)

### Limited Memory
**Recommendation:** ZeRO-3 or ZeRO-Offload
- Best: ZeRO-3 for GPU scaling
- Alternative: ZeRO-Offload for CPU memory
- See: [distributed_training.md - ZeRO-Offload](../../techniques/distributed_training.md#zero-offload和zero-infinity)

### Mixed Hardware
**Recommendation:** Heterogeneous strategies
- Consider: Colossal-AI or custom setup
- See: [paper_list.md - Colossal-AI](paper_list.md#9-colossal-ai-a-unified-deep-learning-system-for-large-scale-parallel-training)

## Quick Reference by Goal

### Maximize Speed
- Strategy: DP + ZeRO-1
- Location: [key_insights.md - Speed config](key_insights.md#speed-optimized-for-faster-training)

### Maximize Memory Efficiency
- Strategy: ZeRO-3 + Activation Checkpointing
- Location: [key_insights.md - Memory config](key_insights.md#memory-optimized-for-largest-models)

### Balance Speed and Memory
- Strategy: ZeRO-2 + TP(2-4)
- Location: [key_insights.md - Balanced config](key_insights.md#balanced-recommended)

### Scale to Many GPUs
- Strategy: 3D Parallelism
- Location: [distributed_training.md - 3D Parallelism](../../techniques/distributed_training.md#5-3d-parallelism-三维并行)

## Formulas Quick Reference

### Memory Calculation
```
DDP: 16Φ bytes per GPU
ZeRO-1: 4Φ + 8Φ/N per GPU
ZeRO-2: 2Φ + 10Φ/N per GPU
ZeRO-3: 12Φ/N per GPU
```
Location: [distributed_training.md - 核心公式](../../techniques/distributed_training.md#核心公式)

### Communication Cost
```
Tensor Parallelism: 2×(2bsH)/TP per layer
Pipeline Parallelism: 2bsH per stage
Data Parallelism: 2P per sync
```
Location: [distributed_training.md - 通信模式](../../techniques/distributed_training.md#通信模式)

### Bubble Time (Pipeline)
```
Bubble = (PP - 1) / M
Efficiency = 1 / (1 + Bubble)
```
Location: [distributed_training.md - 核心公式-1](../../techniques/distributed_training.md#核心公式-1)

## Code Examples

### FSDP Setup
Location: [distributed_training.md - 关键配置参数](../../techniques/distributed_training.md#关键配置参数)

### DeepSpeed ZeRO Setup
Location: [distributed_training.md - 实现示例](../../techniques/distributed_training.md#实现示例)

### Megatron-LM TP Setup
Location: [distributed_training.md - 代码示例](../../techniques/distributed_training.md#代码示例)

### 3D Parallelism Setup
Location: [distributed_training.md - 配置示例](../../techniques/distributed_training.md#配置示例)

## Paper References

### Must-Read Papers (Priority Order)
1. **ZeRO** - Foundation for memory optimization
   - Paper: [paper_list.md #1](paper_list.md#1-zero-memory-optimizations-toward-training-trillion-parameter-models)
   - Download: `wget https://arxiv.org/pdf/1910.02054.pdf`

2. **Megatron-LM** - Tensor parallelism standard
   - Paper: [paper_list.md #3](paper_list.md#3-megatron-lm-training-multi-billion-parameter-language-models-using-model-parallelism)
   - Download: `wget https://arxiv.org/pdf/1909.08053.pdf`

3. **3D Parallelism** - Combining strategies
   - Paper: [paper_list.md #4](paper_list.md#4-efficient-large-scale-language-model-training-on-gpu-clusters-using-megatron-lm)
   - Download: `wget https://arxiv.org/pdf/2104.04473.pdf`

4. **PyTorch FSDP** - Production implementation
   - Paper: [paper_list.md #2](paper_list.md#2-pytorch-fsdp-experiences-on-scaling-fully-sharded-data-parallel)
   - Download: `wget https://arxiv.org/pdf/2304.11277.pdf`

5. **GPipe** - Pipeline parallelism
   - Paper: [paper_list.md #5](paper_list.md#5-gpipe-efficient-training-of-giant-neural-networks-using-pipeline-parallelism)
   - Download: `wget https://arxiv.org/pdf/1811.06965.pdf`

### All Papers
Complete list: [paper_list.md](paper_list.md)

## Performance Benchmarks

### Scaling Efficiency Table
Location: [key_insights.md - Section 5](key_insights.md#5-scaling-laws-and-efficiency)

### Strategy Comparison Table
Location: [distributed_training.md - 实验结果](../../techniques/distributed_training.md#实验结果)

## Top 10 Takeaways

Quick summary: [key_insights.md - Summary](key_insights.md#summary-top-10-takeaways)

## Getting Started Paths

### Path 1: Academic Researcher
1. Read [distributed_training.md](../../techniques/distributed_training.md) - Full technical details
2. Review [paper_list.md](paper_list.md) - Original papers
3. Understand formulas and theory

### Path 2: ML Engineer
1. Read [key_insights.md](key_insights.md) - Practical guidance
2. Review code examples in [distributed_training.md](../../techniques/distributed_training.md)
3. Use decision trees to choose strategy

### Path 3: Quick Setup
1. Check model size in [Quick Reference by Model Size](#quick-reference-by-model-size)
2. Copy configuration from [key_insights.md - Recipes](key_insights.md#8-practical-recipes)
3. Follow setup instructions

### Path 4: Troubleshooting
1. Check [Common Pitfalls](key_insights.md#6-common-pitfalls-and-solutions)
2. Review [Debugging Guide](key_insights.md#9-monitoring-and-debugging)
3. Consult [注意事项](../../techniques/distributed_training.md#注意事项)

## External Resources

### Official Documentation
- DeepSpeed: https://deepspeed.readthedocs.io/
- PyTorch FSDP: https://pytorch.org/docs/stable/fsdp.html
- Megatron-LM: https://github.com/NVIDIA/Megatron-LM

### Code Repositories
- DeepSpeed: https://github.com/microsoft/DeepSpeed
- Megatron-LM: https://github.com/NVIDIA/Megatron-LM
- Colossal-AI: https://github.com/hpcaitech/ColossalAI
- FairScale: https://github.com/facebookresearch/fairscale

### Community Resources
- Papers with Code: https://paperswithcode.com/methods/category/training
- HuggingFace Training Guide: https://huggingface.co/docs/transformers/training

## Search Tips

### Finding Information Quickly

1. **Know your model size** → Go to "Quick Reference by Model Size"
2. **Know your hardware** → Go to "Quick Reference by Hardware"
3. **Know your goal** → Go to "Quick Reference by Goal"
4. **Have specific issue** → Go to "Troubleshooting"
5. **Want to learn** → Go to "Getting Started Paths"

### Document Navigation

- **Theory and depth**: [distributed_training.md](../../techniques/distributed_training.md)
- **Practical decisions**: [key_insights.md](key_insights.md)
- **Paper details**: [paper_list.md](paper_list.md)
- **Overview**: [README.md](README.md)

## Updates

Last updated: 2026-02-25

This index will be maintained as new papers and techniques emerge.

---

**Tip**: Bookmark this page for quick navigation to distributed training resources.
