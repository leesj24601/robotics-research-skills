"""Public, untrained CNN–Attention image classifier for the SVG example.

Input: RGB images [B, 3, 32, 32]. Output: ten class logits [B, 10].
Requires PyTorch; the drawing generator does not require it.
"""
import torch
from torch import nn


class CNNAttentionClassifier(nn.Module):
    def __init__(self):
        super().__init__()
        self.stage1 = nn.Sequential(
            nn.Conv2d(3, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2)
        )
        self.stage2 = nn.Sequential(
            nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2)
        )
        self.stage3 = nn.Sequential(nn.Conv2d(32, 64, 3, padding=1), nn.ReLU())
        self.attention = nn.MultiheadAttention(64, 4, batch_first=True)
        self.classifier = nn.Sequential(nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 10))

    def forward(self, image):
        features = self.stage3(self.stage2(self.stage1(image)))
        tokens = features.flatten(2).transpose(1, 2)  # [B, 64 positions, 64 channels]
        attended, _ = self.attention(tokens, tokens, tokens, need_weights=False)
        pooled = attended.mean(dim=1)  # [B, 64]; mean over positions, not channels
        return self.classifier(pooled)


if __name__ == "__main__":
    torch.set_num_threads(1)
    model = CNNAttentionClassifier().cpu().eval()
    with torch.no_grad():
        logits = model(torch.zeros(2, 3, 32, 32, device="cpu"))
    print(model)
    print("Output shape:", tuple(logits.shape))
