from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import torch

from src.config import TrainingConfig
from src.models import Discriminator, Generator


SCHEMA_VERSION = 1


class CheckpointError(RuntimeError):
    pass


def save_checkpoint(path: str | Path, generator: Generator,
                    discriminator: Discriminator,
                    generator_optimizer: torch.optim.Optimizer,
                    discriminator_optimizer: torch.optim.Optimizer,
                    config: TrainingConfig, completed_epoch: int,
                    global_step: int, rng_state: dict,
                    fixed_noise: torch.Tensor, fixed_labels: torch.Tensor) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    payload = {
        "schema_version": SCHEMA_VERSION,
        "completed_epoch": completed_epoch,
        "global_step": global_step,
        "config": config.to_dict(),
        "generator_state_dict": generator.state_dict(),
        "discriminator_state_dict": discriminator.state_dict(),
        "generator_optimizer_state_dict": generator_optimizer.state_dict(),
        "discriminator_optimizer_state_dict": discriminator_optimizer.state_dict(),
        "rng_state": rng_state,
        "fixed_noise": fixed_noise.detach().cpu(),
        "fixed_labels": fixed_labels.detach().cpu(),
    }
    try:
        torch.save(payload, temporary)
        checkpoint = torch.load(temporary, map_location="cpu", weights_only=True)
        if checkpoint.get("schema_version") != SCHEMA_VERSION:
            raise CheckpointError("Temporary checkpoint failed schema verification.")
        os.replace(temporary, destination)
    except Exception as error:
        if temporary.exists():
            temporary.unlink(missing_ok=True)
        raise CheckpointError(f"Failed to save checkpoint {destination}: {error}") from error


def load_checkpoint(path: str | Path, config: TrainingConfig,
                    map_location: str | torch.device = "cpu") -> tuple[
                        Generator, Discriminator, torch.optim.Optimizer,
                        torch.optim.Optimizer, dict[str, Any]]:
    checkpoint_path = Path(path)
    if not checkpoint_path.is_file():
        raise CheckpointError(f"Checkpoint does not exist: {checkpoint_path}")
    try:
        payload = torch.load(
            checkpoint_path, map_location=map_location, weights_only=True)
    except Exception as error:
        raise CheckpointError(f"Failed to load trusted checkpoint: {error}") from error
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise CheckpointError("Unsupported or missing checkpoint schema.")
    saved_config = payload.get("config")
    if not isinstance(saved_config, dict):
        raise CheckpointError("Checkpoint config is missing or invalid.")
    runtime_fields = {"device", "run_id", "epochs"}
    model_fields = {
        key: value for key, value in config.to_dict().items()
        if key not in runtime_fields
    }
    saved_model_fields = {
        key: value for key, value in saved_config.items()
        if key not in runtime_fields
    }
    if saved_model_fields != model_fields:
        raise CheckpointError("Checkpoint config differs from requested config.")

    generator = Generator(config.latent_dim, config.num_classes)
    discriminator = Discriminator(config.num_classes)
    generator.load_state_dict(payload["generator_state_dict"])
    discriminator.load_state_dict(payload["discriminator_state_dict"])
    target_device = torch.device(map_location)
    generator = generator.to(target_device)
    discriminator = discriminator.to(target_device)
    generator_optimizer = torch.optim.Adam(
        generator.parameters(), lr=config.learning_rate, betas=config.adam_betas)
    discriminator_optimizer = torch.optim.Adam(
        discriminator.parameters(), lr=config.learning_rate, betas=config.adam_betas)
    generator_optimizer.load_state_dict(payload["generator_optimizer_state_dict"])
    discriminator_optimizer.load_state_dict(payload["discriminator_optimizer_state_dict"])
    return generator, discriminator, generator_optimizer, discriminator_optimizer, payload
