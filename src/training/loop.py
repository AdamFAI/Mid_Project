from __future__ import annotations

import csv
import random
from pathlib import Path

import torch
from torch import Tensor, nn
from torch.utils.data import DataLoader

from src.config import TrainingConfig, create_output_dirs
from src.models import Discriminator, Generator
from src.training.checkpoint import save_checkpoint


def set_seed(seed: int) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def capture_rng_state() -> dict:
    state = {
        "python": random.getstate(),
        "torch_cpu": torch.random.get_rng_state(),
    }
    if torch.cuda.is_available():
        state["torch_cuda"] = torch.cuda.get_rng_state_all()
    return state


def restore_rng_state(state: dict) -> None:
    if "python" not in state or "torch_cpu" not in state:
        raise ValueError("Incomplete RNG state.")
    random.setstate(state["python"])
    torch_cpu_state = state["torch_cpu"]
    if not isinstance(torch_cpu_state, torch.Tensor):
        raise ValueError("CPU RNG state must be a torch.Tensor.")
    torch_cpu_state = torch_cpu_state.detach().to(
        device="cpu", dtype=torch.uint8).contiguous()
    torch.random.set_rng_state(torch_cpu_state)
    if "torch_cuda" in state:
        if not torch.cuda.is_available():
            raise ValueError("Checkpoint contains CUDA RNG state but CUDA is unavailable.")
        cuda_states = state["torch_cuda"]
        if not isinstance(cuda_states, (list, tuple)):
            raise ValueError("CUDA RNG state must contain one state per device.")
        normalized_cuda_states = []
        for cuda_state in cuda_states:
            if not isinstance(cuda_state, torch.Tensor):
                raise ValueError("CUDA RNG state entries must be torch.Tensor.")
            normalized_cuda_states.append(cuda_state.detach().to(
                device="cpu", dtype=torch.uint8).contiguous())
        torch.cuda.set_rng_state_all(normalized_cuda_states)


def average_loss(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def train(config: TrainingConfig, train_loader: DataLoader,
          start_epoch: int = 0, generator: Generator | None = None,
          discriminator: Discriminator | None = None,
          generator_optimizer: torch.optim.Optimizer | None = None,
          discriminator_optimizer: torch.optim.Optimizer | None = None,
          fixed_noise: Tensor | None = None, fixed_labels: Tensor | None = None,
          global_step: int = 0) -> dict:
    if start_epoch == 0:
        set_seed(config.seed)
    device = torch.device(config.device)
    if device.type == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but is unavailable.")
        probe = torch.ones(1, device=device)
        probe.add_(1)
        torch.cuda.synchronize()
        del probe

    generator = generator or Generator(config.latent_dim, config.num_classes)
    discriminator = discriminator or Discriminator(config.num_classes)
    generator = generator.to(device)
    discriminator = discriminator.to(device)

    generator_optimizer = generator_optimizer or torch.optim.Adam(
        generator.parameters(), lr=config.learning_rate, betas=config.adam_betas)
    discriminator_optimizer = discriminator_optimizer or torch.optim.Adam(
        discriminator.parameters(), lr=config.learning_rate, betas=config.adam_betas)

    criterion = nn.BCEWithLogitsLoss()
    if fixed_noise is None:
        fixed_noise = torch.randn(
            10, config.latent_dim, device=device,
            generator=torch.Generator(
                device="cuda" if device.type == "cuda" else "cpu"
            ).manual_seed(config.seed),
        )
    if fixed_labels is None:
        fixed_labels = torch.eye(config.num_classes, device=device)
    fixed_noise = fixed_noise.to(device)
    fixed_labels = fixed_labels.to(device)
    outputs = create_output_dirs(config)
    metrics_path = outputs["metrics"] / "training_metrics.csv"
    metrics_fields = ["epoch", "global_step", "discriminator_loss", "generator_loss"]
    if start_epoch == 0:
        metrics_path.unlink(missing_ok=True)

    history: dict[str, list[float]] = {
        "epoch": [],
        "discriminator": [],
        "generator": [],
    }
    for epoch in range(start_epoch, config.epochs):
        generator.train()
        discriminator.train()
        d_losses: list[float] = []
        g_losses: list[float] = []

        for images, labels in train_loader:
            images = images.to(device, non_blocking=False)
            labels = labels.to(device, non_blocking=False)
            one_hot = torch.nn.functional.one_hot(
                labels.to(torch.int64), num_classes=config.num_classes
            ).to(torch.float32)
            batch_size = images.shape[0]

            discriminator_optimizer.zero_grad(set_to_none=True)
            real_logits = discriminator(images, one_hot)
            real_targets = torch.ones((batch_size, 1), device=device)
            loss_real = criterion(real_logits, real_targets)

            noise = torch.randn(batch_size, config.latent_dim, device=device)
            generated = generator(noise, one_hot)
            fake_logits = discriminator(generated.detach(), one_hot)
            fake_targets = torch.zeros((batch_size, 1), device=device)
            loss_fake = criterion(fake_logits, fake_targets)
            loss_discriminator = loss_real + loss_fake
            loss_discriminator.backward()
            discriminator_optimizer.step()

            generator_optimizer.zero_grad(set_to_none=True)
            generated = generator(noise, one_hot)
            fake_logits = discriminator(generated, one_hot)
            loss_generator = criterion(fake_logits, real_targets)
            loss_generator.backward()
            generator_optimizer.step()

            global_step += 1
            d_losses.append(loss_discriminator.item())
            g_losses.append(loss_generator.item())

        discriminator_loss = average_loss(d_losses)
        generator_loss = average_loss(g_losses)
        history["epoch"].append(epoch + 1)
        history["discriminator"].append(discriminator_loss)
        history["generator"].append(generator_loss)
        print(
            f"epoch={epoch + 1}/{config.epochs} "
            f"d_loss={discriminator_loss:.6f} g_loss={generator_loss:.6f}",
            flush=True,
        )

        save_checkpoint(
            path=outputs["checkpoints"] / "latest.pt",
            generator=generator,
            discriminator=discriminator,
            generator_optimizer=generator_optimizer,
            discriminator_optimizer=discriminator_optimizer,
            config=config,
            completed_epoch=epoch + 1,
            global_step=global_step,
            rng_state=capture_rng_state(),
            fixed_noise=fixed_noise,
            fixed_labels=fixed_labels,
        )
        if (epoch + 1) % 5 == 0:
            save_checkpoint(
                path=outputs["checkpoints"] / f"epoch_{epoch + 1:03d}.pt",
                generator=generator,
                discriminator=discriminator,
                generator_optimizer=generator_optimizer,
                discriminator_optimizer=discriminator_optimizer,
                config=config,
                completed_epoch=epoch + 1,
                global_step=global_step,
                rng_state=capture_rng_state(),
                fixed_noise=fixed_noise,
                fixed_labels=fixed_labels,
            )
        write_metrics_row(metrics_path, metrics_fields, epoch + 1, global_step,
                          discriminator_loss, generator_loss)

    return history


def write_metrics_row(path: Path, fields: list[str], epoch: int, global_step: int,
                      discriminator_loss: float, generator_loss: float) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        if not exists:
            writer.writeheader()
        writer.writerow({
            "epoch": epoch,
            "global_step": global_step,
            "discriminator_loss": discriminator_loss,
            "generator_loss": generator_loss,
        })
