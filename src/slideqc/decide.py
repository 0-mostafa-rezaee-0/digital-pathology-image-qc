"""Turn measurements into a call: pass, review or reject, always with reasons.

Cell rules decide which parts of the image are usable. Image rules look at things that
affect every pixel at once (compression, lamp, colour cast). All numbers live in
thresholds.json; docs/lesson.md explains where they come from.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .features import Grid, measure

THRESHOLDS_FILE = Path(__file__).with_name("thresholds.json")
FLAGS = ("ok", "empty", "ink", "thick", "blurred")  # codes 0 to 4 in Report.cells


@dataclass
class Report:
    call: str  # "pass", "review" or "reject"
    reasons: list[str]
    cells: np.ndarray  # code per cell, see FLAGS
    grid: Grid
    numbers: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)  # worth knowing, but no reason to stop

    @property
    def usable(self) -> np.ndarray:
        return self.cells == 0

    def usable_at(self, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
        """Is the cell under each point usable? For keeping or dropping nuclei."""
        r = np.clip(np.searchsorted(self.grid.row_edges, rows, side="right") - 1,
                    0, self.cells.shape[0] - 1)
        c = np.clip(np.searchsorted(self.grid.col_edges, cols, side="right") - 1,
                    0, self.cells.shape[1] - 1)
        return self.usable[r, c]


def load_thresholds(stain: str = "ihc") -> dict:
    """Shared limits plus the ones for this stain: "ihc" (brown and blue) or "he"."""
    everything = json.loads(THRESHOLDS_FILE.read_text())
    per_stain = everything.pop("stain")
    if stain not in per_stain:
        raise ValueError(f"unknown stain {stain!r}, expected one of {sorted(per_stain)}")
    return {**everything, **per_stain[stain]}


def flag_cells(grid: Grid, t: dict) -> np.ndarray:
    """One code per cell. Ink wins over thick, thick wins over blurred.

    A fold stacks several layers, so even the light gaps between the nuclei turn dark. A cell
    counts as thick when it is dark on average, when its gaps are dark, or when its gaps are
    twice as dark as in the typical cell of the same image.
    """
    mean_od = (grid.feature("od_red") + grid.feature("od_green") + grid.feature("od_blue")) / 3
    cells = np.zeros(mean_od.shape, dtype=np.int64)
    blurred = (grid.feature("focus") < t["focus_cell"]) | \
        (grid.feature("detail_1") < t["detail_cell"])
    cells[blurred] = FLAGS.index("blurred")
    gaps = grid.feature("gaps")
    typical = np.sort(gaps, axis=None)[(gaps.size - 1) // 2]
    layered = (gaps > t["gaps_cell"]) | \
        ((gaps > 2 * typical) & (gaps > t["gaps_relative_floor"]))
    cells[layered | (mean_od > t["thick_cell"])] = FLAGS.index("thick")
    cells[grid.feature("tissue") < t["tissue_cell"]] = FLAGS.index("empty")
    cells[grid.ink >= t["ink_cell"]] = FLAGS.index("ink")
    return cells


def check(rgb: np.ndarray, stain: str = "ihc", thresholds: dict | None = None) -> Report:
    t = thresholds or load_thresholds(stain)
    grid = measure(rgb)
    cells = flag_cells(grid, t)
    n = cells.size
    empty = int((cells == FLAGS.index("empty")).sum())
    counted = n - empty
    share = {f: float((cells == FLAGS.index(f)).sum() / counted) if counted else 0.0
             for f in ("ink", "thick", "blurred")}
    flagged = sum(share.values())
    glass = grid.white
    numbers = {
        "cells": n, "tissue_cells": counted,
        "tissue_share": float(grid.feature("tissue").mean()),
        "usable_share": 1.0 - flagged if counted else 0.0,
        "ink_share": share["ink"], "thick_share": share["thick"], "blurred_share": share["blurred"],
        "blockiness": grid.blockiness,
        "glass_darkest": float(glass.min()), "glass_cast": float(glass.max() - glass.min()),
    }

    reject, review = [], []
    if counted / n < t["tissue_reject"]:
        reject.append("Almost no tissue in the image")
    elif flagged > 1 - t["usable_reject"]:
        reject.append(f"Only {100 * (1 - flagged):.0f}% of the tissue is usable")
    words = {"blurred": "out of focus", "thick": "too dark (fold, clot or thick tissue)",
             "ink": "covered by pen ink"}
    for name in ("ink", "thick", "blurred"):
        if share[name] > 0 and (flagged > t["flagged_review"]):
            review.append(f"{100 * share[name]:.0f}% of the tissue is {words[name]}")
    if grid.blockiness > t["blockiness_review"]:
        review.append("Heavy JPEG compression")
    # The score divides by the glass colour, and in the study neither a dark scan nor a colour
    # cast moved it. So these are notes for the reader and do not change the call.
    notes = []
    if glass.min() < t["glass_dark_note"]:
        notes.append("The background is dark or tinted, or there is no clear glass to compare with")
    if glass.max() - glass.min() > t["glass_cast_note"]:
        notes.append("Colour cast")
    call = "reject" if reject else "review" if review else "pass"
    return Report(call, reject + review, cells, grid, numbers, notes)
