from __future__ import annotations

import torch
from torch import Tensor, nn


class Discriminator(nn.Module):
    """Return real/fake logits for an image and one-hot label."""

    def __init__(self, num_classes: int = 10) -> None:
        super().__init__()
        if num_classes != 10:
            raise ValueError("Baseline Discriminator num_classes must remain 10.")
        self.num_classes = num_classes
        self.network = nn.Sequential(
            nn.Linear(28 * 28 + num_classes, 512),
            nn.LeakyReLU(negative_slope=0.2, inplace=True),
            nn.Linear(512, 256),
            nn.LeakyReLU(negative_slope=0.2, inplace=True),
            nn.Linear(256, 1),
        )

    def forward(self, images: Tensor, labels: Tensor) -> Tensor:
        if images.shape[1:] != (1, 28, 28):
            raise ValueError(f"Expected images [B,1,28,28], got {tuple(images.shape)}.")
        if labels.shape[1:] != (self.num_classes,):
            raise ValueError(
                f"Expected one-hot labels [B,{self.num_classes}], got {tuple(labels.shape)}."
            )
        if images.shape[0] != labels.shape[0]:
            raise ValueError("images and labels must have the same batch size.")
        flattened = images.flatten(start_dim=1)
        return self.network(torch.cat((flattened, labels), dim=1))
