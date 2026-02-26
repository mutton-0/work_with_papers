"""
ViT (Vision Transformer) - Usage Examples
Paper: An Image is Worth 16x16 Words (arXiv:2010.11929)
"""

import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image

# ===================================================================
# Example 1: Using Pre-trained ViT from timm library
# ===================================================================

def example_1_pretrained_vit():
    """Load and use a pre-trained ViT model"""
    import timm
    
    # Load pre-trained ViT-Base model
    model = timm.create_model('vit_base_patch16_224', pretrained=True)
    model.eval()
    
    # Prepare image transform
    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5])
    ])
    
    # Load and process image
    img = Image.open('example.jpg').convert('RGB')
    img_tensor = transform(img).unsqueeze(0)  # Add batch dimension
    
    # Forward pass
    with torch.no_grad():
        output = model(img_tensor)
    
    # Get top-5 predictions
    probs = torch.nn.functional.softmax(output, dim=1)
    top5_prob, top5_idx = torch.topk(probs, 5)
    
    print(f"Top-5 predictions:")
    for i in range(5):
        print(f"  {i+1}. Class {top5_idx[0][i]}: {top5_prob[0][i]:.4f}")

# ===================================================================
# Example 2: ViT Architecture from Scratch
# ===================================================================

class PatchEmbedding(nn.Module):
    """Split image into patches and embed them"""
    def __init__(self, img_size=224, patch_size=16, in_chans=3, embed_dim=768):
        super().__init__()
        self.img_size = img_size
        self.patch_size = patch_size
        self.num_patches = (img_size // patch_size) ** 2
        
        # Patch embedding: Conv2d is equivalent to splitting + linear projection
        self.proj = nn.Conv2d(in_chans, embed_dim, 
                             kernel_size=patch_size, stride=patch_size)
        
    def forward(self, x):
        # x: (B, C, H, W)
        B, C, H, W = x.shape
        x = self.proj(x)  # (B, embed_dim, H/P, W/P)
        x = x.flatten(2)  # (B, embed_dim, num_patches)
        x = x.transpose(1, 2)  # (B, num_patches, embed_dim)
        return x


class MultiHeadAttention(nn.Module):
    """Multi-Head Self-Attention"""
    def __init__(self, dim, num_heads=12, qkv_bias=False, attn_drop=0., proj_drop=0.):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = dim // num_heads
        self.scale = self.head_dim ** -0.5
        
        self.qkv = nn.Linear(dim, dim * 3, bias=qkv_bias)
        self.attn_drop = nn.Dropout(attn_drop)
        self.proj = nn.Linear(dim, dim)
        self.proj_drop = nn.Dropout(proj_drop)
        
    def forward(self, x):
        B, N, C = x.shape
        
        # Generate Q, K, V
        qkv = self.qkv(x).reshape(B, N, 3, self.num_heads, self.head_dim)
        qkv = qkv.permute(2, 0, 3, 1, 4)  # (3, B, num_heads, N, head_dim)
        q, k, v = qkv[0], qkv[1], qkv[2]
        
        # Scaled dot-product attention
        attn = (q @ k.transpose(-2, -1)) * self.scale  # (B, num_heads, N, N)
        attn = attn.softmax(dim=-1)
        attn = self.attn_drop(attn)
        
        # Apply attention to values
        x = (attn @ v).transpose(1, 2).reshape(B, N, C)
        x = self.proj(x)
        x = self.proj_drop(x)
        return x


class MLP(nn.Module):
    """MLP with GELU activation"""
    def __init__(self, in_features, hidden_features=None, out_features=None, drop=0.):
        super().__init__()
        out_features = out_features or in_features
        hidden_features = hidden_features or in_features
        
        self.fc1 = nn.Linear(in_features, hidden_features)
        self.act = nn.GELU()
        self.fc2 = nn.Linear(hidden_features, out_features)
        self.drop = nn.Dropout(drop)
        
    def forward(self, x):
        x = self.fc1(x)
        x = self.act(x)
        x = self.drop(x)
        x = self.fc2(x)
        x = self.drop(x)
        return x


class TransformerBlock(nn.Module):
    """Transformer Encoder Block"""
    def __init__(self, dim, num_heads, mlp_ratio=4., qkv_bias=False, drop=0., attn_drop=0.):
        super().__init__()
        self.norm1 = nn.LayerNorm(dim)
        self.attn = MultiHeadAttention(dim, num_heads, qkv_bias, attn_drop, drop)
        self.norm2 = nn.LayerNorm(dim)
        self.mlp = MLP(dim, int(dim * mlp_ratio), drop=drop)
        
    def forward(self, x):
        # Pre-norm architecture
        x = x + self.attn(self.norm1(x))
        x = x + self.mlp(self.norm2(x))
        return x


class VisionTransformer(nn.Module):
    """Vision Transformer (ViT)"""
    def __init__(self, img_size=224, patch_size=16, in_chans=3, num_classes=1000,
                 embed_dim=768, depth=12, num_heads=12, mlp_ratio=4., qkv_bias=True,
                 drop_rate=0., attn_drop_rate=0.):
        super().__init__()
        self.num_classes = num_classes
        self.num_features = self.embed_dim = embed_dim
        
        # Patch embedding
        self.patch_embed = PatchEmbedding(img_size, patch_size, in_chans, embed_dim)
        num_patches = self.patch_embed.num_patches
        
        # CLS token
        self.cls_token = nn.Parameter(torch.zeros(1, 1, embed_dim))
        
        # Position embedding
        self.pos_embed = nn.Parameter(torch.zeros(1, num_patches + 1, embed_dim))
        self.pos_drop = nn.Dropout(p=drop_rate)
        
        # Transformer blocks
        self.blocks = nn.Sequential(*[
            TransformerBlock(embed_dim, num_heads, mlp_ratio, qkv_bias,
                           drop_rate, attn_drop_rate)
            for _ in range(depth)
        ])
        
        # Final norm and classification head
        self.norm = nn.LayerNorm(embed_dim)
        self.head = nn.Linear(embed_dim, num_classes)
        
        # Initialize weights
        nn.init.trunc_normal_(self.pos_embed, std=0.02)
        nn.init.trunc_normal_(self.cls_token, std=0.02)
        self.apply(self._init_weights)
        
    def _init_weights(self, m):
        if isinstance(m, nn.Linear):
            nn.init.trunc_normal_(m.weight, std=0.02)
            if m.bias is not None:
                nn.init.constant_(m.bias, 0)
        elif isinstance(m, nn.LayerNorm):
            nn.init.constant_(m.bias, 0)
            nn.init.constant_(m.weight, 1.0)
                
    def forward(self, x):
        B = x.shape[0]
        
        # Patch embedding
        x = self.patch_embed(x)  # (B, num_patches, embed_dim)
        
        # Prepend CLS token
        cls_tokens = self.cls_token.expand(B, -1, -1)
        x = torch.cat((cls_tokens, x), dim=1)  # (B, num_patches+1, embed_dim)
        
        # Add position embedding
        x = x + self.pos_embed
        x = self.pos_drop(x)
        
        # Apply Transformer blocks
        x = self.blocks(x)
        x = self.norm(x)
        
        # Classification head (use CLS token)
        x = self.head(x[:, 0])
        
        return x


def example_2_custom_vit():
    """Train a custom ViT from scratch"""
    
    # Create ViT-Base model
    model = VisionTransformer(
        img_size=224,
        patch_size=16,
        in_chans=3,
        num_classes=1000,
        embed_dim=768,
        depth=12,
        num_heads=12,
        mlp_ratio=4.0
    )
    
    # Print model architecture
    print(f"Model parameters: {sum(p.numel() for p in model.parameters()) / 1e6:.2f}M")
    
    # Forward pass example
    dummy_input = torch.randn(2, 3, 224, 224)
    output = model(dummy_input)
    print(f"Input shape: {dummy_input.shape}")
    print(f"Output shape: {output.shape}")  # (2, 1000)


# ===================================================================
# Example 3: Extract Features (No Classification Head)
# ===================================================================

def example_3_feature_extraction():
    """Use ViT as a feature extractor"""
    import timm
    
    # Load model without classification head
    model = timm.create_model('vit_base_patch16_224', pretrained=True, num_classes=0)
    model.eval()
    
    # Prepare image
    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5])
    ])
    
    img = torch.randn(1, 3, 224, 224)  # Dummy image
    
    # Extract features
    with torch.no_grad():
        features = model(img)  # (1, 768) - CLS token embedding
    
    print(f"Feature shape: {features.shape}")
    print(f"Feature norm: {features.norm(dim=1).item():.4f}")


# ===================================================================
# Example 4: Fine-tune ViT on Custom Dataset
# ===================================================================

def example_4_fine_tuning():
    """Fine-tune ViT on a custom dataset"""
    import timm
    from torch.utils.data import DataLoader
    
    # Load pre-trained model and modify classification head
    model = timm.create_model('vit_base_patch16_224', pretrained=True, num_classes=10)
    
    # Freeze all layers except the head
    for name, param in model.named_parameters():
        if 'head' not in name:
            param.requires_grad = False
    
    # Training setup
    optimizer = torch.optim.Adam(model.head.parameters(), lr=1e-3)
    criterion = nn.CrossEntropyLoss()
    
    # Training loop (pseudo-code)
    model.train()
    for epoch in range(10):
        for batch_idx, (data, target) in enumerate(train_loader):
            optimizer.zero_grad()
            output = model(data)
            loss = criterion(output, target)
            loss.backward()
            optimizer.step()
            
            if batch_idx % 100 == 0:
                print(f'Epoch {epoch}, Batch {batch_idx}, Loss: {loss.item():.4f}')


# ===================================================================
# Example 5: Visualize Attention Maps
# ===================================================================

def example_5_visualize_attention():
    """Visualize attention maps from ViT"""
    import timm
    import matplotlib.pyplot as plt
    
    model = timm.create_model('vit_base_patch16_224', pretrained=True)
    model.eval()
    
    # Hook to capture attention weights
    attention_maps = []
    
    def hook_fn(module, input, output):
        # output[1] contains attention weights if return_attention=True
        attention_maps.append(output.detach())
    
    # Register hooks on attention layers
    for block in model.blocks:
        block.attn.register_forward_hook(hook_fn)
    
    # Forward pass
    img = torch.randn(1, 3, 224, 224)
    with torch.no_grad():
        _ = model(img)
    
    # Visualize attention from last layer
    last_attn = attention_maps[-1]  # (B, num_heads, N, N)
    
    # Average over all heads
    avg_attn = last_attn.mean(dim=1)[0]  # (N, N)
    
    # Attention from CLS token to all patches
    cls_attn = avg_attn[0, 1:]  # Remove CLS-to-CLS
    
    # Reshape to 14x14 grid (for 224x224 image with patch_size=16)
    cls_attn = cls_attn.reshape(14, 14)
    
    # Plot
    plt.figure(figsize=(8, 8))
    plt.imshow(cls_attn.cpu().numpy(), cmap='viridis')
    plt.colorbar()
    plt.title('Attention from CLS Token')
    plt.savefig('vit_attention.png')


if __name__ == '__main__':
    print("ViT Usage Examples")
    print("=" * 50)
    
    print("\n1. Using Pre-trained ViT:")
    # example_1_pretrained_vit()  # Uncomment to run
    
    print("\n2. Custom ViT from Scratch:")
    example_2_custom_vit()
    
    print("\n3. Feature Extraction:")
    example_3_feature_extraction()
    
    print("\n4. Fine-tuning (pseudo-code):")
    # example_4_fine_tuning()  # Uncomment to run
    
    print("\n5. Attention Visualization (pseudo-code):")
    # example_5_visualize_attention()  # Uncomment to run
