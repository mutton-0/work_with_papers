# Distributed Training Key Papers

## Core Papers

### 1. ZeRO: Memory Optimizations Toward Training Trillion Parameter Models
- **Authors**: Samyam Rajbhandari, Jeff Rasley, Olatunji Ruwase, Yuxiong He
- **Institution**: Microsoft
- **Published**: SC 2020
- **arXiv**: 1910.02054
- **URL**: https://arxiv.org/abs/1910.02054
- **Key Contributions**:
  - Introduced ZeRO optimizer with three progressive stages
  - Stage 1: Optimizer state partitioning (4x memory reduction)
  - Stage 2: Gradient partitioning (8x memory reduction)
  - Stage 3: Parameter partitioning (Nd memory reduction)
  - Enabled training trillion-parameter models

### 2. PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel
- **Authors**: Yanli Zhao, Andrew Gu, Rohan Varma, Liang Luo, et al.
- **Institution**: Meta (Facebook)
- **Published**: VLDB 2023
- **arXiv**: 2304.11277
- **URL**: https://arxiv.org/abs/2304.11277
- **Key Contributions**:
  - Native PyTorch implementation of fully sharded data parallelism
  - Multiple sharding strategies (FULL_SHARD, SHARD_GRAD_OP, HYBRID_SHARD)
  - Communication-computation overlap optimizations
  - Production deployment experiences at Meta scale

### 3. Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism
- **Authors**: Mohammad Shoeybi, Mostofa Patwary, Raul Puri, Patrick LeGresley, et al.
- **Institution**: NVIDIA
- **Published**: arXiv 2019
- **arXiv**: 1909.08053
- **URL**: https://arxiv.org/abs/1909.08053
- **Key Contributions**:
  - Intra-layer tensor parallelism for Transformers
  - Efficient parallelization of self-attention and MLP
  - Achieves 76% scaling efficiency on 512 GPUs
  - Trained 8.3B parameter GPT-2 model

### 4. Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM
- **Authors**: Deepak Narayanan, Mohammad Shoeybi, Jared Casper, et al.
- **Institution**: NVIDIA, Microsoft
- **Published**: SC 2021
- **arXiv**: 2104.04473
- **URL**: https://arxiv.org/abs/2104.04473
- **Key Contributions**:
  - 3D parallelism combining data, tensor, and pipeline parallelism
  - Interleaved pipeline scheduling to reduce bubbles
  - Trained 1 trillion parameter models
  - Achieves 52% scaling efficiency on 3072 A100 GPUs

### 5. GPipe: Efficient Training of Giant Neural Networks using Pipeline Parallelism
- **Authors**: Yanping Huang, Youlong Cheng, Ankur Bapna, et al.
- **Institution**: Google Brain
- **Published**: NeurIPS 2019
- **arXiv**: 1811.06965
- **URL**: https://arxiv.org/abs/1811.06965
- **Key Contributions**:
  - Pipeline parallelism with micro-batching
  - Re-materialization for memory efficiency
  - Trained 1.8B parameter model on 8 GPUs
  - Analyzed bubble time and proposed solutions

### 6. ZeRO-Offload: Democratizing Billion-Scale Model Training
- **Authors**: Jie Ren, Samyam Rajbhandari, Reza Yazdani Aminabadi, et al.
- **Institution**: Microsoft
- **Published**: USENIX ATC 2021
- **arXiv**: 2101.06840
- **URL**: https://arxiv.org/abs/2101.06840
- **Key Contributions**:
  - CPU offloading for optimizer states and gradients
  - Optimal offload strategy balancing compute and communication
  - Enables 10B model training on single GPU
  - 40x larger models than baseline

### 7. ZeRO-Infinity: Breaking the GPU Memory Wall for Extreme Scale Deep Learning
- **Authors**: Samyam Rajbhandari, Olatunji Ruwase, Jeff Rasley, et al.
- **Institution**: Microsoft
- **Published**: SC 2021
- **arXiv**: 2104.07857
- **URL**: https://arxiv.org/abs/2104.07857
- **Key Contributions**:
  - NVMe offloading for unlimited model size
  - Memory-centric tiling for bandwidth optimization
  - Trained 32 trillion parameter models (simulated)
  - Sustained 25+ petaflops on 512 NVIDIA V100 GPUs

### 8. PipeDream: Generalized Pipeline Parallelism for DNN Training
- **Authors**: Deepak Narayanan, Aaron Harlap, Amar Phanishayee, et al.
- **Institution**: Microsoft Research, Carnegie Mellon University
- **Published**: SOSP 2019
- **arXiv**: 1806.03377
- **URL**: https://arxiv.org/abs/1806.03377
- **Key Contributions**:
  - Asynchronous pipeline parallelism
  - Weight stashing for consistency
  - Automatic partitioning algorithm
  - 5.3x faster than data parallelism baseline

### 9. Colossal-AI: A Unified Deep Learning System For Large-Scale Parallel Training
- **Authors**: Zhengda Bian, Hongxin Liu, Boxiang Wang, et al.
- **Institution**: HPC-AI Tech
- **Published**: arXiv 2021
- **arXiv**: 2110.14883
- **URL**: https://arxiv.org/abs/2110.14883
- **Key Contributions**:
  - Unified framework for various parallelism strategies
  - Automatic parallel strategy search
  - Heterogeneous memory management
  - User-friendly APIs

### 10. Alpa: Automating Inter- and Intra-Operator Parallelism for Distributed Deep Learning
- **Authors**: Lianmin Zheng, Zhuohan Li, Hao Zhang, et al.
- **Institution**: UC Berkeley, Google
- **Published**: OSDI 2022
- **arXiv**: 2201.12023
- **URL**: https://arxiv.org/abs/2201.12023
- **Key Contributions**:
  - Automatic parallelization algorithm
  - Hierarchical optimization (inter- and intra-operator)
  - Compiler-based approach
  - Matches hand-tuned performance

## Additional Important Papers

### 11. Reducing Activation Recomputation in Large Transformer Models
- **arXiv**: 2205.05198
- **Key**: Sequence parallelism to reduce activation memory

### 12. FairScale: A General Purpose Modular PyTorch Library for High Performance and Large Scale Training
- **GitHub**: https://github.com/facebookresearch/fairscale
- **Key**: Meta's collection of distributed training utilities

### 13. Chimera: Efficiently Training Large-Scale Neural Networks with Bidirectional Pipelines
- **arXiv**: 2107.06925
- **Key**: Bidirectional pipeline to reduce bubbles

### 14. TeraPipe: Token-Level Pipeline Parallelism for Training Large-Scale Language Models
- **arXiv**: 2102.07988
- **Key**: Fine-grained pipeline at token level

### 15. Pathways: Asynchronous Distributed Dataflow for ML
- **arXiv**: 2203.12533
- **Institution**: Google
- **Key**: Google's distributed ML system

## Download Status

- [ ] ZeRO (1910.02054)
- [ ] PyTorch FSDP (2304.11277)
- [ ] Megatron-LM (1909.08053)
- [ ] Efficient Large-Scale Training (2104.04473)
- [ ] GPipe (1811.06965)
- [ ] ZeRO-Offload (2101.06840)
- [ ] ZeRO-Infinity (2104.07857)
- [ ] PipeDream (1806.03377)
- [ ] Colossal-AI (2110.14883)
- [ ] Alpa (2201.12023)

Note: Papers can be downloaded from https://arxiv.org/abs/{arxiv_id}

Last updated: 2026-02-25
