"""Draw the flagged cells on top of the image."""

from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

from .decide import FLAGS, Report

COLOURS = {"ink": (0, 114, 178), "thick": (213, 94, 0), "blurred": (204, 121, 167)}


def draw(rgb: np.ndarray, report: Report) -> Image.Image:
    image = Image.fromarray(rgb[..., :3])
    pen = ImageDraw.Draw(image, "RGBA")
    rows, cols = report.grid.row_edges, report.grid.col_edges
    for (r, c), code in np.ndenumerate(report.cells):
        if FLAGS[code] in COLOURS:
            colour = COLOURS[FLAGS[code]]
            pen.rectangle([int(cols[c]), int(rows[r]), int(cols[c + 1]) - 1, int(rows[r + 1]) - 1],
                          fill=(*colour, 70), outline=(*colour, 255), width=3)
    return image
