# GPT-4 Technical Report

## 1. Core Contributions

### 1.1 Main Innovation
1. GPT-4 is a large-scale multimodal model capable of accepting image and text inputs and producing text outputs.
2. While less capable than humans in many real-world scenarios, GPT-4 exhibits human-level performance on various professional and academic benchmarks.
3. GPT-4 demonstrates improvements over GPT-3.5 across multiple evaluation tasks including professional exams, academic benchmarks, and multimodal reasoning tasks.
4. The model was trained using Reinforcement Learning from Human Feedback (RLHF) to align with human preferences and improve safety.

### 1.2 Technical Breakthroughs
1. Transformer-based architecture scaled to unprecedented size with improved training stability.
2. Multimodal capability allowing joint processing of vision and language inputs.
3. Enhanced reasoning capabilities demonstrated through performance on exams like Uniform Bar Exam (90th percentile), SAT (89th percentile on Math, 93rd percentile on Evidence-Based Reading and Writing), GRE Quantitative (80th percentile), and multiple AP exams.
4. Predictable scaling allowing performance prediction on specific tasks based on smaller model runs.
5. RLHF post-training for improved alignment, factuality, and reduced hallucinations.

## 2. Model Architecture

### 2.1 Overall Structure
GPT-4 is built on a Transformer-based architecture with the following characteristics:
1. Autoregressive language model using standard decoder-only Transformer architecture.
2. Pre-trained on large-scale internet data and proprietary datasets.
3. Post-trained using RLHF with both multiple-choice and free-response questions.
4. Multimodal capability with vision encoder integrated into the language model.

### 2.2 Architecture Details

#### 2.2.1 Vision Encoder
The technical report does not provide explicit details about the vision encoder architecture. Based on the multimodal capabilities described:
1. The model accepts images as input alongside text.
2. Vision processing is integrated with the language model to enable joint reasoning.
3. The encoder type, number of layers, and specific dimensions are not disclosed in the technical report.

#### 2.2.2 Language Model
1. Decoder-only Transformer architecture (standard GPT architecture).
2. Specific architectural parameters (number of layers, hidden dimensions, attention heads) are not disclosed.
3. The model size is significantly larger than GPT-3.5.
4. Uses next-token prediction objective during pre-training.

#### 2.2.3 Multimodal Fusion
1. The model processes interleaved sequences of text and images.
2. Vision and language representations are fused within the Transformer architecture.
3. Specific fusion mechanism details are not provided in the technical report.
4. The model can handle multiple images within a single input sequence.

### 2.3 Model Capacity
Due to competitive and safety considerations, the technical report does not disclose:
1. Exact model size (number of parameters).
2. Architecture details (layers, hidden dimensions, attention heads).
3. Training compute budget.
4. Dataset composition and size.

Estimated characteristics based on performance:
1. Parameter count: Estimated in the range of 1 trillion+ parameters (not confirmed).
2. Training data: Significantly larger than GPT-3's training dataset.
3. Context length: Supports extended context windows (specific length not disclosed).

## 3. Training Details

### 3.1 Pre-training

#### 3.1.1 Training Data
1. Pre-trained on publicly available internet data and licensed proprietary data.
2. Data includes both text and images for multimodal learning.
3. Contamination analysis performed to ensure evaluation benchmark integrity.
4. Filtering applied to reduce harmful content and improve data quality.
5. Specific dataset composition, size, and mixing ratios are not disclosed.

#### 3.1.2 Training Infrastructure
1. Large-scale distributed training infrastructure developed by OpenAI.
2. Training conducted on Azure AI supercomputing infrastructure.
3. Custom distributed training framework optimizing for stability and efficiency.
4. Infrastructure designed to handle unprecedented model scale.

#### 3.1.3 Training Objective
1. Standard next-token prediction objective for language modeling.
2. Joint training on text and image data for multimodal capability.
3. Predictable scaling approach allowing performance forecasting from smaller model runs.

### 3.2 Post-training with RLHF

#### 3.2.1 RLHF Process
1. Reward model trained on human preference data.
2. Multiple rounds of RLHF applied to refine model behavior.
3. Training data includes both multiple-choice exam questions and free-response evaluations.
4. Human labelers provided feedback on model outputs for alignment.

#### 3.2.2 RLHF Training Data
1. Exam questions from various professional and academic domains.
2. Multiple-choice questions with gold standard answers.
3. Free-response questions graded by qualified human experts.
4. Examples span domains including law, mathematics, science, history, and language.

#### 3.2.3 Safety Mitigations
1. Additional safety reward signal incorporated during RLHF.
2. Rule-Based Reward Models (RBRMs) for handling specific safety categories.
3. Training to refuse harmful requests while maintaining helpfulness.
4. Model Cards and System Cards document safety evaluations.

### 3.3 Hyperparameters

The technical report does not disclose specific hyperparameters. General training configuration:
1. Learning rate: Optimized schedule (specific values not disclosed).
2. Batch size: Large batch sizes enabled by distributed training (exact values not disclosed).
3. Training duration: Trained until convergence on held-out validation set.
4. Optimizer: AdamW or similar (not explicitly stated).
5. Mixed precision training: Likely employed for efficiency (not confirmed).

### 3.4 Predictable Scaling

1. OpenAI developed infrastructure for predicting final model performance from smaller training runs.
2. Scaling laws allow forecasting of loss on specific tasks.
3. This methodology enables efficient experimentation and model design.
4. Predictions were validated by measuring final GPT-4 performance.

## 4. Experimental Results

### 4.1 Academic and Professional Exams

#### 4.1.1 Professional Exams
1. Uniform Bar Exam: GPT-4 scored in the 90th percentile (GPT-3.5: 10th percentile).
2. LSAT: GPT-4 at 88th percentile (GPT-3.5: 40th percentile).
3. GRE Quantitative: 80th percentile (GPT-3.5: 25th percentile).
4. GRE Verbal: 99th percentile (GPT-3.5: 63rd percentile).
5. GRE Writing: 54th percentile (GPT-3.5: 54th percentile).

#### 4.1.2 AP Exams
Strong performance across multiple AP subjects:
1. AP Art History: 86th percentile (5/5 score).
2. AP Biology: 85th percentile (5/5 score).
3. AP Calculus BC: 43rd percentile (4/5 score).
4. AP Chemistry: 71st percentile (4/5 score).
5. AP English Language and Composition: 91st percentile (5/5 score).
6. AP English Literature: 100th percentile (5/5 score).
7. AP Environmental Science: 91st percentile (5/5 score).
8. AP Macroeconomics: 84th percentile (5/5 score).
9. AP Microeconomics: 82nd percentile (5/5 score).
10. AP Physics 2: 66th percentile (4/5 score).
11. AP Psychology: 100th percentile (5/5 score).
12. AP Statistics: 85th percentile (5/5 score).
13. AP US Government: 88th percentile (5/5 score).
14. AP US History: 100th percentile (5/5 score).
15. AP World History: 87th percentile (5/5 score).

### 4.2 Academic Benchmarks

#### 4.2.1 Language Understanding
1. MMLU (Massive Multitask Language Understanding): 86.4% (GPT-3.5: 70.0%).
2. HellaSwag: 95.3% (GPT-3.5: 85.5%).
3. AI2 Reasoning Challenge (ARC): 96.3% (GPT-3.5: 85.2%).
4. WinoGrande: 87.5% (GPT-3.5: 81.6%).

#### 4.2.2 Mathematical Reasoning
1. GSM-8K (grade school math): 92.0% (GPT-3.5: 57.1%).
2. MATH benchmark: Substantial improvements over GPT-3.5.

#### 4.2.3 Coding
1. HumanEval: 67.0% (GPT-3.5: 48.1%).
2. Codeforces rating: Approximately 392 (below median competitive programmer).

#### 4.2.4 Reading Comprehension
1. DROP (reading comprehension): 80.9 F1 score (GPT-3.5: 64.1).

### 4.3 Multimodal Performance

#### 4.3.1 Vision-Language Tasks
GPT-4 demonstrates strong multimodal reasoning capabilities:
1. Can process charts, diagrams, and photographs for reasoning tasks.
2. Handles exam questions requiring visual understanding (e.g., AP exams with diagrams).
3. Examples include chart reasoning, diagram interpretation, and image description.
4. Demonstrates understanding of memes, visual jokes, and complex visual content.

#### 4.3.2 Exam Performance with Vision
Multiple AP and standardized exams tested with visual content:
1. Performance maintained or improved when visual content is included.
2. Successfully processes mathematical diagrams, scientific illustrations, and historical images.

### 4.4 Safety and Alignment

#### 4.4.1 Improved Safety
Compared to GPT-3.5, GPT-4 demonstrates:
1. 82% reduction in responding to disallowed content requests.
2. 29% increase in factual responses on internal evaluations.
3. Better refusal behavior for harmful requests.

#### 4.4.2 Limitations
Despite improvements, GPT-4 still exhibits:
1. Hallucinations and factual errors.
2. Reasoning errors on complex problems.
3. Potential for generating harmful content if jailbroken.
4. Biases present in training data.
5. Limited knowledge cutoff (training data ends in September 2021).

### 4.5 Contamination Analysis

1. Contamination checking performed on all evaluation benchmarks.
2. For most exams, contamination has minimal impact on results.
3. Some benchmarks show small performance degradation when contaminated examples are removed.
4. Overall, contamination is not a substantive confounder for reported results.

## 5. Model Capabilities and Limitations

### 5.1 Capabilities

#### 5.1.1 Reasoning
1. Strong logical reasoning on professional and academic tasks.
2. Multi-step mathematical problem solving.
3. Legal reasoning and case analysis.
4. Scientific reasoning across multiple domains.

#### 5.1.2 Language Understanding
1. Multilingual capabilities (57 languages tested on MMLU).
2. Nuanced understanding of context and intent.
3. Complex instruction following.
4. Code generation and debugging.

#### 5.1.3 Multimodal Understanding
1. Joint reasoning over text and images.
2. Visual question answering.
3. Chart and diagram interpretation.
4. Document understanding (e.g., reading paper pages).

### 5.2 Limitations

#### 5.2.1 Reliability
1. Still produces factually incorrect information.
2. Can make reasoning errors, especially on complex problems.
3. Confidence calibration is imperfect (may be confident when wrong).
4. Knowledge cutoff limits awareness of recent events.

#### 5.2.2 Safety Concerns
1. Can still generate harmful content with adversarial prompts.
2. Potential for misuse in disinformation, hacking, or other malicious applications.
3. May exhibit biases from training data.
4. Can be manipulated through prompt engineering.

#### 5.2.3 Capability Limitations
1. Struggles with very long context reasoning.
2. May have difficulty with highly specialized domain knowledge.
3. Limited ability to verify its own outputs.
4. Cannot learn or update from conversations (stateless).

## 6. Predictable Scaling Analysis

### 6.1 Methodology
1. OpenAI developed infrastructure to predict GPT-4 performance from smaller model runs.
2. Training on 1/10,000th of compute budget enables loss prediction on held-out tasks.
3. Scaling laws extrapolate from small-scale experiments to final model performance.

### 6.2 Results
1. Final GPT-4 loss accurately predicted from small-scale runs.
2. Specific capability predictions on HumanEval and MMLU closely matched actual performance.
3. Demonstrates maturity of OpenAI's training methodology and infrastructure.

## 7. System Card and Safety

### 7.1 Safety Evaluations
The GPT-4 System Card provides detailed safety evaluations including:
1. Adversarial testing with domain experts.
2. Red teaming for safety vulnerabilities.
3. Bias and fairness evaluations.
4. Evaluation of potential for misuse.

### 7.2 Mitigations
1. RLHF with safety-focused reward signals.
2. Rule-Based Reward Models for specific categories.
3. Monitoring and intervention systems for deployment.
4. Usage policies and content filtering.

## 8. Conclusion

GPT-4 represents a significant advancement in multimodal AI systems, demonstrating human-level performance on numerous professional and academic benchmarks. The model's architecture, training methodology, and post-training alignment enable strong capabilities across language understanding, reasoning, and vision-language tasks.

Key achievements include:
1. Multimodal capability with joint vision-language reasoning.
2. Top-tier performance on professional exams (90th percentile on Uniform Bar Exam).
3. Improved safety and alignment through RLHF.
4. Predictable scaling enabling efficient model development.

Despite these advances, GPT-4 retains limitations including hallucinations, reasoning errors, and safety vulnerabilities. Continued research and careful deployment practices are necessary to maximize benefits while mitigating risks.

The technical report demonstrates OpenAI's commitment to transparency while balancing competitive and safety considerations. Future work will likely focus on further scaling, improved alignment, and enhanced reliability.
