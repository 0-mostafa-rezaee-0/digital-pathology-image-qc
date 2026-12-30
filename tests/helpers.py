"""Synthetic tiles, so that the tests need no downloads."""

import numpy as np

GLASS = np.array([228.0, 236.0, 230.0])
BLUE = np.array([0.30, 0.24, 0.12])  # optical density of a blue nucleus
BROWN = np.array([0.35, 0.45, 0.60])


def tile(size=512, step=48, brown_every=4, texture=0.03, seed=0) -> np.ndarray:
    """Round blue and brown nuclei on faintly stained, slightly rough tissue."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[:size, :size]
    od = 0.05 + rng.normal(0, texture, (size, size, 1)) * np.ones(3)
    k = 0
    for cy in range(step // 2, size, step):
        for cx in range(step // 2, size, step):
            inside = (y - cy) ** 2 + (x - cx) ** 2 < 11**2
            od[inside] += BROWN if k % brown_every == 0 else BLUE
            k += 1
    od[:40, :40] = 0  # a corner of bare glass
    return np.clip(np.rint(GLASS * 10 ** -np.maximum(od, 0)), 0, 255).astype(np.uint8)
