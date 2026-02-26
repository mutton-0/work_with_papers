# CLIP: Learning Transferable Visual Models From Natural Language Supervision

## 1. Overview and Core Contributions

### 1.1 Main Innovation
1. Pre-training image encoders using natural language supervision at scale (400M image-text pairs)
2. Contrastive learning framework that jointly trains vision and text encoders
3. Zero-shot transfer capabilities to downstream tasks by converting them to image-text matching problems
4. Demonstrates that learning from natural language supervision is more efficient than traditional supervised learning

### 1.2 Technical Breakthrough
1. Scales contrastive learning to 400 million (image, text) pairs collected from the internet
2. Achieves competitive performance with task-specific supervised models without any dataset-specific training
3. Demonstrates remarkable robustness and distribution shift capabilities
4. Enables flexible zero-shot classification by using arbitrary text descriptions as class labels

## 2. Model Architecture

### 2.1 Overall Structure
CLIP consists of two encoders trained jointly using contrastive learning:
1. Image Encoder: Encodes images into a fixed-dimensional embedding space
2. Text Encoder: Encodes text into the same embedding space
3. Cosine similarity matching between image and text embeddings

### 2.2 Image Encoder Architectures

#### 2.2.1 ResNet-based Models
1. **ResNet-50 (RN50)**
   - Modified ResNet-50 with attention pooling mechanism
   - Attention pooling: single layer of multi-head QKV attention
   - Query: global average-pooled image features
   - Keys and Values: spatial grid of image features
   - Output dimension: 1024

2. **ResNet-101 (RN101)**
   - Similar architecture to RN50 but deeper
   - Output dimension: 512

3. **Modified ResNet-50x4, RN50x16, RN50x64**
   - Width scaled versions following EfficientNet-style compound scaling
   - RN50x64: Largest ResNet variant
   - Uses antialiased rect-2 blur pooling
   - Output dimensions vary by model size

#### 2.2.2 Vision Transformer (ViT) Models
1. **ViT-B/32**
   - Base model with 32x32 patch size
   - 12 Transformer layers
   - Width: 768
   - Heads: 12
   - Parameters: 88M
   - Output dimension: 512

2. **ViT-B/16**
   - Base model with 16x16 patch size (higher resolution)
   - 12 Transformer layers
   - Width: 768
   - Heads: 12
   - Output dimension: 512

3. **ViT-L/14**
   - Large model with 14x14 patch size
   - 24 Transformer layers
   - Width: 1024
   - Heads: 16
   - Parameters: 304M
   - Output dimension: 768

4. **ViT-L/14@336px**
   - Same as ViT-L/14 but fine-tuned at 336x336 resolution
   - Higher computational cost but improved performance

#### 2.2.3 Vision Transformer Modifications
1. Additional layer normalization applied to combined patch and position embeddings before the Transformer
2. Uses slightly different initialization scheme
3. Projection layer maps from final hidden state to embedding space

### 2.3 Text Encoder Architecture

#### 2.3.1 Transformer-based Text Encoder
1. **Architecture**: Transformer decoder with causal masking (similar to GPT-2)
   - 12 Transformer layers (for most models)
   - Context length: 77 tokens
   - Vocabulary size: 49,408
   - Width: 512
   - Heads: 8

2. **Tokenization**:
   - Byte Pair Encoding (BPE) with 49,408 vocabulary size
   - Lowercased text input
   - Context length limited to 77 tokens

3. **Output Representation**:
   - Features from highest layer at [EOS] token position
   - Layer normalization applied
   - Linear projection to multi-modal embedding space
   - Output dimension: matches image encoder output (512 or 768 depending on model)

### 2.4 Multi-Modal Embedding Space

1. **Dimensionality**:
   - Standard models: 512-dimensional embedding
   - ViT-L/14: 768-dimensional embedding
   - RN50: 1024-dimensional embedding (projected to 512)

2. **Normalization**:
   - Both image and text embeddings are L2 normalized
   - Enables cosine similarity computation

3. **Temperature Parameter**:
   - Learned temperature parameter τ initialized to 0.07
   - Used to scale logits in contrastive loss

## 3. Contrastive Learning Framework

### 3.1 Training Objective

#### 3.1.1 Contrastive Loss (InfoNCE)
1. Given N (image, text) pairs in a batch
2. Compute pairwise cosine similarities: N × N matrix
3. For each image: maximize similarity with correct text, minimize with other N-1 texts
4. For each text: maximize similarity with correct image, minimize with other N-1 images
5. Symmetric cross-entropy loss over both directions

#### 3.1.2 Mathematical Formulation
```
Similarity matrix: S[i,j] = cos(I_i, T_j) / τ
Image-to-text loss: -log(exp(S[i,i]) / Σ_j exp(S[i,j]))
Text-to-image loss: -log(exp(S[i,i]) / Σ_i exp(S[i,j]))
Total loss: (Image-to-text loss + Text-to-image loss) / 2
```

### 3.2 Image-Text Alignment Strategy

#### 3.2.1 Contrastive Pre-training
1. Learns joint embedding space for images and text
2. Positive pairs (matched image-text) pulled together
3. Negative pairs (mismatched) pushed apart
4. Enables zero-shot transfer by matching images to text prompts

#### 3.2.2 Prompt Engineering
1. Uses prompt templates to improve zero-shot performance
2. Example: "A photo of a {class}" instead of just "{class}"
3. Ensemble predictions over multiple prompt templates
4. Context-specific prompts for different datasets

## 4. Training Data and Data Curation

### 4.1 Dataset Construction

#### 4.1.1 WebImageText (WIT)
1. **Scale**: 400 million (image, text) pairs
2. **Source**: Publicly available on the internet
3. **Collection Method**:
   - Search for (image, text) pairs where text is present as alt-text, titles, or descriptions
   - 500,000 queries used for data collection
   - Approximately 20,000 (image, text) pairs per query

#### 4.1.2 Data Filtering
1. Remove pairs where text is extremely common (low information content)
2. Keep pairs where text appears less than 100 times in dataset
3. Balance dataset by including up to 20,000 pairs per query
4. No additional data cleaning or filtering applied

#### 4.1.3 Language Distribution
1. Primarily English text
2. Some multilingual content included naturally
3. No explicit language filtering applied

### 4.2 Training Data Scale Comparison
1. **CLIP**: 400M image-text pairs
2. **Prior work (e.g., ALIGN)**: Similar scale (1.8B pairs)
3. **Traditional supervised datasets**:
   - ImageNet: 1.28M images
   - JFT-300M: 300M images
4. CLIP demonstrates that natural language supervision is more efficient than supervised learning

## 5. Training Details and Hyperparameters

### 5.1 Optimization

#### 5.1.1 Optimizer Settings
1. **Optimizer**: Adam
2. **Learning Rate**:
   - Base: 5e-4 for ResNet models
   - Base: 5e-4 for ViT models
   - Decayed using cosine schedule
3. **Weight Decay**: 0.2
4. **Batch Size**: 32,768
5. **Gradient Clipping**: Max norm of 1.0

#### 5.1.2 Training Schedule
1. **ResNet-50**: 32 epochs
2. **ResNet-101**: 32 epochs
3. **ViT-B/32**: 32 epochs
4. **ViT-B/16**: 32 epochs
5. **ViT-L/14**: 32 epochs
6. **ViT-L/14@336px**: Additional 32 epochs at higher resolution

### 5.2 Data Augmentation
1. **Random cropping**: Square crop from resized image
2. **Random horizontal flipping**: 50% probability
3. **No other augmentations**: Simple augmentation strategy
4. Images resized to 224x224 (or 336x336 for high-res models)

### 5.3 Mixed Precision Training
1. Mixed precision training with float16
2. Accelerates training and reduces memory usage
3. Essential for large batch sizes (32,768)

### 5.4 Computational Resources
1. **ViT-L/14**: Trained on 256 V100 GPUs for ~18 days
2. **ResNet-50**: More computationally efficient
3. Large-scale distributed training infrastructure required

## 6. Zero-Shot Transfer Capabilities

### 6.1 Zero-Shot Classification Mechanism

#### 6.1.1 Procedure
1. Encode all class names using text encoder with prompts
2. Encode test image using image encoder
3. Compute cosine similarities between image and all class embeddings
4. Select class with highest similarity as prediction

#### 6.1.2 Prompt Templates
Example templates used:
- "A photo of a {class}."
- "A blurry photo of a {class}."
- "A photo of the {class}."
- "A good photo of a {class}."
- Multiple templates ensembled for better performance

### 6.2 Performance on Standard Benchmarks

#### 6.2.1 ImageNet Zero-Shot
1. **ViT-L/14@336px**: 76.2% top-1 accuracy
2. **ViT-L/14**: 75.5% top-1 accuracy
3. Competitive with ResNet-50 trained on ImageNet (76.2%)
4. No dataset-specific training required

#### 6.2.2 Distribution Shift Robustness
1. Strong performance on ImageNet variants:
   - ImageNet-V2
   - ImageNet-Sketch
   - ImageNet-A (adversarial)
   - ImageNet-R (renditions)
2. Outperforms supervised models on distribution shift
3. Gap between zero-shot CLIP and supervised models narrows on shifted distributions

#### 6.2.3 Other Benchmarks
1. **Object Classification**: CIFAR-10, CIFAR-100, Oxford Pets, etc.
2. **Action Recognition**: UCF101, Kinetics-700
3. **Geo-localization**: Country211
4. **OCR**: MNIST, SVHN
5. **Scene Recognition**: SUN397
6. Strong zero-shot performance across diverse tasks

### 6.3 Few-Shot Performance
1. Linear probe on frozen CLIP features outperforms training from scratch
2. Few-shot CLIP competitive with or better than few-shot BiT
3. Efficient adaptation with minimal labeled data

## 7. Key Findings and Analysis

### 7.1 Scaling Behavior
1. Performance improves log-linearly with compute
2. Larger models and longer training consistently improve performance
3. Efficient scaling compared to supervised learning

### 7.2 Robustness
1. CLIP models more robust to distribution shift than supervised models
2. "Effective robustness" gap smaller for CLIP
3. Natural language supervision provides better representation learning

### 7.3 Task Learning Curve
1. CLIP learns broad visual concepts early in training
2. Continues improving on specialized tasks with more training
3. Pretraining efficiency: 3x fewer samples needed vs supervised learning for same performance

### 7.4 Limitations
1. Zero-shot performance still below fully supervised on some tasks
2. Struggles with fine-grained classification (car models, flower species)
3. Poor performance on abstract/systematic tasks (counting objects)
4. Limited on tasks outside natural image distribution
5. Text encoder capacity may be limiting factor

## 8. Architecture Comparison

### 8.1 ResNet vs Vision Transformer
1. **Compute Efficiency**:
   - ResNet-50 more efficient at lower compute budgets
   - ViT becomes more efficient at larger scales
   - ViT-L/14 outperforms largest ResNet variants

2. **Performance**:
   - ViT-L/14@336px achieves best zero-shot performance (76.2%)
   - ViT models scale better with increased compute
   - ResNet models competitive at moderate scale

3. **Training Time**:
   - ResNet models train faster per epoch
   - ViT models require more compute but achieve better final performance

### 8.2 Model Selection Guidance
1. **For efficiency**: ResNet-50 or ViT-B/32
2. **For best performance**: ViT-L/14@336px
3. **For balance**: ViT-B/16 or RN50x16
4. Trade-off between compute budget and target performance

## 9. Technical Implementation Details

### 9.1 Image Encoder Specifics

#### 9.1.1 ResNet Modifications
1. Global average pooling replaced with attention pooling
2. Antialiased rectified linear units in larger models
3. Layer normalization used instead of batch normalization in some variants

#### 9.1.2 Vision Transformer Modifications
1. Additional layer norm before Transformer blocks
2. Different initialization scheme for stability
3. Projection from final hidden state to embedding space

### 9.2 Text Encoder Specifics
1. Causal masking prevents attending to future tokens
2. [EOS] token features used as text representation
3. Layer normalization before projection to embedding space

### 9.3 Training Stability
1. Mixed precision training essential
2. Gradient clipping prevents instability
3. Large batch size improves contrastive learning
4. Learning rate warmup over first 2000 steps

## 10. Deployment and Usage

### 10.1 Zero-Shot Inference
1. No fine-tuning required for new tasks
2. Simple API: encode images and text, compute similarity
3. Flexible: can change classes without retraining

### 10.2 Fine-Tuning Strategies
1. Linear probe on frozen features
2. Full fine-tuning on downstream tasks
3. Few-shot adaptation with minimal data

### 10.3 Model Availability
1. Multiple model sizes available for different compute budgets
2. Pre-trained weights released by OpenAI
3. Easy integration into existing pipelines

## 11. Summary of Key Parameters

### 11.1 Model Variants

| Model | Layers | Width | Patch Size | Params | Output Dim | Input Res |
|-------|--------|-------|------------|--------|------------|-----------|
| RN50 | 50 | - | - | ~38M | 1024→512 | 224x224 |
| RN101 | 101 | - | - | ~57M | 512 | 224x224 |
| RN50x4 | 50 | 4x | - | - | - | 288x288 |
| RN50x16 | 50 | 16x | - | - | - | 384x384 |
| RN50x64 | 50 | 64x | - | - | - | 448x448 |
| ViT-B/32 | 12 | 768 | 32x32 | 88M | 512 | 224x224 |
| ViT-B/16 | 12 | 768 | 16x16 | 88M | 512 | 224x224 |
| ViT-L/14 | 24 | 1024 | 14x14 | 304M | 768 | 224x224 |
| ViT-L/14@336 | 24 | 1024 | 14x14 | 304M | 768 | 336x336 |

### 11.2 Training Configuration

| Hyperparameter | Value |
|----------------|-------|
| Optimizer | Adam (β1=0.9, β2=0.98, ε=1e-6) |
| Learning Rate | 5e-4 |
| LR Schedule | Cosine decay |
| Weight Decay | 0.2 |
| Batch Size | 32,768 |
| Epochs | 32 |
| Gradient Clip | 1.0 |
| Temperature τ | 0.07 (learned) |
| Mixed Precision | float16 |
| Warmup Steps | 2,000 |

### 11.3 Text Encoder Configuration

| Parameter | Value |
|-----------|-------|
| Architecture | Transformer (causal) |
| Layers | 12 |
| Width | 512 |
| Heads | 8 |
| Context Length | 77 tokens |
| Vocabulary Size | 49,408 |
| Tokenization | BPE |
| Output | [EOS] token features |

## 12. Impact and Applications

### 12.1 Research Impact
1. Pioneered large-scale vision-language pre-training
2. Demonstrated effectiveness of natural language supervision
3. Inspired numerous follow-up works (ALIGN, Florence, etc.)
4. Established contrastive learning as key paradigm

### 12.2 Practical Applications
1. Zero-shot image classification
2. Image-text retrieval
3. Visual question answering
4. Content moderation
5. Multi-modal search engines
6. Foundation for generative models (DALL-E, Stable Diffusion)

### 12.3 Limitations and Future Directions
1. Improving fine-grained recognition capabilities
2. Handling out-of-distribution data better
3. Reducing computational requirements
4. Extending to video and other modalities
5. Addressing biases in training data
6. Improving systematic reasoning capabilities
