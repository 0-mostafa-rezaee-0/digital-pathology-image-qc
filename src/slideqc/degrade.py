"""Damage an image by a known amount.

Every function takes an RGB uint8 image and one number, `amount`. Zero means no change.
web/degrade.mjs repeats them for the browser, except JPEG, where the browser uses its own
encoder. All geometry is fixed, so the same amount always gives the same image.
"""

from __future__ import annotations

import io

import numpy as np
from PIL import Image

from .features import gaussian


def _to_uint8(img: np.ndarray) -> np.ndarray:
    return np.floor(np.clip(img, 0, 255) + 0.5).astype(np.uint8)


def _blur(img: np.ndarray, sigma: float) -> np.ndarray:
    return np.stack([gaussian(img[..., c].astype(np.float64), sigma) for c in range(3)], axis=-1)


def _grid(shape) -> tuple[np.ndarray, np.ndarray]:
    """Pixel centres scaled so that the image runs from 0 to 1 in both directions."""
    h, w = shape[:2]
    return np.meshgrid((np.arange(h) + 0.5) / h, (np.arange(w) + 0.5) / w, indexing="ij")


def _band(shape, area: float) -> np.ndarray:
    """A wavy vertical band that covers about `area` (0 to 1) of the image."""
    y, x = _grid(shape)
    centre = 0.5 + 0.08 * np.sin(2 * np.pi * y)
    return np.abs(x - centre) <= area / 2


def blur(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Out of focus everywhere. `amount` is the Gaussian sigma in pixels at 40x."""
    return rgb.copy() if amount <= 0 else _to_uint8(_blur(rgb, amount))


def local_blur(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Out of focus (sigma 5 px) in a band that covers `amount` percent of the image."""
    band = _band(rgb.shape, amount / 100)
    return np.where(band[..., None], blur(rgb, 5.0), rgb)


def stain(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Stain `amount` percent stronger (positive) or weaker (negative) than the original."""
    light = np.maximum(rgb.astype(np.float64), 1.0) / 255.0
    return rgb.copy() if amount == 0 else _to_uint8(255.0 * light ** (1 + amount / 100))


def warm(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Colour cast: red up and blue down by `amount` percent (negative gives a cool cast)."""
    gain = np.array([1 + amount / 100, 1.0, 1 - amount / 100])
    return _to_uint8(rgb * gain)


def dark(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Lamp or exposure `amount` percent darker, all channels alike."""
    return _to_uint8(rgb * (1 - amount / 100))


def jpeg(rgb: np.ndarray, amount: float) -> np.ndarray:
    """JPEG compression. `amount` is 100 minus the quality setting."""
    if amount <= 0:
        return rgb.copy()
    buffer = io.BytesIO()
    Image.fromarray(rgb).save(buffer, "JPEG", quality=int(100 - amount), subsampling=2)
    return np.asarray(Image.open(buffer).convert("RGB"))


INK = {"blue": (0.28, 0.33, 0.80), "green": (0.18, 0.60, 0.35), "black": (0.12, 0.12, 0.13)}


def pen(rgb: np.ndarray, amount: float, colour: str = "blue") -> np.ndarray:
    """See-through marker ink over a band that covers `amount` percent of the image."""
    band = _band(rgb.shape, amount / 100)
    return np.where(band[..., None], _to_uint8(rgb * np.array(INK[colour])), rgb)


def fold(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Tissue folded onto itself: a mirrored second layer, slightly out of focus."""
    band = _band(rgb.shape, amount / 100)
    glass = np.maximum(np.sort(rgb.reshape(-1, 3), axis=0)[
        int(np.floor((rgb.shape[0] * rgb.shape[1] - 1) * 0.99))], 180).astype(np.float64)
    soft = _blur(rgb, 1.5)
    layered = soft * soft[:, ::-1] * soft[::-1] / glass**2  # three layers of tissue
    return np.where(band[..., None], _to_uint8(layered), rgb)


def bubble(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Air bubble: a circle of washed-out, soft tissue with a dark rim."""
    y, x = _grid(rgb.shape)
    distance = np.sqrt((x - 0.5) ** 2 + (y - 0.5) ** 2)
    radius = np.sqrt(amount / 100 / np.pi)
    inside = distance < radius
    rim = inside & (distance > radius - 0.012)
    out = np.where(inside[..., None], 0.45 * _blur(rgb, 2.5) + 0.55 * 215.0, rgb)
    return _to_uint8(np.where(rim[..., None], 60.0, out))


def lost_tissue(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Tissue torn away: bare glass over a band that covers `amount` percent."""
    band = _band(rgb.shape, amount / 100)
    glass = np.sort(rgb.reshape(-1, 3), axis=0)[
        int(np.floor((rgb.shape[0] * rgb.shape[1] - 1) * 0.99))]
    return np.where(band[..., None], glass, rgb).astype(np.uint8)


# name: (function, amounts used in the study, unit)
DEFECTS = {
    "blur": (blur, (0.5, 1, 1.5, 2, 3, 4, 6), "sigma, px"),
    "local_blur": (local_blur, (10, 25, 50, 75), "% of tile"),
    "jpeg": (jpeg, (20, 40, 60, 80, 90, 95), "100 - quality"),
    "stain": (stain, (-60, -40, -20, 20, 40, 80), "% stain change"),
    "warm": (warm, (-20, -10, 10, 20), "% colour cast"),
    "dark": (dark, (10, 20, 40), "% darker"),
    "pen": (pen, (5, 10, 25, 50), "% of tile"),
    "fold": (fold, (5, 10, 25, 50), "% of tile"),
    "bubble": (bubble, (5, 10, 25, 50), "% of tile"),
    "lost_tissue": (lost_tissue, (25, 50, 75, 90), "% of tile"),
}
