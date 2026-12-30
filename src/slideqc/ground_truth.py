"""Read the DeepLIIF annotation panel. From the `dpscore` package (pull request #1)."""

from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi


def true_index(mask_rgb: np.ndarray, min_area: int = 30) -> tuple[float, int]:
    """Annotated Ki-67 index in percent and the number of annotated nuclei.

    In the panel, red = positive nucleus, blue = negative, green = outline.
    """
    m = mask_rgb.astype(int)
    not_green = m[..., 1] < 100
    counts = []
    for channel in (0, 2):
        labels, n = ndi.label((m[..., channel] > 150) & not_green)
        counts.append(int((np.bincount(labels.ravel())[1:] >= min_area).sum()) if n else 0)
    total = sum(counts)
    return (100.0 * counts[0] / total if total else float("nan")), total
