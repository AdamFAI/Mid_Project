"""Built-in unittest suite; opt in to real MNIST via MNIST_INTEGRATION=1.

MNIST_DOWNLOAD=1 permits torchvision downloads; otherwise missing data fails.
MNIST_ROOT selects a project-relative cache. No mock data passes as MNIST.
"""
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import torch
from torch.utils.data import RandomSampler, SequentialSampler

from src.data.mnist import (
    PROJECT_ROOT, create_loaders, dataset_path, labels_to_one_hot,
    validate_batch, validate_loader,
)


class LabelTests(unittest.TestCase):
    def test_integer_types_and_variable_batches(self):
        for dtype in (torch.uint8, torch.int8, torch.int16, torch.int32, torch.int64):
            for size in (0, 1, 16, 96, 128):
                labels = (torch.arange(size) % 10).to(dtype)
                encoded = labels_to_one_hot(labels)
                self.assertEqual(encoded.shape, (size, 10))
                self.assertEqual(encoded.dtype, torch.float32)
                self.assertEqual(encoded.device.type, "cpu")
                self.assertTrue(torch.equal(encoded.sum(1), torch.ones(size)))
                if size:
                    self.assertTrue(torch.equal(encoded.argmax(1), labels.to(torch.int64)))

    def test_invalid_labels(self):
        for labels in ([1, 2], None, torch.tensor([1.0]), torch.tensor([True]),
                       torch.tensor([1j])):
            with self.subTest(labels=labels), self.assertRaises(TypeError):
                labels_to_one_hot(labels)
        for labels in (torch.tensor(1), torch.tensor([[1]]), torch.tensor([-1]),
                       torch.tensor([10]), torch.tensor([255], dtype=torch.uint8)):
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                labels_to_one_hot(labels)

    def test_batch_failure_paths(self):
        # Synthetic tensors are unit-test fixtures, not dataset evidence.
        labels = torch.tensor([0])
        for images in (torch.zeros(1, 28, 28), torch.zeros(1, 1, 28, 28).double(),
                       torch.full((1, 1, 28, 28), float("nan")),
                       torch.full((1, 1, 28, 28), 1.1)):
            with self.assertRaises(ValueError):
                validate_batch(images, labels)


class ConfigurationTests(unittest.TestCase):
    def test_root_independent_of_cwd(self):
        with patch("os.getcwd", return_value=str(PROJECT_ROOT.parent)):
            self.assertEqual(dataset_path(), PROJECT_ROOT / "dataset")
            self.assertEqual(dataset_path("dataset/custom"), PROJECT_ROOT / "dataset/custom")

    def test_protected_and_escaping_paths(self):
        for root in ("", ".", "../other", "src/cache", "MNIST dataset", ".venv/cache",
                     "docs/cache", str(PROJECT_ROOT / "dataset")):
            with self.subTest(root=root), self.assertRaises(ValueError):
                dataset_path(root)

    def test_invalid_options_before_dataset_access(self):
        for batch in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                create_loaders(batch_size=batch)
        for seed in (-1, True, 2**63, 1.5):
            with self.assertRaises(ValueError):
                create_loaders(seed=seed)
        with self.assertRaises(TypeError):
            create_loaders(download="yes")


@unittest.skipUnless(os.environ.get("MNIST_INTEGRATION") == "1",
                     "Real MNIST integration requires MNIST_INTEGRATION=1")
class RealMNISTTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = os.environ.get("MNIST_ROOT", "dataset")
        cls.train, cls.test = create_loaders(
            cls.root, download=os.environ.get("MNIST_DOWNLOAD") == "1")

    def test_full_actual_dataset_and_tail(self):
        for name, loader, size in (("train", self.train, 60000), ("test", self.test, 10000)):
            report = validate_loader(loader, size)
            print(f"Actual MNIST {name}: {report}", flush=True)
            self.assertEqual(sum(report["class_counts"]), size)
            self.assertEqual(report["last_shape"][0], size % 128)
            self.assertTrue(report["incomplete_batch_observed"])
            self.assertFalse(loader.drop_last)
            self.assertEqual(loader.num_workers, 0)
        self.assertIsInstance(self.train.sampler, RandomSampler)
        self.assertIsInstance(self.test.sampler, SequentialSampler)

    def test_reproducible_shuffle_and_ordered_test(self):
        a, test_a = create_loaders(self.root, batch_size=37, seed=42)
        b, test_b = create_loaders(self.root, batch_size=37, seed=42)
        c, _ = create_loaders(self.root, batch_size=37, seed=43)
        order_a, order_b, order_c = list(a.sampler), list(b.sampler), list(c.sampler)
        self.assertEqual(order_a, order_b)
        self.assertNotEqual(order_a, order_c)
        self.assertEqual(sorted(order_a), list(range(60000)))
        # Recreate after sampler inspection, because generators are stateful.
        a, _ = create_loaders(self.root, batch_size=37, seed=42)
        b, _ = create_loaders(self.root, batch_size=37, seed=42)
        for (images_a, labels_a), (images_b, labels_b) in zip(a, b):
            self.assertTrue(torch.equal(images_a, images_b))
            self.assertTrue(torch.equal(labels_a, labels_b))
            break
        self.assertEqual(list(test_a.sampler), list(range(10000)))
        self.assertEqual(list(test_a.sampler), list(test_b.sampler))
        images, labels = next(iter(test_a))
        self.assertTrue(torch.equal(labels, test_a.dataset.targets[:37]))
        self.assertEqual(validate_batch(images, labels).shape, (37, 10))


if __name__ == "__main__":
    unittest.main(verbosity=2)
