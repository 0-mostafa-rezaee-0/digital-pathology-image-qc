"""The two scores this project needs. From the `dpscore` package (pull request #1)."""

from __future__ import annotations


def labeling_index(positive: int, total: int) -> float:
    """Ki-67 index: % of nuclei that are positive, at any intensity."""
    if total <= 0:
        raise ValueError("no cells to score")
    if not 0 <= positive <= total:
        raise ValueError("positive cells must be between 0 and all cells")
    return 100.0 * positive / total


def h_score(negative: int, weak: int, moderate: int, strong: int) -> float:
    """H-score: 1 x %weak + 2 x %moderate + 3 x %strong, from 0 to 300."""
    if min(negative, weak, moderate, strong) < 0:
        raise ValueError("counts cannot be negative")
    total = negative + weak + moderate + strong
    if total == 0:
        raise ValueError("no cells to score")
    return 100.0 * (weak + 2 * moderate + 3 * strong) / total
