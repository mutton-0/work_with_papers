# [Knowledge] 大模型训练流程与技术

## 目录

1. [训练流程概述](#训练流程概述)
2. [数据准备与预处理](#数据准备与预处理)
3. [预训练策略](#预训练策略)
4. [监督微调 (SFT)](#监督微调)
5. [PEFT方法](#peft方法)
6. [强化学习后训练](#强化学习后训练)
7. [分布式训练](#分布式训练)
8. [训练优化技巧](#训练优化技巧)
9. [评估与验证](#评估与验证)

---

## 训练流程概述

### 标准训练Pipeline

```
数据准备
  ↓
预训练 (Pre-training)
  ↓
监督微调 (SFT)
  ↓
强化学习 (RL/RLHF)
  ↓
评估部署
```

### 各阶段对比

| 阶段 | 数据量 | 目标 | 计算开销 | 关键技术 |
|------|--------|------|---------|----------|
| **预训练** | TB级 | 学习通用知识 | 极大 | 分布式训练,混合精度 |
| **微调** | GB-TB级 | 适配下游任务 | 大 | PEFT, LoRA |
| **RL** | 百万样本 | 对齐人类偏好 | 中 | PPO, GRPO |
| **推理** | - | 生成输出 | 小-中 | 量化,KV cache |

### 训练成本估算

**GPT-3规模模型** (175B参数):
- 硬件: 1024 × A100 (80GB)
- 时间: 1-2个月
- 电力: ~$5M
- 总成本: ~$10-20M

**LLaMA-7B规模**:
- 硬件: 64 × A100
- 时间: 1-2周
- 成本: ~$100-200K

---

## 数据准备与预处理

### 数据来源

#### 1. 网络爬取数据

**Common Crawl**:
- 规模: PB级网页数据
- 处理: 去重、过滤、清洗

**处理Pipeline**:
```python
def process_common_crawl(raw_text):
    # 1. 语言检测
    if not is_target_language(raw_text):
        return None

    # 2. 质量过滤
    if quality_score(raw_text) < threshold:
        return None

    # 3. 去重
    if is_duplicate(raw_text):
        return None

    # 4. 清洗
    cleaned = remove_html_tags(raw_text)
    cleaned = fix_unicode_errors(cleaned)
    cleaned = remove_bad_words(cleaned)

    return cleaned
```

**质量评分**:

$$Q(d) = w_1 \cdot L(d) + w_2 \cdot P(d) + w_3 \cdot D(d)$$

其中:
- $$L(d)$$: 文档长度得分
- $$P(d)$$: 困惑度得分 (用预训练小模型评估)
- $$D(d)$$: 多样性得分

#### 2. 学术数据

**ArXiv**: 学术论文
- LaTeX转文本
- 提取摘要、正文

**Books**: 图书数据
- Gutenberg Project
- 版权图书扫描

**Code**: 代码数据
- GitHub
- StackOverflow

#### 3. 多模态数据

**图文对**:
- LAION-5B: 58亿图文对
- COYO-700M: 7亿图文对

**视频数据**:
- WebVid: 1000万视频-文本对
- HowTo100M: 1.3亿视频片段

### 数据清洗

#### 去重

**MinHash + LSH**:

```python
from datasketch import MinHash, MinHashLSH

def deduplicate_documents(docs, threshold=0.8):
    lsh = MinHashLSH(threshold=threshold, num_perm=128)

    # 建立索引
    for i, doc in enumerate(docs):
        m = MinHash(num_perm=128)
        for word in doc.split():
            m.update(word.encode('utf8'))
        lsh.insert(f"doc_{i}", m)

    # 查找重复
    duplicates = set()
    for i, doc in enumerate(docs):
        m = MinHash(num_perm=128)
        for word in doc.split():
            m.update(word.encode('utf8'))

        results = lsh.query(m)
        if len(results) > 1:  # 找到重复
            for dup_id in results:
                if dup_id != f"doc_{i}":
                    duplicates.add(dup_id)

    # 移除重复
    clean_docs = [doc for i, doc in enumerate(docs) if f"doc_{i}" not in duplicates]
    return clean_docs
```

#### 过滤低质量文本

**基于规则**:
```python
def is_low_quality(text):
    # 过短
    if len(text) < 100:
        return True

    # 平均词长异常
    avg_word_len = sum(len(w) for w in text.split()) / len(text.split())
    if avg_word_len < 3 or avg_word_len > 10:
        return True

    # 标点比例过高
    punct_ratio = sum(c in string.punctuation for c in text) / len(text)
    if punct_ratio > 0.3:
        return True

    # 重复行过多
    lines = text.split('\n')
    if len(set(lines)) / len(lines) < 0.5:
        return True

    return False
```

**基于模型** (Gopher过滤器):

```python
# 用小模型(如GPT-2)计算困惑度
def perplexity_filter(text, model, threshold=1000):
    inputs = tokenizer(text, return_tensors="pt")
    with torch.no_grad():
        outputs = model(**inputs, labels=inputs["input_ids"])
        perplexity = torch.exp(outputs.loss)

    return perplexity < threshold
```

### Tokenization

#### BPE (Byte-Pair Encoding)

```python
from tokenizers import Tokenizer, models, trainers

def train_bpe_tokenizer(texts, vocab_size=32000):
    # 初始化
    tokenizer = Tokenizer(models.BPE())

    # 训练
    trainer = trainers.BpeTrainer(
        vocab_size=vocab_size,
        min_frequency=2,
        special_tokens=["<pad>", "<s>", "</s>", "<unk>", "<mask>"]
    )

    tokenizer.train_from_iterator(texts, trainer=trainer)

    return tokenizer
```

**BPE合并规则**:

初始: 字符级
$$\text{vocab} = \{\text{'a'}, \text{'b'}, \text{'c'}, \ldots\}$$

迭代合并最频繁的pair:
$$\text{vocab} \leftarrow \text{vocab} \cup \{\text{最频繁的bigram}\}$$

示例:
```
初始: ['l', 'o', 'w', '▁', 'l', 'o', 'w', 'e', 's', 't']
第1步: ['lo', 'w', '▁', 'lo', 'w', 'e', 's', 't']  # 合并'l'+'o'
第2步: ['low', '▁', 'low', 'e', 's', 't']        # 合并'lo'+'w'
第3步: ['low', '▁', 'low', 'est']               # 合并'e'+'s'+'t'
```

#### SentencePiece (Unigram LM)

```python
import sentencepiece as spm

# 训练
spm.SentencePieceTrainer.train(
    input='corpus.txt',
    model_prefix='tokenizer',
    vocab_size=32000,
    model_type='unigram',  # 或'bpe'
    character_coverage=0.9995
)

# 加载
sp = spm.SentencePieceProcessor(model_file='tokenizer.model')

# 编码
tokens = sp.encode('This is a test', out_type=str)
print(tokens)  # ['▁This', '▁is', '▁a', '▁test']

# 解码
text = sp.decode(tokens)
```

### 数据格式

#### 预训练数据格式

**HuggingFace Datasets**:
```python
from datasets import load_dataset

dataset = load_dataset("json", data_files="train.jsonl")

# 格式: {"text": "文本内容..."}
```

**Packed Sequences** (提高效率):

```python
def pack_sequences(examples, max_length=2048):
    # 将多个短文档拼接到max_length
    buffer = []
    packed = []

    for text in examples:
        tokens = tokenizer(text)['input_ids']
        buffer.extend(tokens)

        while len(buffer) >= max_length:
            packed.append(buffer[:max_length])
            buffer = buffer[max_length:]

    return packed
```

#### 微调数据格式

**Instruction Format**:
```json
{
    "instruction": "将下面的句子翻译成英文",
    "input": "今天天气很好。",
    "output": "The weather is very good today."
}
```

**Conversation Format**:
```json
{
    "conversations": [
        {"from": "human", "value": "你好"},
        {"from": "gpt", "value": "你好!有什么可以帮助你的吗?"},
        {"from": "human", "value": "介绍一下Python"},
        {"from": "gpt", "value": "Python是一种..."}
    ]
}
```

**ShareGPT Format**:
```json
{
    "conversations": [
        {"role": "user", "content": "你好"},
        {"role": "assistant", "content": "你好!"}
    ]
}
```

---

## 预训练策略

### 训练目标

#### 1. Causal Language Modeling (CLM)

标准的自回归语言模型训练。

**损失函数**:

$$\mathcal{L}_{\text{CLM}} = -\sum_{t=1}^{T} \log P(x_t | x_{<t})$$

```python
def clm_loss(logits, labels):
    # logits: [B, T, vocab_size]
    # labels: [B, T]

    shift_logits = logits[:, :-1, :].contiguous()
    shift_labels = labels[:, 1:].contiguous()

    loss = F.cross_entropy(
        shift_logits.view(-1, shift_logits.size(-1)),
        shift_labels.view(-1),
        ignore_index=-100
    )

    return loss
```

**训练代码**:
```python
for batch in dataloader:
    input_ids = batch['input_ids']  # [B, T]

    outputs = model(input_ids, labels=input_ids)
    loss = outputs.loss

    loss.backward()
    optimizer.step()
    optimizer.zero_grad()
```

#### 2. Masked Language Modeling (MLM)

BERT风格的训练 (用于encoder-only模型)。

**损失函数**:

$$\mathcal{L}_{\text{MLM}} = -\sum_{t \in \mathcal{M}} \log P(x_t | x_{\backslash \mathcal{M}})$$

其中$$\mathcal{M}$$是被mask的位置集合。

```python
def mlm_loss(inputs, model, mask_ratio=0.15):
    # 随机mask
    labels = inputs.clone()
    probability_matrix = torch.full(labels.shape, mask_ratio)
    masked_indices = torch.bernoulli(probability_matrix).bool()

    labels[~masked_indices] = -100  # 只计算masked token的loss

    # 80% 替换为[MASK]
    # 10% 替换为随机token
    # 10% 保持不变
    indices_replaced = torch.bernoulli(torch.full(labels.shape, 0.8)).bool() & masked_indices
    inputs[indices_replaced] = tokenizer.mask_token_id

    indices_random = torch.bernoulli(torch.full(labels.shape, 0.5)).bool() & masked_indices & ~indices_replaced
    random_words = torch.randint(len(tokenizer), labels.shape, dtype=torch.long)
    inputs[indices_random] = random_words[indices_random]

    # 前向传播
    outputs = model(inputs, labels=labels)
    return outputs.loss
```

### 训练配置

#### 超参数

**GPT-3 规模** (175B):
```python
config = {
    # 模型
    "n_layers": 96,
    "n_heads": 96,
    "d_model": 12288,
    "d_ff": 49152,
    "vocab_size": 50257,

    # 训练
    "batch_size": 3200000,  # tokens per batch
    "learning_rate": 0.6e-4,
    "weight_decay": 0.1,
    "grad_clip": 1.0,

    # 优化器
    "adam_beta1": 0.9,
    "adam_beta2": 0.95,
    "adam_epsilon": 1e-8,

    # 学习率schedule
    "warmup_steps": 375e6 // 3200000,  # 375M tokens
    "lr_decay": "cosine",

    # 训练步数
    "total_steps": 300e9 // 3200000,  # 300B tokens
}
```

**LLaMA-7B**:
```python
config = {
    # 模型
    "n_layers": 32,
    "n_heads": 32,
    "d_model": 4096,
    "d_ff": 11008,
    "vocab_size": 32000,

    # 训练
    "batch_size": 4000000,  # 4M tokens
    "learning_rate": 3e-4,
    "weight_decay": 0.1,

    # 数据
    "total_tokens": 1e12,  # 1T tokens
}
```

#### 学习率Schedule

**Cosine Decay with Warmup**:

$$\eta_t = \eta_{\min} + \frac{1}{2}(\eta_{\max} - \eta_{\min}) \left(1 + \cos\left(\frac{t - t_{\text{warmup}}}{T - t_{\text{warmup}}} \pi\right)\right)$$

```python
def get_cosine_schedule_with_warmup(optimizer, num_warmup_steps, num_training_steps):
    def lr_lambda(current_step):
        if current_step < num_warmup_steps:
            # Linear warmup
            return float(current_step) / float(max(1, num_warmup_steps))
        # Cosine decay
        progress = float(current_step - num_warmup_steps) / float(max(1, num_training_steps - num_warmup_steps))
        return max(0.0, 0.5 * (1.0 + math.cos(math.pi * progress)))

    return LambdaLR(optimizer, lr_lambda)
```

**Inverse Sqrt**:

$$\eta_t = \eta_{\max} \cdot \min\left(t^{-0.5}, t \cdot t_{\text{warmup}}^{-1.5}\right)$$

### 混合精度训练

#### FP16训练

```python
from torch.cuda.amp import autocast, GradScaler

scaler = GradScaler()

for batch in dataloader:
    optimizer.zero_grad()

    # 前向传播用FP16
    with autocast():
        outputs = model(**batch)
        loss = outputs.loss

    # 反向传播
    scaler.scale(loss).backward()

    # 梯度裁剪
    scaler.unscale_(optimizer)
    torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)

    # 更新参数
    scaler.step(optimizer)
    scaler.update()
```

#### BF16训练

更稳定,动态范围更大。

```python
model = model.to(torch.bfloat16)

for batch in dataloader:
    batch = {k: v.to(torch.bfloat16) for k, v in batch.items()}

    outputs = model(**batch)
    loss = outputs.loss

    loss.backward()
    optimizer.step()
```

---

## 监督微调

### SFT数据构建

#### 高质量数据收集

**人工标注**:
- 雇佣标注员编写高质量response
- 成本: $0.1-1 per sample

**模型蒸馏**:
```python
# 用强模型(GPT-4)生成弱模型训练数据
def generate_sft_data(instructions, teacher_model):
    sft_data = []

    for instruction in instructions:
        response = teacher_model.generate(instruction)
        sft_data.append({
            "instruction": instruction,
            "output": response
        })

    return sft_data
```

**Self-Instruct**:
```python
# 模型自我生成instruction
seed_tasks = ["翻译", "摘要", "问答"]

for task in seed_tasks:
    # 生成新instruction
    new_instruction = model.generate(f"生成一个关于{task}的新任务:")

    # 生成response
    response = model.generate(new_instruction)

    sft_data.append({
        "instruction": new_instruction,
        "output": response
    })
```

#### 数据格式化

**Alpaca Format**:
```python
def format_alpaca(example):
    if example['input']:
        text = f"Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.\n\n### Instruction:\n{example['instruction']}\n\n### Input:\n{example['input']}\n\n### Response:\n{example['output']}"
    else:
        text = f"Below is an instruction that describes a task. Write a response that appropriately completes the request.\n\n### Instruction:\n{example['instruction']}\n\n### Response:\n{example['output']}"

    return text
```

### SFT训练

```python
from transformers import Trainer, TrainingArguments

# 加载预训练模型
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-2-7b")

# 准备数据
train_dataset = load_dataset("alpaca")
train_dataset = train_dataset.map(format_alpaca)

# 训练参数
training_args = TrainingArguments(
    output_dir="./llama-7b-alpaca",
    num_train_epochs=3,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=8,
    learning_rate=2e-5,
    warmup_steps=100,
    logging_steps=10,
    save_steps=500,
    evaluation_strategy="steps",
    eval_steps=500,
    fp16=True,
    deepspeed="ds_config.json"  # DeepSpeed配置
)

# 训练
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    data_collator=data_collator,
)

trainer.train()
```

### 多任务微调

同时在多个任务上训练。

```python
# 混合多个数据集
datasets = {
    "translation": load_dataset("wmt"),
    "summarization": load_dataset("cnn_dailymail"),
    "qa": load_dataset("squad")
}

# 添加任务前缀
def add_task_prefix(example, task_name):
    example['text'] = f"[{task_name}] {example['text']}"
    return example

mixed_dataset = concatenate_datasets([
    datasets['translation'].map(lambda x: add_task_prefix(x, 'TRANSLATE')),
    datasets['summarization'].map(lambda x: add_task_prefix(x, 'SUMMARIZE')),
    datasets['qa'].map(lambda x: add_task_prefix(x, 'QA'))
])

# 训练
trainer = Trainer(model=model, train_dataset=mixed_dataset, ...)
trainer.train()
```

---

## PEFT方法

### LoRA (Low-Rank Adaptation)

#### 原理

在预训练权重旁边添加低秩矩阵,只训练这些低秩矩阵。

$$W' = W + \Delta W = W + BA$$

其中:
- $$W \in \mathbb{R}^{d \times k}$$: 原始权重(冻结)
- $$B \in \mathbb{R}^{d \times r}$$, $$A \in \mathbb{R}^{r \times k}$$: 可训练低秩矩阵
- $$r \ll \min(d, k)$$: 秩(通常4-64)

**参数量减少**:

原始: $$d \times k$$
LoRA: $$r \times (d + k)$$

减少倍数: $$\frac{d \times k}{r \times (d + k)}$$

示例 (d=4096, k=4096, r=8):
- 原始: 16.7M
- LoRA: 65.5K
- 减少: **255倍**!

#### 实现

```python
import torch
import torch.nn as nn

class LoRALayer(nn.Module):
    def __init__(self, in_dim, out_dim, rank=8, alpha=16):
        super().__init__()
        self.rank = rank
        self.alpha = alpha

        # 冻结的原始权重
        self.weight = nn.Parameter(torch.randn(out_dim, in_dim), requires_grad=False)

        # 可训练的低秩矩阵
        self.lora_A = nn.Parameter(torch.randn(rank, in_dim))
        self.lora_B = nn.Parameter(torch.zeros(out_dim, rank))  # 初始化为0

        # Scaling factor
        self.scaling = self.alpha / self.rank

    def forward(self, x):
        # 原始输出
        base_out = F.linear(x, self.weight)

        # LoRA输出
        lora_out = F.linear(F.linear(x, self.lora_A), self.lora_B)

        return base_out + self.scaling * lora_out
```

**使用PEFT库**:
```python
from peft import LoraConfig, get_peft_model

model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-2-7b")

# LoRA配置
lora_config = LoraConfig(
    r=16,                                    # 秩
    lora_alpha=32,                           # scaling factor
    target_modules=["q_proj", "v_proj"],     # 应用LoRA的模块
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)

# 转换为LoRA模型
model = get_peft_model(model, lora_config)

print(model.print_trainable_parameters())
# trainable params: 4,194,304 || all params: 6,742,609,920 || trainable%: 0.062
```

#### 推理时合并

```python
# 合并LoRA权重到base model
model = model.merge_and_unload()

# 保存完整模型
model.save_pretrained("merged_model")
```

### QLoRA (Quantized LoRA)

进一步降低内存:量化base model到4-bit,只在FP16/BF16上训练LoRA。

```python
from transformers import BitsAndBytesConfig

# 4-bit量化配置
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",           # NormalFloat 4-bit
    bnb_4bit_use_double_quant=True,      # 嵌套量化
    bnb_4bit_compute_dtype=torch.bfloat16
)

# 加载量化模型
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b",
    quantization_config=bnb_config,
    device_map="auto"
)

# 应用LoRA
model = get_peft_model(model, lora_config)
```

**内存对比** (LLaMA-7B):
- Full Fine-tune: ~80GB
- LoRA: ~24GB
- **QLoRA**: ~12GB

可以在消费级GPU (RTX 4090 24GB)上训练7B模型!

### Adapter

在Transformer层之间插入小瓶颈层。

```python
class Adapter(nn.Module):
    def __init__(self, d_model, bottleneck_dim=64):
        super().__init__()
        self.down_proj = nn.Linear(d_model, bottleneck_dim)
        self.activation = nn.ReLU()
        self.up_proj = nn.Linear(bottleneck_dim, d_model)

    def forward(self, x):
        # x: [B, T, d_model]
        return x + self.up_proj(self.activation(self.down_proj(x)))

# 在Transformer中插入
class TransformerBlockWithAdapter(nn.Module):
    def __init__(self, d_model):
        super().__init__()
        self.attention = MultiHeadAttention(d_model)
        self.ffn = FeedForward(d_model)

        # 插入adapter
        self.adapter1 = Adapter(d_model)
        self.adapter2 = Adapter(d_model)

    def forward(self, x):
        x = self.attention(x)
        x = self.adapter1(x)  # 在attention后插入
        x = self.ffn(x)
        x = self.adapter2(x)  # 在FFN后插入
        return x
```

### Prefix Tuning

只训练连续的虚拟token前缀。

```python
class PrefixTuning(nn.Module):
    def __init__(self, n_prefix=20, d_model=4096, n_layers=32):
        super().__init__()

        # 每层都有自己的prefix
        self.prefix_embeddings = nn.Parameter(
            torch.randn(n_layers, n_prefix, d_model)
        )

    def forward(self, input_embeds, layer_idx):
        B = input_embeds.size(0)

        # 获取当前层的prefix
        prefix = self.prefix_embeddings[layer_idx].unsqueeze(0).expand(B, -1, -1)

        # 拼接到输入前面
        return torch.cat([prefix, input_embeds], dim=1)
```

### PEFT方法对比

| 方法 | 参数量 | 训练速度 | 推理速度 | 性能 | 适用场景 |
|------|--------|---------|---------|------|----------|
| **Full FT** | 100% | 慢 | 快 | 最好 | 数据充足 |
| **LoRA** | 0.1-1% | 快 | 快(合并后) | 很好 | **通用推荐** |
| **QLoRA** | 0.1-1% | 中 | 快(合并后) | 很好 | 显存受限 |
| **Adapter** | 0.5-2% | 中 | 慢(多层) | 好 | 多任务切换 |
| **Prefix** | 0.1-0.5% | 快 | 中(额外token) | 中 | 快速原型 |

---

## 强化学习后训练

### RLHF Pipeline

```
1. 收集人类偏好数据
   ↓
2. 训练Reward Model
   ↓
3. RL优化策略
   (PPO/GRPO)
```

### Reward Model训练

#### 收集偏好数据

对同一prompt,生成多个response,人类标注哪个更好。

```json
{
    "prompt": "解释什么是量子计算",
    "response_A": "量子计算利用量子叠加...",
    "response_B": "量子计算机很厉害",
    "preference": "A"  # A比B好
}
```

#### 训练Reward Model

```python
class RewardModel(nn.Module):
    def __init__(self, base_model):
        super().__init__()
        self.model = base_model
        self.value_head = nn.Linear(base_model.config.hidden_size, 1)

    def forward(self, input_ids):
        outputs = self.model(input_ids, output_hidden_states=True)
        hidden = outputs.hidden_states[-1][:, -1]  # 最后一个token
        reward = self.value_head(hidden).squeeze(-1)
        return reward

# 训练
def train_reward_model(model, dataset):
    for batch in dataset:
        # batch包含chosen和rejected两个response
        reward_chosen = model(batch['chosen_ids'])
        reward_rejected = model(batch['rejected_ids'])

        # 排序loss (Bradley-Terry model)
        loss = -F.logsigmoid(reward_chosen - reward_rejected).mean()

        loss.backward()
        optimizer.step()
```

**Bradley-Terry损失**:

$$\mathcal{L}_{\text{RM}} = -\mathbb{E}_{(x, y_w, y_l)} \left[ \log \sigma(r_\theta(x, y_w) - r_\theta(x, y_l)) \right]$$

其中:
- $$y_w$$: 偏好的response
- $$y_l$$: 不偏好的response
- $$r_\theta$$: Reward model

### PPO (Proximal Policy Optimization)

#### 算法流程

```python
def ppo_step(policy_model, reward_model, ref_model, prompts):
    # 1. 生成response
    responses = policy_model.generate(prompts)

    # 2. 计算reward
    rewards = reward_model(prompts, responses)

    # 3. 计算KL惩罚
    log_probs_policy = policy_model.get_log_probs(prompts, responses)
    log_probs_ref = ref_model.get_log_probs(prompts, responses)
    kl_penalty = (log_probs_policy - log_probs_ref).mean()

    # 4. 总reward
    total_reward = rewards - beta * kl_penalty

    # 5. 计算advantage
    advantages = compute_advantages(total_reward, values)

    # 6. PPO loss
    ratio = torch.exp(log_probs_policy - log_probs_old)
    surr1 = ratio * advantages
    surr2 = torch.clamp(ratio, 1 - epsilon, 1 + epsilon) * advantages
    policy_loss = -torch.min(surr1, surr2).mean()

    # 7. Value loss
    value_loss = F.mse_loss(values, returns)

    # 8. 总loss
    loss = policy_loss + value_coef * value_loss

    return loss
```

**PPO目标函数**:

$$\mathcal{L}^{\text{CLIP}}(\theta) = \mathbb{E}_t \left[ \min \left( r_t(\theta) \hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon) \hat{A}_t \right) \right]$$

其中:
- $$r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{\text{old}}}(a_t|s_t)}$$: importance ratio
- $$\hat{A}_t$$: advantage估计
- $$\epsilon$$: clip范围 (通常0.2)

**KL惩罚项**:

$$R_{\text{total}} = R_{\text{RM}} - \beta \cdot \mathbb{D}_{\text{KL}}(\pi_\theta \| \pi_{\text{ref}})$$

防止新策略偏离参考策略太远。

### GRPO (Group Relative Policy Optimization)

更简单的RL方法,适合VLA等生成式任务。

```python
def grpo_step(model, ref_model, prompts, num_samples=4):
    # 1. 对每个prompt采样多个response
    all_responses = []
    all_rewards = []

    for prompt in prompts:
        responses = [model.generate(prompt) for _ in range(num_samples)]
        rewards = [reward_model(prompt, r) for r in responses]

        all_responses.extend(responses)
        all_rewards.extend(rewards)

    # 2. 组内归一化reward
    rewards_tensor = torch.tensor(all_rewards).reshape(-1, num_samples)
    mean_reward = rewards_tensor.mean(dim=1, keepdim=True)
    std_reward = rewards_tensor.std(dim=1, keepdim=True)
    normalized_rewards = (rewards_tensor - mean_reward) / (std_reward + 1e-8)

    # 3. GRPO loss
    for i, (prompt, response, reward) in enumerate(zip(prompts_repeated, all_responses, normalized_rewards.flatten())):
        log_prob = model.get_log_prob(prompt, response)
        log_prob_ref = ref_model.get_log_prob(prompt, response)

        # Importance ratio
        ratio = torch.exp(log_prob - log_prob_ref)

        # GRPO objective
        loss = -torch.min(
            ratio * reward,
            torch.clamp(ratio, 1 - epsilon, 1 + epsilon) * reward
        )

        loss.backward()

    optimizer.step()
```

**GRPO优势**:
- 无需训练value network
- 无需advantage estimation
- 更稳定

### DPO (Direct Preference Optimization)

绕过Reward Model,直接从偏好数据优化策略。

**核心思想**: 将RLHF的两阶段合并为一阶段。

**损失函数**:

$$\mathcal{L}_{\text{DPO}} = -\mathbb{E}_{(x, y_w, y_l)} \left[ \log \sigma \left( \beta \log \frac{\pi_\theta(y_w|x)}{\pi_{\text{ref}}(y_w|x)} - \beta \log \frac{\pi_\theta(y_l|x)}{\pi_{\text{ref}}(y_l|x)} \right) \right]$$

```python
def dpo_loss(policy_model, ref_model, batch):
    # batch: {prompt, chosen, rejected}

    # 计算log probs
    log_pi_chosen = policy_model.get_log_prob(batch['prompt'], batch['chosen'])
    log_pi_rejected = policy_model.get_log_prob(batch['prompt'], batch['rejected'])

    log_ref_chosen = ref_model.get_log_prob(batch['prompt'], batch['chosen'])
    log_ref_rejected = ref_model.get_log_prob(batch['prompt'], batch['rejected'])

    # DPO loss
    logits = beta * ((log_pi_chosen - log_ref_chosen) - (log_pi_rejected - log_ref_rejected))
    loss = -F.logsigmoid(logits).mean()

    return loss
```

**DPO优势**:
- 无需训练reward model
- 更稳定,更简单
- 性能与PPO相当

---

## 分布式训练

### 数据并行 (Data Parallelism)

最简单的并行方式:每个GPU有完整模型副本,分割数据。

```python
from torch.nn.parallel import DistributedDataParallel as DDP

# 初始化进程组
dist.init_process_group("nccl")

# 创建模型并移动到GPU
model = MyModel().to(local_rank)
model = DDP(model, device_ids=[local_rank])

# 训练
for batch in dataloader:
    batch = batch.to(local_rank)
    outputs = model(batch)
    loss = outputs.loss
    loss.backward()

    # 梯度自动all-reduce
    optimizer.step()
```

**限制**: 模型必须能放入单个GPU。

### 模型并行 (Model Parallelism)

将模型切分到多个GPU。

#### Tensor Parallelism (Megatron-LM)

按维度切分权重矩阵。

```python
# 列并行
class ColumnParallelLinear(nn.Module):
    def __init__(self, in_features, out_features, world_size):
        super().__init__()
        self.out_features_per_partition = out_features // world_size
        self.weight = nn.Parameter(torch.randn(in_features, self.out_features_per_partition))

    def forward(self, x):
        # x: [B, T, in_features]
        output = F.linear(x, self.weight)  # [B, T, out_features/world_size]
        # All-gather across GPUs
        output = all_gather(output, dim=-1)  # [B, T, out_features]
        return output

# 行并行
class RowParallelLinear(nn.Module):
    def __init__(self, in_features, out_features, world_size):
        super().__init__()
        self.in_features_per_partition = in_features // world_size
        self.weight = nn.Parameter(torch.randn(self.in_features_per_partition, out_features))

    def forward(self, x):
        # x: [B, T, in_features] (已经all-gather过)
        # Split input across GPUs
        x_parallel = x[..., rank * self.in_features_per_partition:(rank + 1) * self.in_features_per_partition]

        output = F.linear(x_parallel, self.weight)  # [B, T, out_features]

        # All-reduce across GPUs
        output = all_reduce(output)
        return output
```

**MLP并行**:

$$\text{MLP}(x) = \text{GELU}(xW_1)W_2$$

切分$$W_1$$列,$$W_2$$行:

```
GPU0: [x] @ [W1_col0] = [h0]
GPU1: [x] @ [W1_col1] = [h1]
    ↓ All-gather
[h0, h1] = [h_full]
    ↓ 各GPU本地计算
GPU0: [h0] @ [W2_row0] = [out0]
GPU1: [h1] @ [W2_row1] = [out1]
    ↓ All-reduce (sum)
[out0 + out1] = [final_out]
```

**Attention并行**:

按head维度切分:

```python
# 每个GPU负责部分head
class ParallelAttention(nn.Module):
    def __init__(self, d_model, n_heads, world_size):
        self.n_heads_per_partition = n_heads // world_size
        self.d_head = d_model // n_heads

        self.q_proj = ColumnParallelLinear(d_model, d_model, world_size)
        self.k_proj = ColumnParallelLinear(d_model, d_model, world_size)
        self.v_proj = ColumnParallelLinear(d_model, d_model, world_size)
        self.o_proj = RowParallelLinear(d_model, d_model, world_size)
```

### Pipeline Parallelism

将模型按层切分到不同GPU,像流水线一样处理。

```python
# GPipe风格
class PipelineParallel(nn.Module):
    def __init__(self, layers, num_chunks=4):
        self.stages = split_layers(layers, num_gpus)
        self.num_chunks = num_chunks

    def forward(self, x):
        chunks = torch.chunk(x, self.num_chunks, dim=0)

        # Micro-batch pipeline
        for chunk in chunks:
            for stage_id, stage in enumerate(self.stages):
                chunk = stage(chunk).to(f"cuda:{stage_id+1}")

        return torch.cat(outputs, dim=0)
```

**Pipeline Bubbles**: 会有GPU空闲时间。

优化: **1F1B Schedule** (One Forward One Backward)

```
GPU0: F0 F1 F2 F3 B0 B1 B2 B3
GPU1:    F0 F1 F2 F3 B0 B1 B2 B3
GPU2:       F0 F1 F2 F3 B0 B1 B2 B3
GPU3:          F0 F1 F2 F3 B0 B1 B2 B3
```

### ZeRO (Zero Redundancy Optimizer)

**核心思想**: 分片优化器状态、梯度、参数。

**ZeRO-1**: 分片优化器状态 (内存减少4x)
**ZeRO-2**: 分片优化器状态+梯度 (内存减少8x)
**ZeRO-3**: 分片所有 (内存减少$$N_d$$x, $$N_d$$为数据并行度)

```json
// DeepSpeed ZeRO-3配置
{
    "zero_optimization": {
        "stage": 3,
        "offload_optimizer": {
            "device": "cpu",  // Offload到CPU
            "pin_memory": true
        },
        "offload_param": {
            "device": "cpu",
            "pin_memory": true
        },
        "overlap_comm": true,
        "contiguous_gradients": true,
        "sub_group_size": 1e9,
        "reduce_bucket_size": 5e8,
        "stage3_prefetch_bucket_size": 5e8,
        "stage3_param_persistence_threshold": 1e6
    }
}
```

**内存对比** (175B模型, FP16):
- 标准训练: 700GB (单GPU无法训练)
- ZeRO-1: 175GB
- ZeRO-2: 87.5GB
- **ZeRO-3 (64 GPUs)**: **11GB** (可在单GPU上训练!)

---

## 训练优化技巧

### 梯度累积

模拟大batch size。

```python
accumulation_steps = 8
optimizer.zero_grad()

for i, batch in enumerate(dataloader):
    loss = model(**batch).loss
    loss = loss / accumulation_steps  # 归一化
    loss.backward()

    if (i + 1) % accumulation_steps == 0:
        optimizer.step()
        optimizer.zero_grad()
```

### 梯度检查点 (Gradient Checkpointing)

牺牲计算换内存:不保存中间激活,反向时重新计算。

```python
from torch.utils.checkpoint import checkpoint

class TransformerBlock(nn.Module):
    def forward(self, x):
        if self.training and self.use_checkpoint:
            # 使用checkpoint
            x = checkpoint(self._forward, x)
        else:
            x = self._forward(x)
        return x

    def _forward(self, x):
        x = self.attention(x)
        x = self.ffn(x)
        return x
```

**内存节省**: 约50%, 计算增加20-30%。

### Flash Attention

优化attention计算,减少HBM访问。

```python
from flash_attn import flash_attn_func

def flash_attention(q, k, v):
    # q, k, v: [B, H, T, D]
    out = flash_attn_func(q, k, v, causal=True)
    return out
```

**性能提升**:
- 速度: 2-4x faster
- 内存: 5-20x less

### 激活重计算

只保存部分层的激活。

```python
# 每4层做一次checkpoint
for i, layer in enumerate(layers):
    if i % 4 == 0:
        x = checkpoint(layer, x)
    else:
        x = layer(x)
```

---

## 评估与验证

### 语言模型评估

#### Perplexity

$$\text{PPL} = \exp\left(-\frac{1}{N}\sum_{i=1}^{N} \log P(x_i | x_{<i})\right)$$

```python
def compute_perplexity(model, dataset):
    model.eval()
    total_loss = 0
    total_tokens = 0

    with torch.no_grad():
        for batch in dataset:
            outputs = model(**batch, labels=batch['input_ids'])
            total_loss += outputs.loss.item() * batch['input_ids'].size(1)
            total_tokens += batch['input_ids'].size(1)

    return math.exp(total_loss / total_tokens)
```

#### Downstream Tasks

**MMLU** (Massive Multitask Language Understanding):
- 57个任务
- 涵盖STEM、人文、社科

**HellaSwag**: 常识推理

**TruthfulQA**: 真实性评估

### VLA评估

**Success Rate**: 任务完成百分比

$$\text{SR} = \frac{\text{成功次数}}{\text{总尝试次数}}$$

**IQM** (Interquartile Mean): 去除极值

$$\text{IQM} = \frac{1}{0.5N} \sum_{i=0.25N}^{0.75N} r_i$$

### 训练监控

#### Weights & Biases

```python
import wandb

wandb.init(project="my-llm-training")

for step, batch in enumerate(dataloader):
    loss = model(**batch).loss
    loss.backward()
    optimizer.step()

    # 记录指标
    wandb.log({
        "loss": loss.item(),
        "learning_rate": scheduler.get_last_lr()[0],
        "grad_norm": get_grad_norm(model),
        "step": step
    })
```

#### TensorBoard

```python
from torch.utils.tensorboard import SummaryWriter

writer = SummaryWriter()

for step, batch in enumerate(dataloader):
    loss = model(**batch).loss
    writer.add_scalar("Loss/train", loss.item(), step)
    writer.add_scalar("LR", scheduler.get_last_lr()[0], step)
```

---

## 参考资源

### 论文

1. **GPT-3**: [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165)
2. **LLaMA**: [LLaMA: Open and Efficient Foundation Language Models](https://arxiv.org/abs/2302.13971)
3. **LoRA**: [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685)
4. **QLoRA**: [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314)
5. **InstructGPT**: [Training language models to follow instructions](https://arxiv.org/abs/2203.02155)
6. **Megatron-LM**: [Efficient Large-Scale Language Model Training](https://arxiv.org/abs/1909.08053)
7. **DeepSpeed**: [ZeRO: Memory Optimizations Toward Training Trillion Parameter Models](https://arxiv.org/abs/1910.02054)

### 工具与框架

- [DeepSpeed](https://github.com/microsoft/DeepSpeed): 分布式训练框架
- [PEFT](https://github.com/huggingface/peft): 参数高效微调库
- [Megatron-LM](https://github.com/NVIDIA/Megatron-LM): NVIDIA分布式训练
- [Transformers](https://github.com/huggingface/transformers): HuggingFace模型库
- [TRL](https://github.com/huggingface/trl): RLHF训练库

---

**文档生成时间**: 2025-02-25
**版本**: v1.0
**覆盖范围**: 预训练、微调、PEFT、RL、分布式训练
