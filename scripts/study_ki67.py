"""Simulated defects on Ki-67 tiles: how far does the index move, and does QC notice?

Two parts, both on DeepLIIF test regions that were never used to choose a threshold.
  natural   all 598 tiles as they are: QC call against the error versus the annotation
  defects   2 tiles from each of the 47 regions, damaged by known amounts

The rules were revised once. Version 1 was tested on two other tiles per region, and its raw
results are kept in results/raw/*_v1.json. The numbers in results/metrics.md come from
version 2 on tiles that version 1 had not seen.
"""

import sys
from multiprocessing import Pool

import numpy as np
from _common import DATA, DEEPLIIF_TEST, WORKERS, load_deepliif, region, save, tiles_per_region

from slideqc.degrade import DEFECTS
from slideqc.ground_truth import true_index
from slideqc.run import check_and_score


def describe(s) -> dict:
    return {"index": s.index_all, "index_usable": s.index_usable,
            "nuclei": len(s.keep), "nuclei_usable": int(s.keep.sum()),
            "h_score": s.result.summary["h_score"], "call": s.call, "reasons": s.reasons,
            "image_call": s.report.call, "usable_share": s.report.numbers["usable_share"],
            "nuclear_stain": s.nuclear_stain, "focus": float(np.median(s.report.grid.feature("focus"))),
            "blockiness": s.report.numbers["blockiness"]}


def natural(path) -> dict:
    rgb, mask = load_deepliif(path)
    truth, annotated = true_index(mask)
    return {"tile": path.stem, "region": region(path), "true_index": truth,
            "annotated": annotated, **describe(check_and_score(rgb))}


def defects(path) -> list[dict]:
    rgb, mask = load_deepliif(path)
    truth, _ = true_index(mask)
    clean = check_and_score(rgb)
    rows = []
    for name, (damage, amounts, _) in DEFECTS.items():
        for amount in amounts:
            s = check_and_score(damage(rgb, amount))
            # The undamaged tile, counted in the same usable cells: separates the effect of
            # the defect from the effect of looking at a smaller area.
            same_area = s.report.usable_at(clean.result.centroids[:, 0],
                                           clean.result.centroids[:, 1])
            reference = 100 * clean.result.positive[same_area].mean() if same_area.any() else None
            rows.append({"tile": path.stem, "region": region(path), "defect": name,
                         "amount": amount, "true_index": truth, "clean_index": clean.index_all,
                         "clean_nuclei": len(clean.keep), "clean_call": clean.call,
                         "clean_h_score": clean.result.summary["h_score"],
                         "clean_index_same_area": reference, **describe(s)})
    return rows


if __name__ == "__main__":
    folder = DATA / DEEPLIIF_TEST
    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    with Pool(WORKERS) as pool:
        if part in ("natural", "all"):
            save("ki67_natural", pool.map(natural, sorted(folder.glob("*.png")), chunksize=4))
        if part in ("defects", "all"):
            tiles = tiles_per_region(folder, 2, skip=2)  # version 1 used the first two
            save("ki67_defects", sum(pool.map(defects, tiles, chunksize=1), []))
