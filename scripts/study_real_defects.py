"""Real defects: does QC notice blur, folds, blood, bubbles, damage and pen marks?

  histoartifacts  1,628 patches of 224 px, six classes, one hospital (Kanwal), test split
  tcga_focus      patches labelled in focus / out of focus, one per slide (TCGA@Focus)
  marker          patches with real pen marks from TCGA@Focus, up to four per slide
  focuspath       360 images of 45 places at eight focus depths (FocusPath)
  painted         three slides with painted-on pen, fold and blur: SIMULATED by their authors
"""

import sys
from multiprocessing import Pool

import numpy as np
from _common import DATA, WORKERS, load, save
from PIL import Image

from slideqc import check
from slideqc.decide import FLAGS


def flags(report) -> dict:
    """Share of all cells per flag. Image-level glass rules are left out: small patches
    often hold no glass at all."""
    return {f: float((report.cells == i).mean()) for i, f in enumerate(FLAGS)}


def one(job) -> dict:
    path, info = job
    rgb = load(path)
    if rgb.max() == 0:  # almost a third of the sampled TCGA@Focus files are entirely black
        return {**info, "black": True}
    report = check(rgb, stain="he")
    return {**info, **flags(report), "focus": float(np.median(report.grid.feature("focus"))),
            "detail_1": float(np.median(report.grid.feature("detail_1")))}


def histoartifacts():
    for p in sorted((DATA / "histoartifacts").glob("*__*.png")):
        split, label, _ = p.name.split("__")
        if split in ("validation", "test"):
            yield p, {"split": split, "label": label, "file": p.name}


def tcga_focus():
    for p in sorted((DATA / "tcga_focus").glob("*.png")):
        parts = p.name.split("__")
        yield p, {"label": parts[2], "organ": parts[3], "slide": parts[4]}


def marker():
    for p in sorted((DATA / "tcga_marker").glob("*.png")):
        parts = p.name.split("__")
        yield p, {"label": parts[2], "slide": parts[-2]}


def focuspath():
    import openpyxl
    sheet = openpyxl.load_workbook(DATA / "focuspath_info.xlsx", read_only=True)["Sheet1"]
    level = {str(r[0]).rsplit(".", 1)[0]: r[6] for r in sheet.iter_rows(min_row=2, values_only=True)}
    for p in sorted((DATA / "focuspath").glob("Slide*.png")):
        yield p, {"image": p.stem, "slide": p.stem[:7], "level": level[p.stem]}


def painted(folder) -> dict:
    """Score every 1024 px field at 1 or 2 micrometres per pixel against the painted map."""
    import tifffile
    image = tifffile.TiffFile(folder / "slide.tif").pages[1].asarray()
    classes = np.asarray(Image.open(folder / "classes.png"))
    out = {"packet": folder.name, "pen_cells": 0, "pen_found": 0, "clean_cells": 0,
           "clean_called_pen": 0}
    for y in range(0, image.shape[0] - 1023, 1024):
        for x in range(0, image.shape[1] - 1023, 1024):
            report = check(image[y:y + 1024, x:x + 1024], stain="he")
            truth = (classes[y:y + 1024, x:x + 1024] == 2).reshape(8, 128, 8, 128).mean((1, 3))
            ink = report.cells == FLAGS.index("ink")
            out["pen_cells"] += int((truth > 0.99).sum())
            out["pen_found"] += int((ink & (truth > 0.99)).sum())
            out["clean_cells"] += int((truth == 0).sum())
            out["clean_called_pen"] += int((ink & (truth == 0)).sum())
    return out


if __name__ == "__main__":
    wanted = sys.argv[1:] or ["histoartifacts", "tcga_focus", "marker", "focuspath", "painted"]
    with Pool(WORKERS) as pool:
        for name in wanted:
            if name == "painted":
                folders = sorted(p.parent for p in (DATA / "painted").glob("*/classes.png"))
                save("real_painted", pool.map(painted, folders, chunksize=1))
            else:
                save(f"real_{name}", pool.map(one, list(globals()[name]()), chunksize=8))
