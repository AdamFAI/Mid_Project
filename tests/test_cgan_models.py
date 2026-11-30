import unittest
import tempfile
from pathlib import Path

import torch

from src.config import TrainingConfig
from src.models import Discriminator, Generator
from src.training.checkpoint import (
    CheckpointError,
    load_checkpoint,
    save_checkpoint,
)


class ModelShapeTests(unittest.TestCase):
    def test_generator_shapes_and_range(self):
        generator = Generator()
        noise = torch.randn(128, 100)
        labels = torch.eye(10)[torch.arange(128) % 10]
        images = generator(noise, labels)
        self.assertEqual(images.shape, (128, 1, 28, 28))
        self.assertTrue(torch.isfinite(images).all())
        self.assertGreaterEqual(images.min().item(), -1.0)
        self.assertLessEqual(images.max().item(), 1.0)

    def test_discriminator_shapes_and_logits(self):
        discriminator = Discriminator()
        images = torch.randn(128, 1, 28, 28)
        labels = torch.eye(10)[torch.arange(128) % 10]
        logits = discriminator(images, labels)
        self.assertEqual(logits.shape, (128, 1))
        self.assertTrue(torch.isfinite(logits).all())

    def test_batch_mismatch_and_invalid_shapes(self):
        generator = Generator()
        discriminator = Discriminator()
        with self.assertRaises(ValueError):
            generator(torch.randn(2, 100), torch.eye(10)[torch.tensor([0])])
        with self.assertRaises(ValueError):
            discriminator(torch.randn(2, 28, 28), torch.eye(10)[torch.tensor([0, 1])])


class CheckpointTests(unittest.TestCase):
    def test_save_load_and_config_validation(self):
        config = TrainingConfig(device="cpu", run_id="checkpoint-test")
        generator = Generator()
        discriminator = Discriminator()
        generator_optimizer = torch.optim.Adam(generator.parameters(), lr=config.learning_rate)
        discriminator_optimizer = torch.optim.Adam(discriminator.parameters(), lr=config.learning_rate)
        fixed_noise = torch.randn(10, 100)
        fixed_labels = torch.eye(10)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "latest.pt"
            save_checkpoint(
                path,
                generator,
                discriminator,
                generator_optimizer,
                discriminator_optimizer,
                config,
                completed_epoch=3,
                global_step=1407,
                rng_state={
                    "python": __import__("random").getstate(),
                    "torch_cpu": torch.random.get_rng_state(),
                },
                fixed_noise=fixed_noise,
                fixed_labels=fixed_labels,
            )
            loaded = load_checkpoint(path, config, map_location="cpu")
            loaded_generator, loaded_discriminator, _, _, payload = loaded
            self.assertEqual(payload["completed_epoch"], 3)
            self.assertEqual(payload["global_step"], 1407)
            self.assertEqual(payload["fixed_noise"].shape, (10, 100))
            self.assertEqual(payload["fixed_labels"].shape, (10, 10))
            self.assertEqual(tuple(loaded_discriminator(torch.randn(2, 1, 28, 28),
                                                        torch.eye(10)[[0, 1]]).shape), (2, 1))

            mismatched = TrainingConfig(device="cpu", run_id="checkpoint-test",
                                        batch_size=64)
            with self.assertRaises(CheckpointError):
                load_checkpoint(path, mismatched, map_location="cpu")

            compatible_mapping = TrainingConfig(
                device="cuda", run_id="another-run", epochs=21)
            loaded_mapping = load_checkpoint(path, compatible_mapping, map_location="cpu")
            self.assertEqual(loaded_mapping[4]["completed_epoch"], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
