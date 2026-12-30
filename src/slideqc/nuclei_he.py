"""Count nuclei in H&E, as a second score for the scanner study.

Uses the same segmentation as the Ki-67 code, on the haematoxylin channel only. The number
is a cellularity estimate: there is no ground truth for it here, so the study asks only
whether five scanners give the same answer for the same tissue.
"""

from __future__ import annotations

import numpy as np

from .features import glass_colour
from .ki67.pipeline import Params
from .ki67.segment import nuclear_mask, split_touching

HEMATOXYLIN = np.array([0.65, 0.70, 0.29])  # Ruifrok & Johnston (2001)
EOSIN = np.array([0.07, 0.99, 0.11])


def hematoxylin(rgb: np.ndarray) -> np.ndarray:
    od = np.maximum(-np.log10(np.maximum(rgb.astype(np.float64), 1.0) / glass_colour(rgb)), 0.0)
    h, e = HEMATOXYLIN / np.linalg.norm(HEMATOXYLIN), EOSIN / np.linalg.norm(EOSIN)
    third = np.cross(h, e)
    matrix = np.stack([h, e, third / np.linalg.norm(third)])
    return np.maximum((od @ np.linalg.inv(matrix))[..., 0], 0.0)


def count_nuclei(rgb: np.ndarray) -> int:
    p = Params.load()
    mask = nuclear_mask(hematoxylin(rgb), p.smooth, p.local, p.offset, p.min_area)
    labels = split_touching(mask, p.seed_smooth, p.seed_radius)
    return int((np.bincount(labels.ravel())[1:] >= p.min_area).sum())
