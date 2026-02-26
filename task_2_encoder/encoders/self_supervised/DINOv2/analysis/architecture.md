# DINOv2: Learning Robust Visual Features without Supervision

## 1. Core Contributions

### 1.1 Main Innovations
1. First self-supervised learning work that closes the performance gap with weakly-supervised alternatives across a wide range of benchmarks without fine-tuning
2. Large-scale curated dataset (LVD-142M) constructed from 1.3 billion uncurated images through automated pipeline
3. Technical improvements in training recipe including modified loss functions, efficient implementation, and model distillation
4. Visual features that are compatible with simple classifiers like linear layers, making multimodal information readily available

### 1.2 Key Technical Breakthroughs
1. Self-distillation mechanism with student-teacher architecture for robust feature learning
2. Improved training stability and efficiency through technical refinements over DINO v1
3. Demonstrates strong performance across image-level and dense prediction tasks
4. Features exhibit understanding of object parts and scene geometry regardless of image domains

## 2. Model Architecture

### 2.1 Overall Structure
DINOv2 employs a Vision Transformer (ViT) architecture with self-distillation training mechanism consisting of:
1. Student network: Processes augmented views of input images
2. Teacher network: Exponential moving average (EMA) of student network with momentum value in [0.994, 1.0] following cosine schedule
3. Self-supervised training without any labels

### 2.2 Network Variants

#### 2.2.1 DINOv2-S (Small)
- Architecture: ViT-S/14
- Embedding dimension: 384
- Number of heads: 6
- Number of blocks: 12
- FFN layer: MLP
- Patch size: 14x14
- Training batch size: 2048

#### 2.2.2 DINOv2-B (Base)
- Architecture: ViT-B/14
- Embedding dimension: 768
- Number of heads: 12
- Number of blocks: 18
- FFN layer: MLP
- Patch size: 14x14
- Training batch size: 2048

#### 2.2.3 DINOv2-L (Large)
- Architecture: ViT-L/14
- Embedding dimension: 1024
- Number of heads: 16
- Number of blocks: 24
- FFN layer: MLP
- Patch size: 14x14
- Training batch size: 2048

#### 2.2.4 DINOv2-g (Giant)
- Architecture: ViT-g/14
- Embedding dimension: 1536
- Number of heads: 24
- Number of blocks: 40
- FFN layer: SwiGLU
- Patch size: 14x14
- Training batch size: 3072
- Note: Trained from scratch, not distilled

### 2.3 Architecture Components

#### 2.3.1 Patch Embedding
- Input images divided into patches of size 14x14 pixels
- Each patch linearly embedded into the model's embedding dimension
- Position encodings added to patch embeddings

#### 2.3.2 Transformer Blocks
- Standard transformer architecture with self-attention mechanism
- Multi-head self-attention (MHSA)
- Feed-forward network (FFN):
  - Smaller models (S/B/L): MLP layers
  - Giant model (g): SwiGLU activation function

#### 2.3.3 Output Features
- Class token (CLS token) used for image-level tasks
- All patch tokens available for dense prediction tasks
- Features compatible with linear classifiers

## 3. Self-Supervised Learning Mechanism

### 3.1 Self-Distillation Framework

#### 3.1.1 Student-Teacher Architecture
1. Student network processes augmented views of images
2. Teacher network is EMA of student parameters
3. No labeled data required for training
4. Teacher provides targets for student to match

#### 3.1.2 Training Objective
- Student learns to predict teacher's output on different augmented views
- Distillation loss encourages consistency across views
- KoLeo regularization applied with weight 0.1 between class tokens within GPU (no cross-GPU communication)

### 3.2 Data Augmentation
- Multiple augmented views of each image created
- Student and teacher process different augmentations
- Encourages learning invariant representations

### 3.3 EMA Update Strategy
- Teacher initialized with same state as student
- Teacher is exponential moving average of student
- Momentum value in [0.994, 1.0] following cosine schedule
- Updated at end of every training step

## 4. Training Details

### 4.1 Dataset: LVD-142M

#### 4.1.1 Dataset Construction
1. Started with 1.3 billion uncurated images
2. Self-deduplication using cosine similarity >0.6
3. Extracted connected components using k-NN graph
4. Kept one representative per component
5. Result: 1.1 billion self-deduplicated images

#### 4.1.2 Relative Deduplication
- Further reduced redundancy relative to train/test splits
- Applied stricter similarity threshold >0.45
- Identified duplicate components relative to evaluation datasets
- Discarded images entirely if they matched evaluation sets
- Final dataset: 744M images after relative deduplication
- Dataset name: LVD-142M (142,199,386 images total after retrieval augmentation)

#### 4.1.3 Dataset Composition
The LVD-142M dataset includes diverse tasks and domains:

**Classification Tasks:**
- ImageNet-22k: 14,197,086 images (sample retrieval: 56,788,344)
- ImageNet-1k: 1,281,167 images (sample retrieval: 40,997,344)
- Caltech 101: 3,030 images (cluster retrieval: 2,630,000 -> 1,000,000)
- CUB-200-2011: 5,994 images (cluster retrieval: 1,300,000 -> 1,000,000)
- DTD: 1,880 images (cluster retrieval: 1,580,000 -> 1,000,000)
- FGVC-Aircraft: 3,334 images (cluster retrieval: 1,170,000 -> 1,000,000)
- Flowers-102: 1,020 images (cluster retrieval: 1,060,000 -> 1,000,000)
- Food-101: 75,750 images (cluster retrieval: 21,670,000 -> 1,000,000)
- Oxford IIIT Pet: 3,680 images (cluster retrieval: 2,750,000 -> 1,000,000)
- Stanford Cars: 8,144 images (cluster retrieval: 7,220,000 -> 1,000,000)
- SUN397: 19,850 images (cluster retrieval: 18,950,000 -> 1,000,000)
- Pascal VOC 2007: 2,501 images (cluster retrieval: 1,010,000 -> 1,000,000)

**Segmentation Tasks:**
- ADE20K: 20,210 images (cluster retrieval: 20,720,000 -> 1,000,000)
- Cityscapes: 2,975 images (cluster retrieval: 1,390,000 -> 1,000,000)
- Pascal VOC 2012 (seg.): 1,464 images (cluster retrieval: 10,140,000 -> 1,000,000)

**Depth Estimation:**
- Mapillary SLS: 1,434,262 images (as is)
- KITTI: 23,158 images (cluster retrieval: 3,700,000 -> 1,000,000)
- NYU Depth V2: 24,231 images (cluster retrieval: 10,850,000 -> 1,000,000)
- SUN RGB-D: 4,829 images (cluster retrieval: 4,870,000 -> 1,000,000)

**Retrieval Tasks:**
- Google Landmarks v2: 1,580,470 images (sample retrieval: 6,321,880)
- AmslerTime: 1,231 images (cluster retrieval: 830,000)
- Met Museum: 397,121 images (cluster retrieval: 62,860,000 -> 1,000,000)
- Revisiting Oxford: 4,993 images (cluster retrieval: 3,680,000 -> 1,000,000)
- Revisiting Paris: 6,322 images (cluster retrieval: 3,660,000 -> 1,000,000)

Total dataset size: 142,199,386 images covering diverse domains

#### 4.1.4 Retrieval Augmentation
Two approaches for dataset augmentation:
1. Sample-based retrieval: For datasets larger than 1M images, collect k=4 nearest neighbors per image (used for Google Landmarks v2, k=32 for ImageNet-22k)
2. Cluster-based retrieval: For smaller datasets, cluster into 100,000 separate clusters, pick 10,000 images per cluster, restrict to maximum 1M images

### 4.2 Training Configuration

#### 4.2.1 Distilled Models (S/B/L)
- Optimizer: AdamW
- Training iterations: 625k iterations
- Initial LayerScale value: 1e-5
- Weight decay cosine schedule: 0.04 to 0.2
- Learning rate warmup: 100k iterations
- Learning rate: 1e-3 (S/B/L)
- Teacher momentum cosine schedule: 0.994 to 1.0
- Drop rate: 0 (no dropout)
- Batch size: 2048

#### 4.2.2 Giant Model (from scratch)
- Architecture: ViT-L/14 modified to ViT-g/14
- Optimizer: AdamW
- Training iterations: 625k iterations
- Initial LayerScale value: 1e-5
- Weight decay cosine schedule: 0.04 to 0.2
- Learning rate warmup: 100k iterations
- Learning rate: 3.5e-4
- Teacher momentum cosine schedule: 0.994 to 1.0
- Drop rate: 0.4 (stochastic depth)
- Batch size: 3072
- FFN layer: SwiGLU activation

#### 4.2.3 Precision and Hardware
- Training precision: float16 (mixed precision)
- DINO heads use float32 gradients
- Requires significant GPU resources (estimated 625k iterations)

### 4.3 High-Resolution Adaptation
- Initialize model with pretrained weights
- Train for 10k iterations with same procedure as original pretraining
- All schedules compressed to fit in 10k iterations
- Base learning rate reduced
- All other hyperparameters kept the same

### 4.4 Technical Improvements over DINO v1
1. Modified loss functions for better training stability
2. Efficient implementation for large-scale training
3. KoLeo regularization for class tokens (weight 0.1, within GPU only)
4. Improved teacher update strategy with cosine momentum schedule
5. Model distillation from larger to smaller variants
6. Better data curation pipeline

## 5. Distillation Process

### 5.1 Knowledge Distillation Strategy
1. Train largest model (ViT-g) from scratch
2. Use trained ViT-g as teacher to distill smaller models (ViT-L, ViT-B, ViT-S)
3. Distilled models benefit from knowledge of larger teacher
4. All distilled models use same training recipe (625k iterations)

### 5.2 Distillation Benefits
1. Smaller models achieve better performance through distillation
2. More efficient training compared to training from scratch
3. Knowledge transfer from larger model scales
4. Consistent improvements across model sizes

## 6. Dense Prediction Capabilities

### 6.1 Feature Extraction for Dense Tasks
1. Extract all patch token features (not just class token)
2. Each patch represents 14x14 pixel region
3. Features encode local visual information
4. Compatible with various dense prediction heads

### 6.2 Supported Dense Tasks
1. Semantic segmentation (ADE20K, Cityscapes, Pascal VOC)
2. Depth estimation (KITTI, NYU Depth V2, SUN RGB-D, Mapillary SLS)
3. Instance segmentation
4. Object detection

### 6.3 Dense Prediction Performance
1. Strong performance without fine-tuning backbone
2. Features capture object parts and boundaries
3. Scene geometry understanding across diverse domains
4. Competitive with or exceeding weakly-supervised alternatives

## 7. Evaluation and Performance

### 7.1 Linear Probing Evaluation
Training parameters:
- Optimizer: SGD
- Iterations: 12,500
- Data augmentation: random-resized-crop
- Learning rate grid search: {0.0001, 0.0002, 0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5}
- Output layers: {1, 4}
- Token concatenation: {yes, no} for average-pooled tokens
- Report highest accuracy on validation set

### 7.2 Key Performance Factors
1. Improved training recipe with hyperparameter tuning (Table 1)
2. Larger model scale with improved results regardless of training data (Figure 4)
3. Larger dataset (Figure 4)
4. Efficient distillation process with smaller models benefiting from larger ViT-g teacher (Figure 5)

### 7.3 Computational Efficiency
1. Features compatible with simple linear classifiers
2. No need for fine-tuning in many applications
3. Single pre-training serves multiple downstream tasks
4. Efficient inference with ViT architecture

## 8. Comparison with DINO v1

### 8.1 Improvements in DINOv2
1. Larger and better curated training dataset (LVD-142M vs smaller uncurated data)
2. Modified training recipe with improved stability
3. Larger model variants (up to ViT-g with 1.5B parameters)
4. Better performance on dense prediction tasks
5. Knowledge distillation from giant model to smaller variants
6. Improved efficiency through technical refinements

### 8.2 Retained Core Concepts
1. Self-supervised learning through self-distillation
2. Student-teacher architecture with EMA updates
3. Vision Transformer backbone
4. No supervision or labels required

## 9. Carbon Footprint and Sustainability

### 9.1 Training Carbon Footprint
- Single ViT-g pre-training: 3.7 tons CO2eq (22k GPU-hours)
- Finetuning on ImageNet-1k: 0.5 tons CO2eq (1k GPU-hours)
- Estimated total project footprint: 0.5k to 1k tCO2eq (200k GPU-days)
- Comparison: OpenCLIP ViT-L requires 22.4 MWh, OpenCLIP ViT-G requires 118.9 MWh (10x more carbon emission for text-guided models)

### 9.2 Efficiency Considerations
- Self-supervised models more carbon efficient than text-guided alternatives
- Training only visual encoder (no text encoder in parallel)
- Consider carbon footprint when deciding between self-supervised vs text-guided training

## 10. Applications and Use Cases

### 10.1 Image-Level Tasks
1. Image classification on various datasets
2. Image retrieval across domains
3. Transfer learning to new domains
4. Zero-shot and few-shot recognition

### 10.2 Dense Prediction Tasks
1. Semantic segmentation for scene understanding
2. Depth estimation for 3D perception
3. Instance segmentation and object detection
4. Fine-grained spatial reasoning

### 10.3 Multimodal Integration
1. Features compatible with language-enabled AI systems
2. Can process visual features as if they were word tokens
3. Enables grounding AI systems in visual perception
4. Future work: Language-enabled AI processing visual features

## 11. Future Directions

### 11.1 Planned Extensions
1. Scaling to larger models and datasets (instruction emergence in large language models)
2. Leveraging features for language-enabled AI systems
3. Training multimodal systems using visual features as tokens
4. Extracting required information to ground AI systems

### 11.2 Emerging Properties
1. Understanding of object parts at larger scales
2. Scene geometry reasoning regardless of image domain
3. More properties expected to emerge with increased scale
4. Akin to instruction emergence in large language models
