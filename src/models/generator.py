from __future__ import annotations

import torch
from torch import Tensor, nn


class Generator(nn.Module):
    """Generate flattened MNIST images from noise and a one-hot label."""

    def __init__(self, latent_dim: int = 100, num_classes: int = 10) -> None:
        super().__init__()
        if latent_dim != 100 or num_classes != 10:
            raise ValueError("Baseline Generator dimensions must be latent=100, classes=10.")
        self.latent_dim = latent_dim
        self.num_classes = num_classes
        self.network = nn.Sequential(
            nn.Linear(latent_dim + num_classes, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(inplace=True),
            nn.Linear(256, 512),
            nn.BatchNorm1d(512),
            nn.ReLU(inplace=True),
            nn.Linear(512, 28 * 28),
            nn.Tanh(),
        )

    def forward(self, noise: Tensor, labels: Tensor) -> Tensor:
        if noise.shape[1:] != (self.latent_dim,):
            raise ValueError(f"Expected noise [B,{self.latent_dim}], got {tuple(noise.shape)}.")
        if labels.shape[1:] != (self.num_classes,):
            raise ValueError(
                f"Expected one-hot labels [B,{self.num_classes}], got {tuple(labels.shape)}."
            )
        if noise.shape[0] != labels.shape[0]:
            raise ValueError("noise and labels must have the same batch size.")
        output = self.network(torch.cat((noise, labels), dim=1))
        return output.view(-1, 1, 28, 28)
