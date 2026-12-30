"""Ki-67 labelling index. Copied from the `dpscore` package of pull request #1 in the same
repository (branch feat/ki67-digital-score) so that this project stands alone."""

from .pipeline import Params, Result, score_image

__all__ = ["Params", "Result", "score_image"]
