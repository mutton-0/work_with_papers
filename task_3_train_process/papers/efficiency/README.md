# Training Efficiency Optimization Papers

This directory contains key papers on training efficiency optimization techniques.

## Papers to Download

### 1. Flash Attention

#### FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness
- **Authors**: Tri Dao, Daniel Y. Fu, Stefano Ermon, Atri Rudra, Christopher Ré
- **Conference**: NeurIPS 2022
- **arXiv**: https://arxiv.org/abs/2205.14135
- **Code**: https://github.com/Dao-AILab/flash-attention
- **Key Contributions**:
  - IO-aware attention algorithm reducing memory from O(N²) to O(N)
  - 2-4x speedup on attention computation
  - Enables training with longer sequences (up to 64K tokens)

#### FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning
- **Authors**: Tri Dao
- **Year**: 2023
- **arXiv**: https://arxiv.org/abs/2307.08691
- **Key Contributions**:
  - Improved parallelism across sequence length dimension
  - Reduced non-matmul FLOPs
  - 30-44% speedup over FlashAttention
  - Better support for longer sequences

### 2. Mixed Precision Training

#### Mixed Precision Training
- **Authors**: Paulius Micikevicius, Sharan Narang, Jonah Alben, Gregory Diamos, Erich Elsen, David Garcia, Boris Ginsburg, Michael Houston, Oleksii Kuchaiev, Ganesh Venkatesh, Hao Wu
- **Organization**: NVIDIA
- **Conference**: ICLR 2018
- **arXiv**: https://arxiv.org/abs/1710.03740
- **Key Contributions**:
  - Loss scaling technique for FP16 training
  - 50% memory reduction
  - 2-3x speedup on modern GPUs
  - Minimal impact on model accuracy

#### FP8 Formats for Deep Learning
- **Authors**: NVIDIA
- **Year**: 2022
- **arXiv**: https://arxiv.org/abs/2209.05433
- **Key Contributions**:
  - Two FP8 formats: E4M3 and E5M2
  - 2x speedup over FP16 on H100
  - 75% memory reduction vs FP32
  - Techniques for stable FP8 training

#### BFloat16: The secret to high performance on Cloud TPUs
- **Authors**: Google Brain
- **Blog**: https://cloud.google.com/blog/products/ai-machine-learning/bfloat16-the-secret-to-high-performance-on-cloud-tpus
- **Key Contributions**:
  - Same dynamic range as FP32
  - No loss scaling required
  - Better stability than FP16
  - Native support on TPU/A100/H100

### 3. Gradient Checkpointing

#### Training Deep Nets with Sublinear Memory Cost
- **Authors**: Tianqi Chen, Bing Xu, Chiyuan Zhang, Carlos Guestrin
- **Year**: 2016
- **arXiv**: https://arxiv.org/abs/1604.06174
- **Key Contributions**:
  - Trade computation for memory via recomputation
  - O(√n) memory for n-layer network
  - 60-80% memory reduction with 10-20% speed cost
  - Enables training deeper models

#### Memory-Efficient Implementation of DenseNets
- **Authors**: Geoff Pleiss, Danlu Chen, Gao Huang, Tongcheng Li, Laurens van der Maaten, Kilian Q. Weinberger
- **Year**: 2017
- **arXiv**: https://arxiv.org/abs/1707.06990
- **Key Contributions**:
  - Shared memory allocations for DenseNet
  - Gradient checkpointing for dense connections
  - Enables training much deeper DenseNets

### 4. Efficient Optimizers

#### Large Batch Optimization for Deep Learning: Training BERT in 76 minutes
- **Authors**: Yang You, Jing Li, Sashank Reddi, Jonathan Hseu, Sanjiv Kumar, Srinadh Bhojanapalli, Xiaodan Song, James Demmel, Kurt Keutzer, Cho-Jui Hsieh
- **Conference**: ICLR 2020
- **arXiv**: https://arxiv.org/abs/1904.00962
- **Code**: https://github.com/cybertronai/pytorch-lamb
- **Key Contributions**:
  - LAMB optimizer for large batch training
  - Layer-wise adaptive learning rates
  - Trained BERT-Large in 76 minutes (vs 3 days)
  - Supports batch sizes up to 32K

#### Symbolic Discovery of Optimization Algorithms (Lion)
- **Authors**: Xiangning Chen, Chen Liang, Da Huang, Esteban Real, Kaiyuan Wang, Yao Liu, Hieu Pham, Xuanyi Dong, Thang Luong, Cho-Jui Hsieh, Yifeng Lu, Quoc V. Le
- **Organization**: Google Brain
- **Conference**: NeurIPS 2023
- **arXiv**: https://arxiv.org/abs/2302.06675
- **Code**: https://github.com/google/automl/tree/master/lion
- **Key Contributions**:
  - Discovered via program search
  - 33% less memory than Adam (only 1st moment)
  - Better generalization on ViT and LLMs
  - Simple sign-based updates

#### Sophia: A Scalable Stochastic Second-order Optimizer for Language Model Pre-training
- **Authors**: Hong Liu, Zhiyuan Li, David Hall, Percy Liang, Tengyu Ma
- **Year**: 2023
- **arXiv**: https://arxiv.org/abs/2305.14342
- **Code**: https://github.com/Liuhong99/Sophia
- **Key Contributions**:
  - Lightweight second-order optimization
  - 15% reduction in training steps for LLMs
  - Diagonal Hessian approximation
  - Clipped stochastic updates

#### AdamW and Super-convergence is now the fastest way to train neural nets
- **Authors**: Sylvain Gugger, Jeremy Howard
- **Blog**: https://www.fast.ai/2018/07/02/adam-weight-decay/
- **Key Contributions**:
  - Proper weight decay for Adam
  - Decoupled weight decay regularization
  - Better generalization than Adam
  - Now standard in transformers

### 5. Memory Optimization Techniques

#### ZeRO: Memory Optimizations Toward Training Trillion Parameter Models
- **Authors**: Samyam Rajbhandari, Jeff Rasley, Olatunji Ruwase, Yuxiong He
- **Organization**: Microsoft
- **Conference**: SC 2020
- **arXiv**: https://arxiv.org/abs/1910.02054
- **Code**: https://github.com/microsoft/DeepSpeed
- **Key Contributions**:
  - Partition optimizer states, gradients, parameters
  - Train models up to 170B parameters
  - Linear scaling with number of GPUs
  - Minimal communication overhead

#### Fully Sharded Data Parallel: Faster and More Memory Efficient Distributed Training
- **Authors**: Meta AI (PyTorch Team)
- **Year**: 2021
- **Docs**: https://pytorch.org/blog/introducing-pytorch-fully-sharded-data-parallel-api/
- **Key Contributions**:
  - PyTorch native implementation of ZeRO
  - Shard model parameters across GPUs
  - CPU offloading support
  - Easy to use API

### 6. Compiler Optimizations

#### TorchDynamo: Dynamic Python Bytecode Transformation
- **Authors**: PyTorch Team
- **Year**: 2022
- **Blog**: https://pytorch.org/blog/pytorch-2.0-release/
- **Key Contributions**:
  - Capture PyTorch graphs dynamically
  - Compile to optimized kernels
  - 30-50% speedup on many models
  - Easy integration with `torch.compile()`

#### Thunder: Compiler for PyTorch
- **Authors**: Lightning AI
- **Year**: 2023
- **Code**: https://github.com/Lightning-AI/lightning-thunder
- **Key Contributions**:
  - High-level compiler for PyTorch
  - Automatic operator fusion
  - Mixed precision and distributed support

### 7. Activation Recomputation

#### Automatic Differentiation in PyTorch
- **Authors**: Adam Paszke, Sam Gross, Soumith Chintala, Gregory Chanan
- **Conference**: NIPS Autodiff Workshop 2017
- **Key Contributions**:
  - Tape-based automatic differentiation
  - Checkpoint API for selective recomputation
  - Minimal changes to user code

### 8. Attention Optimizations Beyond FlashAttention

#### Self-attention Does Not Need O(n²) Memory
- **Authors**: Markus N. Rabe, Charles Staats
- **Year**: 2021
- **arXiv**: https://arxiv.org/abs/2112.05682
- **Key Contributions**:
  - Memory-efficient attention without approximation
  - Recomputation strategy for attention
  - Foundation for FlashAttention ideas

#### Efficiently Scaling Transformer Inference
- **Authors**: Pope et al.
- **Organization**: Google
- **Year**: 2022
- **arXiv**: https://arxiv.org/abs/2211.05102
- **Key Contributions**:
  - Multi-query attention
  - Grouped-query attention
  - Reduce KV cache memory
  - Faster inference with minimal quality loss

## Download Status

- [ ] FlashAttention (2022)
- [ ] FlashAttention-2 (2023)
- [ ] Mixed Precision Training (2018)
- [ ] FP8 Formats (2022)
- [ ] Training Deep Nets with Sublinear Memory Cost (2016)
- [ ] LAMB Optimizer (2020)
- [ ] Lion Optimizer (2023)
- [ ] Sophia Optimizer (2023)
- [ ] ZeRO (2020)
- [ ] Self-attention Does Not Need O(n²) Memory (2021)

## Notes

1. **Priority**: Focus on FlashAttention, Mixed Precision, LAMB/Lion/Sophia first as they are most impactful.

2. **Implementation**: Most techniques have official implementations:
   - FlashAttention: https://github.com/Dao-AILab/flash-attention
   - Lion: https://github.com/google/automl/tree/master/lion
   - Sophia: https://github.com/Liuhong99/Sophia
   - DeepSpeed ZeRO: https://github.com/microsoft/DeepSpeed

3. **Hardware Requirements**:
   - FlashAttention: Ampere or newer (A100, H100)
   - FP8: H100 only
   - BF16: A100, H100, TPU v4+
   - Gradient Checkpointing: All GPUs

4. **Framework Support**:
   - PyTorch: Native AMP, FSDP, gradient checkpointing
   - HuggingFace: Built-in support for FlashAttention, gradient checkpointing
   - DeepSpeed: ZeRO stages, FP16/BF16, various optimizers

## Last Updated

2026-02-25
