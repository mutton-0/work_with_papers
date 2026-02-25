# Distributed Training Papers

This directory contains key papers on distributed training techniques for large-scale deep learning models.

## Overview

Distributed training is essential for training modern large language models and vision-language-action models. This collection focuses on:

1. **Memory Optimization**: ZeRO, FSDP
2. **Model Parallelism**: Tensor parallelism, Pipeline parallelism
3. **Hybrid Strategies**: 3D parallelism combining multiple approaches
4. **Communication Optimization**: Gradient compression, overlap strategies
5. **Automation**: Auto-parallelization frameworks

## Quick Links

### Core Papers (Must Read)

1. **ZeRO** (arXiv:1910.02054) - Memory optimization with 3 stages
2. **Megatron-LM** (arXiv:1909.08053) - Tensor parallelism for Transformers
3. **3D Parallelism** (arXiv:2104.04473) - Combining DP, TP, PP
4. **PyTorch FSDP** (arXiv:2304.11277) - Production FSDP implementation
5. **GPipe** (arXiv:1811.06965) - Pipeline parallelism foundation

### Extended Reading

- **ZeRO-Offload** (arXiv:2101.06840) - CPU offloading
- **ZeRO-Infinity** (arXiv:2104.07857) - NVMe offloading
- **PipeDream** (arXiv:1806.03377) - Asynchronous pipeline
- **Alpa** (arXiv:2201.12023) - Auto-parallelization

## Paper Download Instructions

To download papers:

```bash
# Download from arXiv
wget https://arxiv.org/pdf/1910.02054.pdf -O ZeRO_1910.02054.pdf
wget https://arxiv.org/pdf/1909.08053.pdf -O Megatron-LM_1909.08053.pdf
wget https://arxiv.org/pdf/2104.04473.pdf -O Megatron-3D_2104.04473.pdf
wget https://arxiv.org/pdf/2304.11277.pdf -O PyTorch-FSDP_2304.11277.pdf
wget https://arxiv.org/pdf/1811.06965.pdf -O GPipe_1811.06965.pdf
```

Or use the paper list in `paper_list.md` for complete references.

## Related Resources

- Detailed technical document: `../../techniques/distributed_training.md`
- Official implementations:
  - DeepSpeed: https://github.com/microsoft/DeepSpeed
  - Megatron-LM: https://github.com/NVIDIA/Megatron-LM
  - PyTorch FSDP: https://pytorch.org/docs/stable/fsdp.html
  - Colossal-AI: https://github.com/hpcaitech/ColossalAI

Last updated: 2026-02-25
