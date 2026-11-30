"""Phase C1: CPU MNIST loading, validation, and real-sample visualization.

No download or filesystem writes occur on import. Existing unrelated IDX/ZIP
archives are not imported. Relative dataset paths are anchored to this project.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

import torch
from torch.nn import functional as F
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PLOTS_ROOT = PROJECT_ROOT / "outputs" / "plots"
INTEGER_DTYPES = (torch.uint8, torch.int8, torch.int16, torch.int32, torch.int64)


def dataset_path(root: str | Path = "dataset") -> Path:
    """Require a project-relative data location, outside source/protected trees."""
    path = Path(root)
    if path.is_absolute() or path.drive or not path.parts or ".." in path.parts:
        raise ValueError("Dataset root must be a non-empty project-relative path.")
    resolved = (PROJECT_ROOT / path).resolve()
    if not resolved.is_relative_to(PROJECT_ROOT) or resolved == PROJECT_ROOT:
        raise ValueError("Dataset root must stay inside the project.")
    protected = ("src", "tests", "docs", ".roo", ".venv", "notebooks", "outputs",
                 "MNIST dataset", "MNIST dataset.zip")
    for name in protected:
        if resolved.is_relative_to((PROJECT_ROOT / name).resolve()):
            raise ValueError("Dataset root overlaps a protected project location.")
    return resolved


def labels_to_one_hot(labels: torch.Tensor) -> torch.Tensor:
    """Convert a dense integer vector (including an empty batch) to float32 [B,10]."""
    if not isinstance(labels, torch.Tensor):
        raise TypeError("labels must be a torch.Tensor.")
    if labels.layout != torch.strided or labels.dtype not in INTEGER_DTYPES:
        raise TypeError("labels must be a dense integer tensor (not bool/float).")
    if labels.ndim != 1:
        raise ValueError("labels must have rank 1: [B].")
    if labels.device.type == "meta":
        raise ValueError("labels must contain actual values.")
    if labels.numel() and ((labels < 0).any().item() or (labels > 9).any().item()):
        raise ValueError("labels must be in [0,9].")
    return F.one_hot(labels.to(dtype=torch.int64), num_classes=10).to(torch.float32)


def create_loaders(root: str | Path = "dataset", batch_size: int = 128,
                   seed: int = 42, download: bool = False) -> tuple[DataLoader, DataLoader]:
    """Create fresh seeded loaders; reproducibility applies to equal iteration histories.

    Workers remain zero for Windows safety. No device transfer or dropped tail.
    Download uses torchvision's built-in MNIST sources/integrity handling.
    """
    if type(batch_size) is not int or batch_size < 1:
        raise ValueError("batch_size must be a positive integer.")
    if type(seed) is not int or not 0 <= seed < 2**63:
        raise ValueError("seed must be an integer in [0, 2**63).")
    if type(download) is not bool:
        raise TypeError("download must be bool.")
    location = dataset_path(root)
    transform = transforms.Compose([
        transforms.ToTensor(), transforms.Normalize((0.5,), (0.5,))])
    loaders = []
    for train in (True, False):
        data = datasets.MNIST(str(location), train=train, transform=transform,
                              download=download)
        loaders.append(DataLoader(
            data, batch_size=batch_size, shuffle=train, num_workers=0,
            drop_last=False, pin_memory=False,
            generator=torch.Generator(device="cpu").manual_seed(seed)))
    return loaders[0], loaders[1]


def validate_batch(images: torch.Tensor, labels: torch.Tensor) -> torch.Tensor:
    """Fail explicitly on malformed data; return checked one-hot labels."""
    one_hot = labels_to_one_hot(labels)
    if images.device.type != "cpu" or labels.device.type != "cpu":
        raise ValueError("MNIST pipeline batches must remain on CPU.")
    if images.dtype != torch.float32 or images.shape != (len(labels), 1, 28, 28):
        raise ValueError("Expected float32 images [B,1,28,28].")
    if not images.numel() or not torch.isfinite(images).all().item():
        raise ValueError("Images must be non-empty and finite.")
    if images.min().item() < -1 or images.max().item() > 1:
        raise ValueError("Normalized pixels must be in [-1,1].")
    return one_hot


def validate_loader(loader: DataLoader, expected_size: int) -> dict:
    """Inspect every actual batch, including the tail; no hardcoded class counts."""
    if len(loader.dataset) != expected_size:
        raise ValueError(f"Expected {expected_size} samples, got {len(loader.dataset)}.")
    counts = torch.zeros(10, dtype=torch.int64)
    total = batches = 0
    low, high = float("inf"), float("-inf")
    first_shape = last_shape = None
    for images, labels in loader:
        validate_batch(images, labels)
        size = len(labels)
        expected_batch = min(loader.batch_size, expected_size - total)
        if size != expected_batch:
            raise ValueError("Unexpected batch size or dropped samples.")
        counts += torch.bincount(labels.to(torch.int64), minlength=10)
        total += size
        batches += 1
        low, high = min(low, images.min().item()), max(high, images.max().item())
        last_shape = list(images.shape)
        if first_shape is None:
            first_shape = last_shape
    if total != expected_size or not (counts > 0).all().item():
        raise ValueError("Missing samples or missing digit classes.")
    return {"samples": total, "class_counts": counts.tolist(), "batches": batches,
            "first_shape": first_shape, "last_shape": last_shape,
            "pixel_min": low, "pixel_max": high, "device": "cpu",
            "dtype": "float32", "incomplete_batch_observed": last_shape[0] < loader.batch_size}


def save_real_samples(data: datasets.MNIST) -> Path:
    """Plot one actual example per digit without advancing a training sampler."""
    selected = {}
    for index in range(len(data)):
        image, label = data[index]
        if label not in selected:
            validate_batch(image.unsqueeze(0), torch.tensor([label]))
            selected[label] = image
        if len(selected) == 10:
            break
    if len(selected) != 10:
        raise ValueError("Cannot plot all digits: a class is missing.")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    PLOTS_ROOT.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix="mnist-real-", dir=PLOTS_ROOT))
    figure = Figure(figsize=(12, 5))
    FigureCanvasAgg(figure)
    for digit, axis in enumerate(figure.subplots(2, 5).flat):
        axis.imshow((selected[digit][0] * 0.5 + 0.5).numpy(),
                    cmap="gray", vmin=0, vmax=1)
        axis.set_title(f"Digit {digit}")
        axis.axis("off")
    figure.suptitle("Real MNIST training samples (not generated)")
    figure.tight_layout()
    output = run_dir / "real_mnist_training_samples.png"
    with output.open("xb") as stream:
        figure.savefig(stream, format="png")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="dataset", help="Project-relative dataset root")
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--download", action="store_true", help="Allow official torchvision MNIST download")
    args = parser.parse_args()
    train, test = create_loaders(args.root, args.batch_size, args.seed, args.download)
    report = {"root": str(dataset_path(args.root)), "seed": args.seed,
              "batch_size": args.batch_size, "workers": 0, "drop_last": False,
              "train_shuffle": True, "test_shuffle": False,
              "train": validate_loader(train, 60000), "test": validate_loader(test, 10000)}
    report["real_samples_plot"] = str(save_real_samples(train.dataset))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
