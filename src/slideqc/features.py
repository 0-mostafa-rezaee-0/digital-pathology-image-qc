"""Measure an image tile: how much tissue, how sharp, what colour.

The image is cut into cells of about 128 x 128 pixels (32 micrometres at 40x). Every cell gets
the same short list of numbers. web/qc.mjs repeats these steps in JavaScript and
tests/test_web_parity.py checks that both give the same values.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import ndimage as ndi

CELL = 128  # target cell side in pixels
BLOCK = 32  # ink is judged on blocks larger than one nucleus
TISSUE_OD = 0.04  # mean optical density above glass that counts as tissue

FEATURES = (
    "tissue",       # share of the cell covered by tissue
    "od_red", "od_green", "od_blue",  # mean optical density per channel
    "od_spread",    # standard deviation of the mean optical density
    "dark",         # share of pixels with mean optical density above 0.7
    "detail_1", "detail_2", "detail_4",  # log10 energy of detail at about 1, 2 and 4 px
    "focus",        # detail_1 relative to the contrast in the cell; falls when blurred
    "green_over_red", "blue_over_green",  # colour of the absorbed light
    "gaps",         # 25th percentile of the optical density: how dark are the lightest parts
)


@dataclass
class Grid:
    """Cell measurements. `values` has shape (rows, cols, len(FEATURES))."""

    row_edges: np.ndarray
    col_edges: np.ndarray
    values: np.ndarray
    ink: np.ndarray  # share of each cell covered by pen-coloured blocks
    white: np.ndarray  # estimated glass colour, RGB
    blockiness: float  # 1 = no trace of an 8 x 8 JPEG grid, higher = stronger grid

    def feature(self, name: str) -> np.ndarray:
        return self.values[..., FEATURES.index(name)]


def edges(length: int, target: int = CELL) -> np.ndarray:
    """Cell borders: whole pixels, cells as equal as possible."""
    n = max(1, int(np.floor(length / target + 0.5)))
    return np.array([(i * length) // n for i in range(n + 1)])


def gaussian(img: np.ndarray, sigma: float) -> np.ndarray:
    """Separable Gaussian blur, kernel cut at 3 sigma, edge pixels repeated."""
    r = int(np.ceil(3 * sigma))
    x = np.arange(-r, r + 1)
    k = np.exp(-(x * x) / (2.0 * sigma * sigma))
    k /= k.sum()
    return ndi.correlate1d(ndi.correlate1d(img, k, axis=1, mode="nearest"), k, axis=0,
                           mode="nearest")


def glass_colour(rgb: np.ndarray) -> np.ndarray:
    """Brightest colour (99th percentile), but never darker than 180.

    A tile full of tissue has no glass in it. The floor stops the tissue itself from
    being mistaken for glass.
    """
    flat = rgb.reshape(-1, 3)
    rank = int(np.floor((flat.shape[0] - 1) * 0.99))
    return np.maximum(np.sort(flat, axis=0)[rank].astype(np.float64), 180.0)


def _cell_mean(img: np.ndarray, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
    total = np.add.reduceat(np.add.reduceat(img, rows[:-1], axis=0), cols[:-1], axis=1)
    return total / (np.diff(rows)[:, None] * np.diff(cols)[None, :])


def _cell_quartile(img: np.ndarray, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
    """25th percentile per cell, lower value at the rank."""
    out = np.zeros((len(rows) - 1, len(cols) - 1))
    for r, c in np.ndindex(out.shape):
        cell = np.sort(img[rows[r]:rows[r + 1], cols[c]:cols[c + 1]], axis=None)
        out[r, c] = cell[(cell.size - 1) // 4]
    return out


def ink_blocks(od: np.ndarray) -> np.ndarray:
    """Which 32 px blocks look like pen ink.

    Tissue dyes and inks absorb different colours. Blue ink absorbs red and green light and
    almost no blue light; green ink absorbs little green light; black ink absorbs all three
    equally and heavily. Haematoxylin, eosin and DAB, alone or mixed, do none of these. A
    block is larger than a nucleus, so that one dark blue nucleus is not taken for ink.
    """
    h, w = od.shape[0] // BLOCK, od.shape[1] // BLOCK
    if h == 0 or w == 0:
        return np.zeros((max(h, 1), max(w, 1)), dtype=bool)
    b = od[:h * BLOCK, :w * BLOCK].reshape(h, BLOCK, w, BLOCK, 3).mean(axis=(1, 3))
    red, green, blue = b[..., 0], b[..., 1], b[..., 2]
    total, low, high = red + green + blue, b.min(axis=2), b.max(axis=2)
    green_red, blue_red = green / (red + 0.02), blue / (red + 0.02)
    blue_ink = (total > 0.60) & (green_red < 0.92) & (blue_red < 0.25)
    green_ink = (total > 0.45) & (green_red < 0.60) & (blue_red < 0.90)
    black_ink = (low > 0.75) & (high < 1.2 * low)
    return blue_ink | green_ink | black_ink


def blockiness(rgb: np.ndarray) -> float:
    """Strength of the 8 x 8 grid that JPEG compression leaves behind.

    A grid line is a step that is larger than the steps next to it. The function averages
    such steps for each of the 8 possible grid positions and compares the strongest position
    with the other seven. It does this for columns and rows and returns the weaker result,
    because real JPEG grids run both ways.
    """
    if min(rgb.shape[:2]) < 32:
        return 1.0
    grey = rgb[..., :3].astype(np.float64).sum(axis=2)
    result = []
    for g in (grey, grey.T):
        step = np.abs(np.diff(g, axis=1))
        extra = np.maximum(step[:, 1:-1] - (step[:, :-2] + step[:, 2:]) / 2, 0).mean(axis=0)
        position = np.arange(len(extra)) % 8
        m = np.array([extra[position == i].mean() for i in range(8)])
        others = (m.sum() - m.max()) / 7
        result.append(m.max() / others if others > 1e-9 else 1.0)
    return float(min(result))


def measure(rgb: np.ndarray) -> Grid:
    if rgb.ndim != 3 or rgb.shape[2] < 3:
        raise ValueError("expected an RGB image of shape (height, width, 3)")
    rgb = rgb[..., :3]
    rows, cols = edges(rgb.shape[0]), edges(rgb.shape[1])
    white = glass_colour(rgb)
    od = np.maximum(-np.log10(np.maximum(rgb.astype(np.float64), 1.0) / white), 0.0)
    mean_od = od.mean(axis=2)

    g1, g2, g4, g8 = (gaussian(mean_od, s) for s in (1, 2, 4, 8))
    energy = [_cell_mean((a - b) ** 2, rows, cols) for a, b in ((g1, g2), (g2, g4), (g4, g8))]
    detail = [np.log10(e + 1e-8) for e in energy]

    m = _cell_mean(mean_od, rows, cols)
    spread = np.sqrt(np.maximum(_cell_mean(mean_od**2, rows, cols) - m**2, 0.0))
    r, g, b = (_cell_mean(od[..., c], rows, cols) for c in range(3))
    values = np.stack([
        _cell_mean((g2 > TISSUE_OD).astype(np.float64), rows, cols),
        r, g, b, spread,
        _cell_mean((mean_od > 0.7).astype(np.float64), rows, cols),
        *detail,
        detail[0] - np.log10(spread**2 + 1e-6),
        g / (r + 0.05), b / (g + 0.05),
        _cell_quartile(g2, rows, cols),
    ], axis=-1)

    blocks = np.kron(ink_blocks(od), np.ones((BLOCK, BLOCK)))
    full = np.zeros(mean_od.shape)
    bh, bw = min(blocks.shape[0], full.shape[0]), min(blocks.shape[1], full.shape[1])
    full[:bh, :bw] = blocks[:bh, :bw]
    return Grid(rows, cols, values, _cell_mean(full, rows, cols), white,
                blockiness(rgb))
