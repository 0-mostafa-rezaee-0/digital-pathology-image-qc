"""Check an image, score it, and score again without the flagged regions."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .decide import Report, check, load_thresholds
from .ki67 import Params, Result, score_image
from .ki67.stain import separate


@dataclass
class ScoredReport:
    report: Report
    result: Result
    keep: np.ndarray  # per nucleus: does it lie in a usable cell?
    call: str
    reasons: list[str]
    nuclear_stain: float | None  # median optical density (blue + brown) of the nuclei

    @property
    def index_all(self) -> float | None:
        return self.result.summary["labeling_index"]

    @property
    def index_usable(self) -> float | None:
        """Ki-67 index from the nuclei in usable cells only."""
        return float(100 * self.result.positive[self.keep].mean()) if self.keep.any() else None


def nuclear_stain(rgb: np.ndarray, result: Result) -> float | None:
    """How darkly a typical nucleus is stained. Low or high values point at the staining run."""
    n = len(result.dab)
    if n == 0:
        return None
    blue, _ = separate(rgb, Params.load().white_percentile)
    flat = result.labels.ravel()
    mean_blue = np.bincount(flat, weights=blue.ravel(), minlength=n + 1)[1:] / \
        np.bincount(flat, minlength=n + 1)[1:]
    return float(np.sort(mean_blue + result.dab)[(n - 1) // 2])


def check_and_score(rgb: np.ndarray, thresholds: dict | None = None) -> ScoredReport:
    """For Ki-67 IHC tiles at 40x."""
    t = thresholds or load_thresholds("ihc")
    report, result = check(rgb, thresholds=t), score_image(rgb)
    keep = report.usable_at(result.centroids[:, 0], result.centroids[:, 1]) \
        if len(result.centroids) else np.zeros(0, dtype=bool)
    call, reasons = report.call, list(report.reasons)
    if keep.sum() < t["nuclei_review"]:
        reasons.append(f"Only {int(keep.sum())} usable nuclei, so chance alone can move the index")
    depth = nuclear_stain(rgb, result)
    if depth is not None and depth < t["nuclei_pale_review"]:
        reasons.append("Nuclei are stained much paler than usual")
    if depth is not None and depth > t["nuclei_dark_review"]:
        reasons.append("Nuclei are stained much darker than usual")
    if reasons and call == "pass":
        call = "review"
    return ScoredReport(report, result, keep, call, reasons, depth)
