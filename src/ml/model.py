"""Inference-only adaptation of the student's EfficientNet-B0 capstone.

Reference: src/models/cnn.py and src/app/demo.py, commit
e407c2c14b384bc1f8fc1cd091a32387883f3633. No pretrained weights are fetched.
"""
from pathlib import Path
import hashlib

import torch
from torch import nn
from torchvision import transforms as T
from torchvision.models import efficientnet_b0

from .contract import FLAWS, OUTPUTS
from .preprocessing import letterbox

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)
TRANSFORM = T.Compose([T.ToTensor(), T.Normalize(IMAGENET_MEAN, IMAGENET_STD)])


class QualityNet(nn.Module):
    """Same backbone, pool, dropout and two heads as the non-hybrid model."""
    def __init__(self):
        super().__init__()
        net = efficientnet_b0(weights=None, progress=False)
        self.backbone = net.features
        self.pool = net.avgpool
        self.dropout = nn.Dropout(0.2)
        self.flaw_head = nn.Linear(1280, len(FLAWS))
        self.unrec_head = nn.Linear(1280, 1)

    def forward(self, x):
        h = self.dropout(torch.flatten(self.pool(self.backbone(x)), 1))
        return torch.cat([self.flaw_head(h), self.unrec_head(h)], dim=1)


def load_model(checkpoint: Path, expected_sha256: str) -> QualityNet:
    """Load only the trusted, hash-pinned original state dict; fail on mismatch."""
    data = checkpoint.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_sha256.lower():
        raise ValueError("Checkpoint SHA-256 mismatch")
    # Load the same verified bytes, not a second unverified file read.
    from io import BytesIO
    model = QualityNet()
    state = torch.load(BytesIO(data), map_location="cpu", weights_only=True)
    model.load_state_dict(state, strict=True)
    return model.eval()


@torch.inference_mode()
def predict_batch(model, images):
    if not images:
        raise ValueError("Empty image batch")
    batch = torch.stack([TRANSFORM(letterbox(image)) for image in images])
    scores = torch.sigmoid(model(batch))
    if tuple(scores.shape) != (len(images), len(OUTPUTS)) or not torch.isfinite(scores).all():
        raise ValueError("Invalid model output")
    return [dict(zip(OUTPUTS, row)) for row in scores.tolist()]
