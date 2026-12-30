"""Three ways to make images from different scanners or stain batches look alike.

- `white_balance`: divide by the glass colour. Touches the lamp and scanner, not the stain.
- `reinhard`: match the mean and spread of each optical density channel to a reference.
  Reinhard et al. (2001) used the l-alpha-beta colour space; optical density keeps the same
  idea and needs no colour conversion.
- `macenko`: find the two stain colours in the image, then swap in the reference colours and
  scale each stain so that its 99th percentile equals the reference (Macenko et al., 2009).

Reinhard and Macenko force every image to the *same amount* of stain. That is the point for
H&E, and a risk for IHC, where the amount of brown is the measurement.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .features import TISSUE_OD, glass_colour


@dataclass(frozen=True)
class Reference:
    mean: np.ndarray  # per optical density channel, tissue pixels only
    std: np.ndarray
    stains: np.ndarray  # 2 x 3, unit rows
    top: np.ndarray  # 99th percentile of each stain


def _od(rgb: np.ndarray) -> np.ndarray:
    return -np.log10(np.maximum(rgb.astype(np.float64), 1.0) / glass_colour(rgb))


def _to_rgb(od: np.ndarray) -> np.ndarray:
    return np.floor(np.clip(255.0 * 10.0 ** -od, 0, 255) + 0.5).astype(np.uint8)


def _stains(od: np.ndarray, beta: float = 0.10, alpha: float = 1.0) -> np.ndarray:
    """Macenko: the two extreme directions of the tissue pixels in their best-fit plane."""
    pixels = od.reshape(-1, 3)
    pixels = pixels[pixels.min(axis=1) > beta]
    if len(pixels) < 100:
        raise ValueError("not enough stained tissue to estimate the stain colours")
    _, vectors = np.linalg.eigh(np.cov(pixels.T))
    plane = vectors[:, [2, 1]]
    if plane[:, 0].sum() < 0:
        plane[:, 0] *= -1
    angle = np.arctan2(pixels @ plane[:, 1], pixels @ plane[:, 0])
    low, high = np.percentile(angle, [alpha, 100 - alpha])
    ends = [plane @ np.array([np.cos(a), np.sin(a)]) for a in (low, high)]
    ends = [np.maximum(e, 0) / np.linalg.norm(np.maximum(e, 0)) for e in ends]
    return np.stack(sorted(ends, key=lambda e: -e[0]))  # most red-absorbing (blue dye) first


def _concentrations(od: np.ndarray, stains: np.ndarray) -> np.ndarray:
    return np.maximum(od.reshape(-1, 3) @ np.linalg.pinv(stains), 0.0)


def fit(rgb: np.ndarray) -> Reference:
    """Describe a reference image."""
    od = _od(rgb)
    tissue = od[od.mean(axis=2) > TISSUE_OD]
    stains = _stains(od)
    return Reference(tissue.mean(axis=0), tissue.std(axis=0), stains,
                     np.percentile(_concentrations(od, stains), 99, axis=0))


def white_balance(rgb: np.ndarray, reference: Reference | None = None) -> np.ndarray:
    return _to_rgb(np.maximum(_od(rgb), 0.0))


def reinhard(rgb: np.ndarray, reference: Reference) -> np.ndarray:
    od = _od(rgb)
    tissue = od.mean(axis=2) > TISSUE_OD
    if tissue.sum() < 100:
        return _to_rgb(np.maximum(od, 0.0))
    mean, std = od[tissue].mean(axis=0), od[tissue].std(axis=0)
    matched = (od - mean) / np.maximum(std, 1e-6) * reference.std + reference.mean
    return _to_rgb(np.where(tissue[..., None], np.maximum(matched, 0.0), np.maximum(od, 0.0)))


def macenko(rgb: np.ndarray, reference: Reference) -> np.ndarray:
    od = _od(rgb)
    conc = _concentrations(od, _stains(od))
    top = np.maximum(np.percentile(conc, 99, axis=0), 1e-6)
    return _to_rgb(((conc / top * reference.top) @ reference.stains).reshape(od.shape))


METHODS = {"white_balance": white_balance, "reinhard": reinhard, "macenko": macenko}
