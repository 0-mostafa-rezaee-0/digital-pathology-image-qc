"""Shared by the study scripts: where the data is, which images are used, statistics."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("SLIDEQC_DATA", ROOT / "data" / "full"))
RAW = ROOT / "results" / "raw"
WORKERS = int(os.environ.get("SLIDEQC_WORKERS", os.cpu_count() or 1))

DEEPLIIF_TEST = "DeepLIIF_Testing_Set"
SCORPION = "SCORPION_dataset"
SCANNERS = ("AT2", "DP200", "GT450", "P1000", "Philips")


def load(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


def load_deepliif(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """The file holds six 512 px panels side by side: IHC first, annotation last."""
    sheet = load(path)
    return sheet[:, :512], sheet[:, -512:]


def region(path: Path) -> str:
    """DeepLIIF tiles named Lung_26000_28000_0_1 come from the region Lung_26000_28000."""
    return re.sub(r"_\d+_\d+$", "", path.stem)


def tiles_per_region(folder: Path, n: int, seed: int = 0, skip: int = 0) -> list[Path]:
    """`n` tiles from every region in a fixed random order, after leaving out the first `skip`."""
    groups: dict[str, list[Path]] = {}
    for p in sorted(folder.glob("*.png")):
        groups.setdefault(region(p), []).append(p)
    rng = np.random.default_rng(seed)
    return [groups[g][i] for g in sorted(groups)
            for i in sorted(rng.permutation(len(groups[g]))[skip:skip + n])]


def bootstrap(values, groups, stat=np.mean, n: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% interval from resampling whole groups, since tiles of one region are alike."""
    values, groups = np.asarray(values, dtype=float), np.asarray(groups)
    parts = [values[groups == g] for g in np.unique(groups)]
    rng = np.random.default_rng(seed)
    draws = [stat(np.concatenate([parts[i] for i in rng.integers(len(parts), size=len(parts))]))
             for _ in range(n)]
    return tuple(float(v) for v in np.percentile(draws, [2.5, 97.5]))


def compact(value):
    """Four decimals are plenty and keep the files small."""
    if isinstance(value, dict):
        return {k: compact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [compact(v) for v in value]
    return round(value, 4) if isinstance(value, float) else value


def save(name: str, data) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"{name}.json").write_text(json.dumps(compact(data), separators=(",", ":")) + "\n")
    print("wrote", name, len(data) if hasattr(data, "__len__") else "")


def read(name: str):
    return json.loads((RAW / f"{name}.json").read_text())
