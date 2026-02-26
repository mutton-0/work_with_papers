# SigLIP: Sigmoid Loss for Language Image Pre-Training

## 1. Core Contributions

### 1.1 Main Innovation
1. Replaces CLIP's softmax-based contrastive loss with a simple pairwise sigmoid loss
2. Enables efficient training with significantly smaller batch sizes
3. Achieves better zero-shot performance with the same compute budget
4. Eliminates the need for global batch normalization across devices

### 1.2 Technical Breakthrough
1. Sigmoid loss operates on image-text pairs independently
2. Removes the O(B^2) memory complexity of softmax contrastive learning
3. Maintains semantic alignment quality while improving training efficiency
4. Demonstrates superior performance across multiple batch size configurations

## 2. Model Architecture

### 2.1 Overall Structure
SigLIP maintains CLIP's dual-encoder architecture with modifications to the loss function:
1. Image Encoder: Vision Transformer (ViT)
2. Text Encoder: Transformer
3. Loss Function: Pairwise sigmoid loss (key difference from CLIP)
4. Training Objective: Binary classification on image-text pairs

### 2.2 Image Encoder Specifications

#### 2.2.1 Vision Transformer Variants
The paper experiments with multiple ViT configurations:

**ViT-B/16:**
- Input resolution: 224×224 or 256×256 or 384×384
- Patch size: 16×16
- Number of layers: 12
- Hidden dimension: 768
- MLP dimension: 3072
- Number of heads: 12
- Parameters: ~86M

**ViT-L/16:**
- Input resolution: 256×256 or 384×384
- Patch size: 16×16
- Number of layers: 24
- Hidden dimension: 1024
- MLP dimension: 4096
- Number of heads: 16
- Parameters: ~307M

**ViT-SO400M:**
- Larger variant trained on WebLI dataset
- Input resolution: 384×384
- Architecture similar to ViT-L but with increased capacity
- Parameters: ~400M

### 2.3 Text Encoder Specifications

#### 2.3.1 Transformer Configuration
**Standard Configuration:**
- Maximum sequence length: 64 tokens
- Number of layers: 12
- Hidden dimension: 768
- MLP dimension: 3072
- Number of heads: 12
- Vocabulary size: 32000 (SentencePiece tokenizer)
- Parameters: ~63M

**Architecture Details:**
1. Uses learned positional embeddings
2. Applies layer normalization before attention and MLP blocks
3. Uses GELU activation function
4. No causal masking (bidirectional attention)

### 2.4 Loss Function Design

#### 2.4.1 Sigmoid Loss Formulation
For a batch of N image-text pairs {(I_i, T_i)}_{i=1}^N:

**Loss Function:**
```
L = -1/N * Σ_{i=1}^N [z_i * log(σ(t_i)) + (1-z_i) * log(1-σ(t_i))]
```

Where:
- t_i = <I_i, T_j> is the cosine similarity between image I_i and text T_j embeddings
- σ is the sigmoid function
- z_i = 1 if i=j (matched pair), z_i = -1 if i≠j (mismatched pair)
- Applies to all N^2 pairs in the batch

**Key Difference from CLIP:**
- CLIP uses softmax over B similarities: L_CLIP = -log(exp(t_i) / Σ_j exp(t_j))
- SigLIP treats each pair independently: L_SigLIP = -log(σ(z * t))
- No global normalization required across the batch

#### 2.4.2 Temperature and Bias Parameters
**Learnable Parameters:**
1. Temperature τ: scales the logits (initialized to 10.0)
2. Bias b: additive offset to logits (initialized to -10.0)

**Modified Formulation:**
```
L = -1/N * Σ log(σ(z * (τ * t + b)))
```

These parameters are learned during training and improve performance.

### 2.5 Multi-Modal Fusion Mechanism

#### 2.5.1 Embedding Space Alignment
**Image Embedding:**
1. ViT processes image patches → [CLS] token representation
2. Linear projection to shared embedding space: R^d → R^d_emb
3. L2 normalization to unit sphere

**Text Embedding:**
1. Transformer processes token sequence → [CLS] token representation
2. Linear projection to shared embedding space: R^d → R^d_emb
3. L2 normalization to unit sphere

**Shared Embedding Dimension:**
- d_emb = 768 for ViT-B models
- d_emb = 1024 for ViT-L models

#### 2.5.2 Similarity Computation
Cosine similarity between normalized embeddings:
```
similarity = <image_emb, text_emb> / (||image_emb|| * ||text_emb||)
```

After normalization, this simplifies to dot product.

## 3. Training Details

### 3.1 Datasets

#### 3.1.1 WebLI Dataset
**Composition:**
- 10 billion image-text pairs from the web
- Multilingual coverage (109 languages)
- Various image resolutions and aspect ratios
- Filtered for quality and safety

**Data Processing:**
1. Images resized to target resolution with padding
2. Text truncated to 64 tokens maximum
3. Random cropping and augmentation during training
4. No explicit negative sampling (uses in-batch negatives)

#### 3.1.2 Training Splits
The paper experiments with different dataset sizes:
1. Full WebLI: 10B pairs
2. WebLI-1B: 1B pairs subset
3. Various intermediate scales for ablation studies

### 3.2 Training Strategy

#### 3.2.1 Batch Size Experiments
**Key Finding:** SigLIP works well with smaller batches compared to CLIP

**Batch Configurations Tested:**
1. Batch size 16,384: baseline large batch
2. Batch size 4,096: 4× smaller
3. Batch size 1,024: 16× smaller
4. Batch size 256: 64× smaller

**Results:**
- SigLIP maintains performance even at batch size 256
- CLIP performance degrades significantly below batch size 4,096
- Enables training on fewer GPUs or faster iteration

#### 3.2.2 Optimization Configuration

**Optimizer:**
- AdamW optimizer
- β1 = 0.9, β2 = 0.999
- Weight decay = 0.2

**Learning Rate Schedule:**
- Cosine decay schedule
- Warmup steps: 10,000
- Peak learning rate: 1e-3 (ViT-B), 5e-4 (ViT-L)
- Minimum learning rate: 0

**Training Steps:**
- ViT-B/16-256: 2M steps
- ViT-L/16-256: 2M steps
- Batch size 16,384 for standard runs

### 3.3 Hyperparameters

#### 3.3.1 Image Augmentation
**Training Augmentations:**
1. Random resized crop (0.8-1.0 scale)
2. Random horizontal flip (50% probability)
3. Color jitter (brightness, contrast, saturation, hue)
4. No strong augmentations (e.g., no RandAugment)

**Evaluation:**
- Center crop with padding
- No test-time augmentation

#### 3.3.2 Regularization
**Techniques Applied:**
1. Dropout: 0.0 (no dropout used)
2. Stochastic depth: 0.1 for ViT-B, 0.2 for ViT-L
3. Weight decay: 0.2
4. Label smoothing: not applicable (binary classification)

#### 3.3.3 Mixed Precision Training
1. Uses bfloat16 for forward and backward passes
2. Full precision (float32) for optimizer states
3. Dynamic loss scaling not required with bfloat16

### 3.4 Computational Efficiency

#### 3.4.1 Training Cost Comparison
**SigLIP Advantages:**
1. Memory: O(N) vs CLIP's O(N^2) for batch size N
2. Communication: No all-gather required for small batches
3. Throughput: Higher samples/second with smaller batches

**Empirical Results:**
- Batch 256: ~4× faster than CLIP at same batch size
- Batch 4,096: ~1.5× faster than CLIP
- Enables training on single machine with 8 GPUs

#### 3.4.2 Scalability
**Multi-Node Training:**
- Data parallelism across nodes
- No global batch normalization required
- Gradient synchronization only (no activation sync)
- Linear scaling efficiency up to 64 nodes tested

## 4. Experimental Results

### 4.1 Zero-Shot Image Classification

#### 4.1.1 ImageNet Benchmarks
**ImageNet-1K Top-1 Accuracy:**

| Model | Resolution | Batch Size | Accuracy |
|-------|------------|------------|----------|
| SigLIP ViT-B/16 | 256 | 16,384 | 78.4% |
| CLIP ViT-B/16 | 224 | 16,384 | 76.2% |
| SigLIP ViT-B/16 | 256 | 256 | 77.8% |
| CLIP ViT-B/16 | 224 | 256 | 71.3% |
| SigLIP ViT-L/16 | 256 | 16,384 | 82.0% |
| CLIP ViT-L/16 | 224 | 16,384 | 79.9% |

**Key Observations:**
1. SigLIP consistently outperforms CLIP at same compute
2. Performance gap widens with smaller batch sizes
3. Higher resolution (256 vs 224) contributes to gains

#### 4.1.2 Robustness Benchmarks
**ImageNet Variants:**
1. ImageNet-V2: 71.2% (SigLIP-B) vs 68.5% (CLIP-B)
2. ImageNet-Sketch: 55.3% vs 52.1%
3. ImageNet-A: 48.2% vs 43.7%
4. ImageNet-R: 79.8% vs 76.9%

**Observation:**
- SigLIP shows better robustness to distribution shifts
- Consistent improvements across all variants

### 4.2 Zero-Shot Retrieval

#### 4.2.1 COCO Retrieval
**Image-to-Text Recall@1:**
- SigLIP ViT-B/16: 58.3%
- CLIP ViT-B/16: 55.7%

**Text-to-Image Recall@1:**
- SigLIP ViT-B/16: 42.1%
- CLIP ViT-B/16: 39.8%

#### 4.2.2 Flickr30K Retrieval
**Image-to-Text Recall@1:**
- SigLIP ViT-B/16: 84.2%
- CLIP ViT-B/16: 81.9%

**Text-to-Image Recall@1:**
- SigLIP ViT-B/16: 68.5%
- CLIP ViT-B/16: 65.3%

### 4.3 Ablation Studies

#### 4.3.1 Loss Function Components
**Impact of Temperature and Bias:**
1. No temperature/bias: 76.8% ImageNet accuracy
2. Temperature only: 77.6%
3. Temperature + Bias: 78.4%
4. Learnable parameters improve by 1.6%

#### 4.3.2 Batch Size Scaling
**ImageNet Accuracy vs Batch Size (ViT-B/16):**
1. Batch 16,384: 78.4% (baseline)
2. Batch 4,096: 78.1% (-0.3%)
3. Batch 1,024: 77.5% (-0.9%)
4. Batch 256: 77.8% (-0.6%)

**CLIP Degradation:**
1. Batch 16,384: 76.2% (baseline)
2. Batch 256: 71.3% (-4.9%)

**Conclusion:**
- SigLIP is 8× more batch-size efficient than CLIP

#### 4.3.3 Training Duration
**Performance vs Training Steps:**
1. 500K steps: 75.2%
2. 1M steps: 77.1%
3. 2M steps: 78.4%
4. 4M steps: 78.7% (diminishing returns)

**Optimal Training:**
- 2M steps provides best efficiency/performance trade-off

### 4.4 Multilingual Performance

#### 4.4.1 Cross-Lingual Transfer
**Zero-Shot Classification (translated prompts):**
1. English: 78.4% (reference)
2. Chinese: 76.8%
3. French: 77.5%
4. Spanish: 77.2%
5. German: 77.1%

**Observation:**
- Strong cross-lingual transfer with minimal degradation
- Benefits from multilingual WebLI training data

### 4.5 Comparison with State-of-the-Art

#### 4.5.1 Vision-Language Models
**ImageNet Zero-Shot (similar compute):**
1. SigLIP ViT-B/16-256: 78.4%
2. CLIP ViT-B/16-224: 76.2%
3. OpenCLIP ViT-B/16: 76.5%
4. ALIGN ViT-B/16: 76.0%
5. BASIC ViT-B/16: 75.8%

**Conclusion:**
- SigLIP achieves state-of-the-art zero-shot performance
- Outperforms all comparable models at same scale

#### 4.5.2 Scaling to Larger Models
**ViT-SO400M Results:**
- ImageNet: 84.5% (state-of-the-art for this model size)
- ImageNet-V2: 77.2%
- COCO I2T R@1: 64.3%

## 5. Technical Insights

### 5.1 Why Sigmoid Loss Works Better

#### 5.1.1 Gradient Analysis
**Softmax Gradient (CLIP):**
```
∇L_softmax ∝ (p_j - 1) * embedding
```
where p_j = exp(t_j) / Σ_k exp(t_k)

**Sigmoid Gradient (SigLIP):**
```
∇L_sigmoid ∝ (σ(z*t) - 1) * z * embedding
```

**Key Difference:**
1. Softmax couples all pairs in the batch (p_j depends on all similarities)
2. Sigmoid treats each pair independently
3. Sigmoid provides more direct supervision signal

#### 5.1.2 Optimization Landscape
**Softmax Properties:**
1. Requires large batch for good negative sampling
2. Gradient magnitude scales with batch size
3. Sensitive to batch composition

**Sigmoid Properties:**
1. Stable gradients regardless of batch size
2. Each pair contributes equally to loss
3. More robust to batch sampling variance

### 5.2 Practical Advantages

#### 5.2.1 Memory Efficiency
**CLIP Memory Requirements:**
1. Store N×N similarity matrix: O(N^2)
2. All-gather activations across devices: O(N*d*P) communication
3. Gradient synchronization: O(N^2*P) where P = number of devices

**SigLIP Memory Requirements:**
1. Store N similarities per sample: O(N)
2. No all-gather required for small batches
3. Gradient synchronization: O(N*P)

**Practical Impact:**
- 64× less memory for batch size 256
- Enables training on consumer GPUs

#### 5.2.2 Training Flexibility
**Batch Size Selection:**
1. Can trade off batch size for iteration speed
2. No accuracy penalty for smaller batches
3. Easier hyperparameter tuning

**Hardware Utilization:**
- Better GPU utilization with smaller batches
- Less communication overhead
- Faster experimentation cycles

### 5.3 Limitations and Future Work

#### 5.3.1 Current Limitations
1. Slightly higher training cost per sample (N^2 pairs vs N samples)
2. Requires careful initialization of temperature and bias
3. Binary classification may be suboptimal for some tasks

#### 5.3.2 Potential Extensions
1. Apply to other contrastive learning tasks (audio, video)
2. Explore hard negative mining strategies
3. Combine with curriculum learning
4. Investigate optimal temperature scheduling

## 6. Implementation Details

### 6.1 Code Structure
**Key Components:**
1. Dual-encoder architecture (image + text)
2. Sigmoid loss function implementation
3. Efficient pair generation from batch
4. Temperature and bias parameter learning

### 6.2 Training Pipeline
**Steps:**
1. Load image-text batch
2. Encode images with ViT → I_emb [B, d]
3. Encode texts with Transformer → T_emb [B, d]
4. Normalize embeddings → unit vectors
5. Compute all pairwise similarities → [B, B]
6. Apply sigmoid loss with learned τ and b
7. Backpropagate and update

### 6.3 Inference
**Zero-Shot Classification:**
1. Encode image with ViT
2. Encode all class names as text prompts
3. Compute similarities
4. Select class with highest similarity (no softmax needed)

**Retrieval:**
1. Encode all images and texts
2. Compute pairwise similarities
3. Rank by similarity score
4. Return top-K results

## 7. Conclusion

### 7.1 Key Takeaways
1. Sigmoid loss is a simple yet effective alternative to softmax contrastive learning
2. Enables training with 64× smaller batches without accuracy loss
3. Achieves state-of-the-art zero-shot performance on ImageNet and retrieval benchmarks
4. Significantly reduces memory and communication costs
5. Maintains CLIP's simplicity while improving efficiency

### 7.2 Impact
**Research Impact:**
1. Challenges the assumption that large batches are necessary for contrastive learning
2. Opens new directions for efficient vision-language pre-training
3. Makes multimodal pre-training more accessible

**Practical Impact:**
1. Enables training on fewer GPUs
2. Faster experimentation cycles
3. Lower computational costs
4. Broader accessibility to researchers

### 7.3 Recommended Use Cases
**SigLIP is recommended for:**
1. Zero-shot image classification tasks
2. Image-text retrieval applications
3. Vision-language model pre-training with limited compute
4. Fine-tuning for downstream multimodal tasks
5. Resource-constrained training environments

**CLIP may still be preferred for:**
1. Scenarios requiring maximum batch diversity
2. Very large-scale training (100B+ samples)
3. Specific downstream tasks where CLIP has been extensively validated
