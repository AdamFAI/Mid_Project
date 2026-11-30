from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class TrainingConfig:
    seed: int = 42
    latent_dim: int = 100
    num_classes: int = 10
    image_size: int = 28
    batch_size: int = 128
    epochs: int = 20
    learning_rate: float = 0.0002
    adam_betas: tuple[float, float] = (0.5, 0.999)
    data_root: str = "dataset"
    device: str = "cuda"
    run_id: str = "baseline"

    def __post_init__(self) -> None:
        if type(self.seed) is not int or not 0 <= self.seed < 2**63:
            raise ValueError("seed must be an integer in [0, 2**63).")
        if self.latent_dim != 100:
            raise ValueError("Baseline latent_dim must remain 100.")
        if self.num_classes != 10:
            raise ValueError("MNIST must use num_classes=10.")
        if self.image_size != 28:
            raise ValueError("MNIST image_size must remain 28.")
        if type(self.batch_size) is not int or self.batch_size < 1:
            raise ValueError("batch_size must be a positive integer.")
        if type(self.epochs) is not int or self.epochs < 1:
            raise ValueError("epochs must be a positive integer.")
        if self.learning_rate <= 0:
            raise ValueError("learning_rate must be positive.")
        if self.adam_betas != (0.5, 0.999):
            raise ValueError("Baseline Adam betas must remain (0.5, 0.999).")
        if self.device not in ("cuda", "cpu"):
            raise ValueError("device must be 'cuda' or 'cpu'.")
        if not self.run_id or Path(self.run_id).name != self.run_id:
            raise ValueError("run_id must be a non-empty directory name.")
        if "\0" in self.run_id:
            raise ValueError("run_id contains an invalid null character.")

    def to_dict(self) -> dict:
        return asdict(self)


def run_output_root(config: TrainingConfig) -> dict[str, Path]:
    root = PROJECT_ROOT / "outputs"
    run_root = root / "runs" / config.run_id
    return {
        "run": run_root,
        "checkpoints": run_root / "checkpoints",
        "generated_images": run_root / "generated_images",
        "plots": run_root / "plots",
        "metrics": run_root / "metrics",
    }


def create_output_dirs(config: TrainingConfig) -> dict[str, Path]:
    paths = run_output_root(config)
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths
