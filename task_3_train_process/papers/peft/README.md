# Parameter-Efficient Fine-Tuning (PEFT) Papers Collection

## Overview

This directory contains foundational and advanced papers on Parameter-Efficient Fine-Tuning methods. These papers represent the state-of-the-art techniques for efficiently adapting large pre-trained models to downstream tasks while minimizing computational costs and memory requirements.

## Downloaded Papers

### 1. LoRA: Low-Rank Adaptation of Large Language Models
- **File**: `LoRA_2106.09685.pdf`
- **Authors**: Edward J. Hu, Yelong Shen, Phillip Wallis, Zeyuan Allen-Zhu, Yuanzhi Li, Shean Wang, Lu Wang, Weizhu Chen (Microsoft)
- **arXiv**: 2106.09685
- **Year**: 2021
- **Key Contribution**: Proposes low-rank decomposition of weight updates (W' = W + BA) where rank r << original dimensions, achieving 10,000x parameter reduction while maintaining performance

### 2. QLoRA: Efficient Finetuning of Quantized LLMs
- **File**: `QLoRA_2305.14314.pdf`
- **Authors**: Tim Dettmers, Artidoro Pagnoni, Ari Holtzman, Luke Zettlemoyer (University of Washington)
- **arXiv**: 2305.14314
- **Year**: 2023
- **Key Contribution**: Combines 4-bit NormalFloat quantization with LoRA, enabling 65B model training on single 48GB GPU. Introduces double quantization and paged optimizers

### 3. AdaLoRA: Adaptive Budget Allocation for Parameter-Efficient Fine-Tuning
- **File**: `AdaLoRA_2303.10512.pdf`
- **Authors**: Qingru Zhang, Minshuo Chen, Alexander Bukharin, Nimit Sohoni, Pengcheng He, Weizhu Chen, Tuo Zhao (Georgia Tech, Microsoft)
- **arXiv**: 2303.10512
- **Year**: 2023
- **Key Contribution**: Dynamically allocates parameter budget across weight matrices using SVD-based importance scoring, achieving better performance than uniform rank allocation

### 4. Parameter-Efficient Transfer Learning for NLP
- **File**: `Adapter_1902.00751.pdf`
- **Authors**: Neil Houlsby, Andrei Giurgiu, Stanislaw Jastrzebski, Bruna Morrone, Quentin de Laroussilhe, Andrea Gesmundo, Mona Attariyan, Sylvain Gelly (Google)
- **arXiv**: 1902.00751
- **Year**: 2019
- **Key Contribution**: Introduces bottleneck adapter modules inserted between transformer layers. First major work on parameter-efficient fine-tuning, achieving near full fine-tuning performance with <4% trainable parameters

### 5. Prefix-Tuning: Optimizing Continuous Prompts for Generation
- **File**: `Prefix_Tuning_2101.00190.pdf`
- **Authors**: Xiang Lisa Li, Percy Liang (Stanford)
- **arXiv**: 2101.00190
- **Year**: 2021
- **Key Contribution**: Prepends trainable continuous vectors to input, guiding model generation. Particularly effective for generation tasks, using only 0.1% parameters

### 6. P-Tuning v2: Prompt Tuning Can Be Comparable to Fine-tuning
- **File**: `P_Tuning_v2_2110.07602.pdf`
- **Authors**: Xiao Liu, Kaixuan Ji, Yicheng Fu, Weng Lam Tam, Zhengxiao Du, Zhilin Yang, Jie Tang (Tsinghua, BAAI)
- **arXiv**: 2110.07602
- **Year**: 2021
- **Key Contribution**: Improves prefix tuning with deep prompt optimization across all layers and removes reparameterization, achieving comparable performance to full fine-tuning on NLU tasks

### 7. BitFit: Simple Parameter-efficient Fine-tuning
- **File**: `BitFit_2106.10199.pdf`
- **Authors**: Elad Ben Zaken, Shauli Ravfogel, Yoav Goldberg (Bar-Ilan University, AI2)
- **arXiv**: 2106.10199
- **Year**: 2021
- **Key Contribution**: Demonstrates that fine-tuning only bias terms (<0.1% parameters) can achieve competitive performance, especially in large models

### 8. Few-Shot Parameter-Efficient Fine-Tuning (IA³)
- **File**: `IA3_2205.05638.pdf`
- **Authors**: Haokun Liu, Derek Tam, Mohammed Muqeeth, Jay Mohta, Tenghao Huang, Mohit Bansal, Colin Raffel (UNC Chapel Hill)
- **arXiv**: 2205.05638
- **Year**: 2022
- **Key Contribution**: Introduces Infused Adapter by Inhibiting and Amplifying Inner Activations - learns element-wise scaling vectors with <0.01% parameters, showing strong few-shot performance

## Key Insights Summary

### 1. Memory Efficiency Comparison

| Method | Trainable Parameters | Memory Savings | Best Use Case |
|--------|---------------------|----------------|---------------|
| LoRA | 0.1%-0.5% | ~50% | General-purpose, production deployment |
| QLoRA | 0.2%-1% | ~90% | Large models on limited hardware |
| AdaLoRA | 0.1%-0.5% | ~50% | When optimal parameter allocation matters |
| Adapter | 0.5%-3% | ~40% | Multi-task scenarios |
| Prefix Tuning | 0.01%-0.1% | ~50% | Generation tasks |
| BitFit | <0.1% | ~50% | Extremely limited resources |
| IA³ | <0.01% | ~50% | Few-shot learning |

### 2. Performance Trade-offs

1. **LoRA**: Best balance of efficiency and performance. Achieves 95-100% of full fine-tuning performance across most tasks
2. **QLoRA**: Minimal performance degradation (<2%) while enabling training on consumer hardware
3. **AdaLoRA**: Outperforms LoRA in low-budget scenarios through adaptive rank allocation
4. **Adapter**: Slightly lower performance than LoRA but better for multi-task deployment
5. **Prefix Tuning**: Excellent for generation tasks, somewhat lower performance on classification
6. **BitFit**: Surprisingly effective on large models, but generally 2-5% below full fine-tuning
7. **IA³**: Strong few-shot performance with minimal parameters

### 3. Implementation Considerations

#### Rank Selection (LoRA/AdaLoRA)
- Small tasks: r=4-8
- Medium tasks: r=8-16
- Complex tasks: r=16-64
- Rule of thumb: Start small, increase if underfitting

#### Quantization (QLoRA)
- NF4 (4-bit NormalFloat): Optimal for normally distributed weights
- Double quantization: Additional 0.37 bits/parameter savings
- Compute dtype: bfloat16 recommended for stability

#### Bottleneck Dimension (Adapter)
- BERT-base: 64-256
- GPT-2/3: 128-512
- Trade-off: Larger = better performance but more parameters

#### Prefix Length (Prefix Tuning)
- Short (<10): Fast but limited expressiveness
- Medium (10-20): Sweet spot for most tasks
- Long (>30): Diminishing returns

### 4. Training Tips

1. **Learning Rate**
   - PEFT methods typically need higher LR than full fine-tuning
   - Recommended: 1e-4 to 5e-4 (vs 1e-5 to 5e-5 for full FT)
   - Use warmup (3-10% of steps)

2. **Initialization**
   - LoRA: A random, B zero (critical!)
   - Adapter: Near-identity initialization
   - Prefix: Can use real token embeddings

3. **Regularization**
   - LoRA: Usually no weight decay needed
   - Adapter: Small weight decay (0.01) helps
   - Overfitting: Reduce rank/dimension before adding dropout

4. **Combining Methods**
   - LoRA + quantization (QLoRA)
   - LoRA + mixed precision
   - LoRA + gradient checkpointing
   - Multiple PEFT methods simultaneously (advanced)

### 5. Deployment Strategies

#### Single Task
- Use LoRA and merge weights: W' = W + BA
- Zero inference overhead
- Full model size at deployment

#### Multi-Task
- Keep adapters separate
- Share base model (frozen)
- Switch adapters per task (<10MB each)
- Minimal task-switching latency

#### Continual Learning
- Add new adapter for each task
- Prevents catastrophic forgetting
- Base model knowledge preserved

### 6. Hardware Requirements

#### Training 7B Model Examples

| Method | GPU Memory | Training Time | Hardware |
|--------|-----------|---------------|----------|
| Full FT | ~28GB | 1x | 1x A100 40GB |
| LoRA | ~14GB | 0.5x | 1x RTX 4090 |
| QLoRA (4-bit) | ~8GB | 0.6x | 1x RTX 3090 |
| Adapter | ~16GB | 0.6x | 1x RTX 4090 |

#### Training 65B Model Examples

| Method | GPU Memory | Hardware Required |
|--------|-----------|-------------------|
| Full FT | >780GB | 16x A100 80GB |
| LoRA | ~140GB | 4x A100 40GB |
| QLoRA (4-bit) | ~48GB | 1x A100 48GB ⭐ |

### 7. When to Use Each Method

**Use LoRA when:**
- General-purpose fine-tuning
- Production deployment (can merge weights)
- Good GPU availability
- Need proven, reliable method

**Use QLoRA when:**
- Limited GPU memory (<24GB)
- Training very large models (>30B parameters)
- Consumer hardware deployment
- Experimentation on budget

**Use AdaLoRA when:**
- Parameter budget is critical
- Different modules have varying importance
- Research on optimal parameter allocation
- Low-budget scenarios

**Use Adapter when:**
- Multi-task serving is priority
- Need interpretable task-specific modules
- Legacy systems (pre-LoRA era)
- Task-specific architecture modifications

**Use Prefix/P-Tuning when:**
- Generation tasks (summarization, dialogue)
- Extreme parameter efficiency needed
- Personalization (per-user prefixes)
- Prompt engineering background

**Use BitFit when:**
- Absolutely minimal parameters required
- Working with very large models
- Quick baseline experiments

**Use IA³ when:**
- Few-shot learning scenarios
- Edge deployment
- Research on minimal interventions

## Recommended Reading Order

1. **Start with**: Adapter paper (1902.00751) - Historical context and foundational concepts
2. **Core method**: LoRA paper (2106.09685) - Most important and widely used
3. **Practical deployment**: QLoRA paper (2305.14314) - Enables accessible large model training
4. **Advanced**: AdaLoRA paper (2303.10512) - State-of-the-art parameter allocation
5. **Alternative approaches**: Prefix-Tuning (2101.00190) and P-Tuning v2 (2110.07602)
6. **Minimal methods**: BitFit (2106.10199) and IA³ (2205.05638) - Extreme efficiency

## Future Directions

1. **Theoretical Understanding**: Why does low-rank assumption work so well?
2. **Automated Design**: Neural architecture search for PEFT
3. **Extreme Quantization**: 1-bit/2-bit + PEFT
4. **Cross-Modal PEFT**: Vision-language, audio-text applications
5. **Dynamic Adaptation**: Runtime adjustment of ranks/dimensions
6. **Mixture of Experts**: Multiple PEFT modules with routing

## Related Libraries

- **HuggingFace PEFT**: https://github.com/huggingface/peft
- **Microsoft LoRA**: https://github.com/microsoft/LoRA
- **bitsandbytes**: https://github.com/TimDettmers/bitsandbytes

---

Last Updated: 2026-02-25
Collection Curator: Claude Code Assistant
