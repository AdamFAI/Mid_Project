from __future__ import annotations

import argparse
import csv
from pathlib import Path

import torch

from src.config import TrainingConfig, create_output_dirs
from src.data.mnist import create_loaders
from src.evaluation import plot_loss_history, save_digit_grid
from src.training import CheckpointError, load_checkpoint, train
from src.training.loop import restore_rng_state


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train Classic Conditional GAN on MNIST.")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--learning-rate", type=float, default=0.0002)
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    parser.add_argument("--run-id", default="baseline")
    parser.add_argument("--resume", default=None)
    parser.add_argument("--download", action="store_true")
    return parser.parse_args()


def verify_device(requested: str) -> str:
    if requested == "cuda":
        if not torch.cuda.is_available():
            print("WARNING: CUDA unavailable; CPU fallback selected.", flush=True)
            return "cpu"
        probe = torch.ones(1, device="cuda")
        probe.add_(1)
        torch.cuda.synchronize()
        if probe.item() != 2:
            raise RuntimeError("CUDA probe did not produce the expected tensor result.")
        print(
            f"Verified CUDA: {torch.cuda.get_device_name(0)} "
            f"(PyTorch build {torch.version.cuda})",
            flush=True,
        )
        return "cuda"
    print("Using CPU for training.", flush=True)
    return "cpu"


def load_history_from_metrics(path: Path) -> dict[str, list[float]]:
    history = {"epoch": [], "discriminator": [], "generator": []}
    if not path.is_file():
        return history
    with path.open("r", newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            history["epoch"].append(int(row["epoch"]))
            history["discriminator"].append(float(row["discriminator_loss"]))
            history["generator"].append(float(row["generator_loss"]))
    return history


def main() -> None:
    args = parse_args()
    device = verify_device(args.device)
    config = TrainingConfig(
        seed=args.seed,
        batch_size=args.batch_size,
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        device=device,
        run_id=args.run_id,
    )
    train_loader, _ = create_loaders(
        root=config.data_root,
        batch_size=config.batch_size,
        seed=config.seed,
        download=args.download,
    )
    outputs = create_output_dirs(config)

    generator = discriminator = generator_optimizer = discriminator_optimizer = None
    fixed_noise = fixed_labels = None
    start_epoch = 0
    global_step = 0
    if args.resume:
        try:
            (
                generator,
                discriminator,
                generator_optimizer,
                discriminator_optimizer,
                payload,
            ) = load_checkpoint(args.resume, config, map_location=device)
            start_epoch = payload["completed_epoch"]
            global_step = payload["global_step"]
            fixed_noise = payload["fixed_noise"]
            fixed_labels = payload["fixed_labels"]
            restore_rng_state(payload["rng_state"])
        except CheckpointError as error:
            raise SystemExit(f"Resume rejected: {error}") from error

    history = train(
        config=config,
        train_loader=train_loader,
        start_epoch=start_epoch,
        generator=generator,
        discriminator=discriminator,
        generator_optimizer=generator_optimizer,
        discriminator_optimizer=discriminator_optimizer,
        fixed_noise=fixed_noise,
        fixed_labels=fixed_labels,
        global_step=global_step,
    )
    if fixed_noise is None:
        fixed_noise = torch.randn(
            10, config.latent_dim, device=device,
            generator=torch.Generator(device=device).manual_seed(config.seed),
        )
    if fixed_labels is None:
        fixed_labels = torch.eye(config.num_classes, device=device)
    digit_grid = outputs["generated_images"] / f"digits_epoch_{config.epochs:03d}.png"
    generated = generator
    if generated is None:
        # train() does not expose the in-loop models, so run one final generator
        # load from the latest checkpoint for the required evaluation artifact.
        generated, _, _, _, payload = load_checkpoint(
            outputs["checkpoints"] / "latest.pt",
            config,
            map_location=device,
        )
        fixed_noise = payload["fixed_noise"].to(device)
        fixed_labels = payload["fixed_labels"].to(device)
    save_digit_grid(
        generated,
        fixed_noise,
        fixed_labels,
        digit_grid,
        torch.device(device),
        config.epochs,
    )
    metrics_history = load_history_from_metrics(outputs["metrics"] / "training_metrics.csv")
    if metrics_history["generator"] and metrics_history["discriminator"]:
        history = metrics_history
    plot_loss_history(history, outputs["plots"] / "loss_history.png")
    print(f"Training outputs: {outputs['run']}", flush=True)


if __name__ == "__main__":
    main()
