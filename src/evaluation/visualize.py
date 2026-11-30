from __future__ import annotations

from pathlib import Path

import torch

from src.models import Generator


def save_digit_grid(generator: Generator, fixed_noise: torch.Tensor,
                    fixed_labels: torch.Tensor, output: str | Path,
                    device: torch.device, epoch: int) -> Path:
    """Save one generated image per digit 0–9 using fixed noise."""
    if fixed_noise.shape != (10, 100):
        raise ValueError("Fixed noise must have shape [10,100].")
    if fixed_labels.shape != (10, 10):
        raise ValueError("Fixed labels must have shape [10,10].")
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    generator.eval()
    with torch.no_grad():
        images = generator(fixed_noise.to(device), fixed_labels.to(device)).detach().cpu()

    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    figure = Figure(figsize=(12, 5))
    FigureCanvasAgg(figure)
    for digit, axis in enumerate(figure.subplots(2, 5).flat):
        axis.imshow((images[digit, 0] * 0.5 + 0.5).clamp(0, 1).numpy(),
                    cmap="gray", vmin=0, vmax=1)
        axis.set_title(f"Digit {digit}")
        axis.axis("off")
    figure.suptitle(f"Generated MNIST — epoch {epoch}")
    figure.tight_layout()
    with destination.open("wb") as stream:
        figure.savefig(stream, format="png")
    generator.train()
    return destination


def plot_loss_history(history: dict[str, list[float]],
                      output: str | Path) -> Path:
    """Plot Generator and Discriminator loss against epoch."""
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    figure = Figure(figsize=(8, 5))
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    epochs = history.get("epoch", range(1, len(history["generator"]) + 1))
    axis.plot(epochs, history["generator"], label="Generator")
    axis.plot(epochs, history["discriminator"], label="Discriminator")
    axis.set_xlabel("Epoch")
    axis.set_ylabel("Loss")
    axis.legend()
    axis.grid(alpha=0.3)
    figure.tight_layout()
    with destination.open("wb") as stream:
        figure.savefig(stream, format="png")
    return destination
