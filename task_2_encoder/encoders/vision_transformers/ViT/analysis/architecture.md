# Vision Transformer (ViT) Architecture Analysis

## 1. Core Architecture Specifications

### 1.1 Model Variants
The paper presents three primary ViT configurations:

1. **ViT-Base (ViT-B/16)**
   - Layers: 12
   - Hidden dimension (D): 768
   - MLP dimension: 3072
   - Attention heads: 12
   - Patch size: 16×16
   - Parameters: 86M

2. **ViT-Large (ViT-L/16)**
   - Layers: 24
   - Hidden dimension (D): 1024
   - MLP dimension: 4096
   - Attention heads: 16
   - Patch size: 16×16
   - Parameters: 307M

3. **ViT-Huge (ViT-H/14)**
   - Layers: 32
   - Hidden dimension (D): 1280
   - MLP dimension: 5120
   - Attention heads: 16
   - Patch size: 14×14
   - Parameters: 632M

### 1.2 Input Specifications
- Input image size: 224×224 (standard), 384×384 (higher resolution fine-tuning)
- Patch size: 16×16 (ViT-B/16, ViT-L/16) or 14×14 (ViT-H/14)
- Number of patches (N): 196 for 224×224 with 16×16 patches, 256 for 224×224 with 14×14 patches
- Sequence length: N + 1 (patches + class token)

## 2. Patch Embedding Mechanism

### 2.1 Patch Extraction and Linear Projection
The image is divided into fixed-size non-overlapping patches:

1. **Patch Creation**
   - Input image: x ∈ R^(H×W×C)
   - Patch size: (P, P)
   - Number of patches: N = HW/P²
   - Flattened patches: x_p ∈ R^(N×(P²·C))

2. **Linear Projection**
   - Trainable linear projection matrix: E ∈ R^((P²·C)×D)
   - Projects each flattened patch to D dimensions
   - For 16×16 patches with 3 channels: maps from 768 (16×16×3) to D dimensions

### 2.2 Class Token
- Learnable embedding: x_class ∈ R^D
- Prepended to sequence of patch embeddings
- Position 0 in the sequence
- Used as image representation for classification (following BERT's [class] token)

### 2.3 Dimensional Flow
- Input: 224×224×3 image
- Patches: 196 patches of 16×16×3 = 768 dimensions each
- After projection: 196 patches × D dimensions
- With class token: (196 + 1) × D = 197 × D

## 3. Position Encoding Strategy

### 3.1 Learnable Position Embeddings
- Standard learnable 1D position embeddings
- Position embedding matrix: E_pos ∈ R^((N+1)×D)
- Added to patch embeddings: z_0 = [x_class; x_p^1E; x_p^2E; ...; x_p^NE] + E_pos

### 3.2 Position Embedding Design Choices
The paper experimented with different position encoding approaches:

1. **1D Position Embeddings** (chosen approach)
   - Treat patches as a 1D sequence
   - Learnable parameters
   - Simple and effective

2. **2D Position Embeddings** (alternative tested)
   - Explicit 2D spatial structure
   - Separate embeddings for x and y coordinates
   - No significant performance improvement observed

3. **No Position Embeddings** (ablation)
   - Results in degraded performance
   - Demonstrates importance of positional information

### 3.3 Position Embedding Properties
- Initialized randomly and learned during training
- Can interpolate for different image resolutions during fine-tuning
- 2D interpolation used when transferring to higher resolution images

## 4. Transformer Encoder Blocks

### 4.1 Standard Transformer Architecture
The ViT uses the standard Transformer encoder architecture from "Attention is All You Need":

**Layer Structure:**
```
z_0 = [x_class; x_1^pE; ...; x_N^pE] + E_pos
z'_l = MSA(LN(z_{l-1})) + z_{l-1}    (l = 1...L)
z_l = MLP(LN(z'_l)) + z'_l            (l = 1...L)
y = LN(z_L^0)
```

### 4.2 Multi-Head Self-Attention (MSA)

1. **Attention Mechanism**
   - Query, Key, Value projections: Q = z·W_Q, K = z·W_K, V = z·W_V
   - Attention weights: A = softmax(QK^T / √d_k)
   - Output: SA(z) = A·V
   - Number of heads: 12 (Base), 16 (Large/Huge)

2. **Head Dimension**
   - Head dimension (d_k): D / num_heads
   - ViT-Base: 768 / 12 = 64 per head
   - ViT-Large: 1024 / 16 = 64 per head
   - ViT-Huge: 1280 / 16 = 80 per head

3. **Multi-Head Processing**
   - Parallel attention operations across heads
   - Concatenation of head outputs
   - Linear projection to D dimensions

### 4.3 MLP (Feed-Forward Network)

1. **Architecture**
   - Two-layer feed-forward network
   - First layer: Linear(D → MLP_dim) + GELU activation
   - Second layer: Linear(MLP_dim → D)
   - MLP expansion ratio: 4× (MLP_dim = 4×D)

2. **Dimensions**
   - ViT-Base: 768 → 3072 → 768
   - ViT-Large: 1024 → 4096 → 1024
   - ViT-Huge: 1280 → 5120 → 1280

### 4.4 Layer Normalization (LN)
- Applied before each block (pre-norm architecture)
- Normalizes across the D dimensions
- Learnable scale and shift parameters

### 4.5 Residual Connections
- Skip connections around both MSA and MLP blocks
- Facilitates gradient flow in deep networks
- Standard addition operation

## 5. Classification Head

### 5.1 MLP Head
- Extracts class token representation: z_L^0
- Applies layer normalization
- Single linear layer for classification: Linear(D → num_classes)

### 5.2 Pre-training vs Fine-tuning
1. **Pre-training**
   - MLP head with one hidden layer during pre-training
   - Hidden layer size: 2048 (mentioned for JFT-300M pre-training)

2. **Fine-tuning**
   - Single linear layer attached
   - Zero-initialized for transfer learning

## 6. Training Details

### 6.1 Pre-training Configuration

**Optimizer:**
- Adam optimizer with β_1 = 0.9, β_2 = 0.999
- Batch size: 4096
- Weight decay: 0.1
- Gradient clipping at global norm 1

**Learning Rate Schedule:**
- Linear warmup over 10,000 steps
- Linear decay after warmup
- Base learning rate: varies by dataset and model size

**Regularization:**
- Dropout: 0.1 applied after attention and MLP layers
- No dropout for ViT-Huge due to strong regularization from large dataset

### 6.2 Pre-training Datasets

1. **ImageNet (ILSVRC-2012)**
   - 1.3M images
   - 1000 classes
   - Used as baseline comparison

2. **ImageNet-21k**
   - 14M images
   - 21,843 classes
   - Medium-scale pre-training

3. **JFT-300M**
   - 303M high-resolution images
   - 18,291 classes
   - Large-scale pre-training
   - Best results achieved with this dataset

### 6.3 Fine-tuning Configuration

**Resolution Adjustment:**
- Pre-train at 224×224 resolution
- Fine-tune at higher resolution: 384×384 or 512×512
- Position embeddings interpolated using 2D interpolation

**Optimizer:**
- SGD with momentum 0.9
- Batch size: 512
- Learning rate schedule: cosine decay
- No weight decay during fine-tuning

**Training Duration:**
- Varies by dataset: 20,000 steps typical for ImageNet fine-tuning

### 6.4 Data Augmentation
- Standard augmentation during pre-training
- RandAugment used during fine-tuning for improved performance

## 7. Hybrid Architecture Variant

### 7.1 CNN-Transformer Hybrid
An alternative variant uses CNN feature maps as input:

1. **CNN Feature Extraction**
   - ResNet50 backbone (typically)
   - Extract intermediate feature maps (e.g., from stage 4)
   - Feature map size: 14×14 with various channels

2. **Patch Embedding from CNN Features**
   - Treat each 1×1 spatial position as a patch
   - Project feature channels to D dimensions
   - Number of patches: 196 (for 14×14 feature map)

3. **Transformer Processing**
   - Same transformer encoder architecture
   - Process CNN-extracted patches
   - Combines inductive bias of CNNs with Transformer scalability

### 7.2 Hybrid Performance
- Performs similarly to pure ViT with sufficient data
- Slight advantage at smaller dataset scales
- ViT catches up and exceeds hybrid with larger pre-training datasets

## 8. Key Design Insights

### 8.1 Minimal Inductive Bias
- ViT relies on pure attention mechanism
- Minimal 2D structure assumptions (only in patch extraction)
- Translation equivariance and locality not built-in (unlike CNNs)
- Learns spatial relationships from data

### 8.2 Scalability Properties
- Computational complexity: O(N²·D) per layer (quadratic in sequence length)
- Patch size trades off granularity vs. computation:
  - Smaller patches (14×14): more patches, higher accuracy, more computation
  - Larger patches (16×16): fewer patches, lower accuracy, less computation
  - Larger patches (32×32): significantly reduced computation but lower accuracy

### 8.3 Data Requirements
- Requires large-scale pre-training to be competitive
- With ImageNet-only training: underperforms ResNets
- With ImageNet-21k pre-training: competitive with ResNets
- With JFT-300M pre-training: exceeds ResNet performance
- Demonstrates better scaling properties than CNNs as data increases

### 8.4 Transfer Learning Performance
- Excellent transfer learning capabilities after large-scale pre-training
- Fine-tunes efficiently on downstream tasks
- Achieves state-of-the-art results on multiple benchmarks:
  - ImageNet: 88.55% top-1 accuracy (ViT-H/14)
  - ImageNet ReaL: 90.72%
  - CIFAR-100: 94.55%
  - Oxford-IIIT Pets: 97.56%
  - Various other benchmarks

## 9. Computational Considerations

### 9.1 Training Cost
- ViT-Base/16: ~8,000 TPUv3-core-days for JFT-300M pre-training
- ViT-Large/16: ~25,000 TPUv3-core-days
- ViT-Huge/14: ~48,000 TPUv3-core-days

### 9.2 Inference Efficiency
- Throughput measured in images/sec/core
- ViT models are more efficient than ResNet at similar accuracy
- Lower theoretical FLOPs at high accuracy regimes

### 9.3 Memory Requirements
- Memory scales with:
  - Sequence length: O(N)
  - Attention computation: O(N²)
  - Batch size and model dimension

## 10. Attention Pattern Analysis

### 10.1 Learned Attention Patterns
The paper analyzes attention weights to understand what ViT learns:

1. **Early Layers**
   - Some heads attend to local neighborhoods (CNN-like)
   - Other heads have global attention patterns
   - Mix of local and global dependencies

2. **Deeper Layers**
   - Increasingly global attention patterns
   - Semantically meaningful groupings
   - Attention distance increases with depth

3. **Position Embeddings**
   - Learn to encode 2D spatial structure
   - Similar positions have similar embeddings
   - Demonstrates learned understanding of image topology

### 10.2 Class Token Attention
- Attends to informative image regions
- Attention patterns vary across heads
- Some heads focus on object regions
- Others capture broader context

## 11. Architecture Comparison with CNNs

### 11.1 Key Differences

**Vision Transformer:**
- Global receptive field from layer 1
- Quadratic complexity in sequence length
- Requires large-scale pre-training
- Better scaling with data
- Minimal inductive bias

**Convolutional Neural Networks:**
- Local receptive field (grows with depth)
- Linear complexity in image size
- Works well with smaller datasets
- Translation equivariance built-in
- Strong inductive bias for vision

### 11.2 Performance Characteristics
- ViT exceeds CNN performance with sufficient pre-training data
- ViT is more sample-efficient during transfer learning
- ViT shows better compute-accuracy tradeoffs at high accuracy
- CNNs more suitable for small-data regimes

## 12. Implementation Details

### 12.1 Framework
- Implemented in JAX/Flax
- Uses Cloud TPUs for training
- Efficient attention implementations

### 12.2 Numerical Precision
- Mixed precision training (bfloat16)
- Maintains numerical stability with layer normalization

### 12.3 Initialization
- Position embeddings: initialized from N(0, 0.02)
- Patch projection: initialized as per standard practice
- Class token: initialized from N(0, 0.02)
- Layer weights: standard Xavier/Kaiming initialization

## 13. Summary Statistics

### 13.1 ViT-Base/16 Complete Specification
- Input: 224×224×3 → 196 patches of 16×16×3
- Patch embedding: 768 → 768
- Sequence: 197×768 (196 patches + 1 class token)
- Transformer layers: 12
- Per layer:
  - Multi-head attention: 12 heads, 64 dims per head
  - MLP: 768 → 3072 → 768
  - Layer norm: 768 dims
- Output: 768-dim class token representation → num_classes

### 13.2 Parameter Breakdown (ViT-Base)
- Patch embedding projection: ~590K parameters
- Position embeddings: ~151K parameters
- Transformer blocks: ~85M parameters
- Classification head: ~768K parameters
- Total: ~86M parameters

### 13.3 Computational Cost (ViT-Base at 224×224)
- Patch embedding: 0.3 GFLOPs
- Transformer blocks: ~16 GFLOPs
- Total: ~17 GFLOPs per forward pass
