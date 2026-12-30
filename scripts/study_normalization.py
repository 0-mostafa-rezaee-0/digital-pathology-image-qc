"""Does stain normalization help?

  ihc       Ki-67 tiles with a simulated stain or colour change (DeepLIIF test regions)
  scanners  the same H&E tissue on five real scanners (SCORPION, slides 25 to 48)
"""

import sys
from multiprocessing import Pool

from _common import (
    DATA,
    DEEPLIIF_TEST,
    SCANNERS,
    SCORPION,
    WORKERS,
    load,
    load_deepliif,
    region,
    save,
    tiles_per_region,
)

from slideqc import check
from slideqc.degrade import DEFECTS
from slideqc.ground_truth import true_index
from slideqc.ki67 import score_image
from slideqc.normalize import METHODS, fit
from slideqc.nuclei_he import count_nuclei

CONDITIONS = (("none", 0), ("stain", -40), ("stain", 40), ("warm", 20))
# Development tiles with a low (6%), a middle (15%) and a high (35%) annotated index.
IHC_REFERENCES = ("Lung_24000_20000_1_0", "Lung_24000_26000_0_0", "Bladder_22000_40000_0_3")
HE_REFERENCE = "slide_1/sample_1/AT2.jpg"

_refs: dict = {}


def references() -> dict:
    if not _refs:
        folder = DATA / "DeepLIIF_Training_Set"
        for name in IHC_REFERENCES:
            _refs[name] = fit(load_deepliif(folder / f"{name}.png")[0])
        _refs["he"] = fit(load(DATA / SCORPION / HE_REFERENCE))
    return _refs


def ihc(path) -> list[dict]:
    rgb, mask = load_deepliif(path)
    truth, _ = true_index(mask)
    clean = score_image(rgb).summary["labeling_index"]
    rows = []
    for change, amount in CONDITIONS:
        image = rgb if change == "none" else DEFECTS[change][0](rgb, amount)
        variants = [("none", "", image), ("white_balance", "", METHODS["white_balance"](image))]
        for method in ("reinhard", "macenko"):
            for ref in IHC_REFERENCES:
                try:
                    variants.append((method, ref, METHODS[method](image, references()[ref])))
                except ValueError:
                    rows.append({"tile": path.stem, "region": region(path), "change": change,
                                 "amount": amount, "method": method, "reference": ref,
                                 "index": None, "clean_index": clean, "true_index": truth})
        for method, ref, picture in variants:
            rows.append({"tile": path.stem, "region": region(path), "change": change,
                         "amount": amount, "method": method, "reference": ref,
                         "index": score_image(picture).summary["labeling_index"],
                         "clean_index": clean, "true_index": truth})
    return rows


def scanners(folder) -> list[dict]:
    rows = []
    for scanner in SCANNERS:
        full = load(folder / f"{scanner}.jpg")
        report = check(full, stain="he")
        image = full[256:768, 256:768]
        row = {"slide": folder.parent.name, "sample": folder.name, "scanner": scanner,
               "call": report.call, "reasons": report.reasons,
               "focus": [float(v) for v in report.grid.feature("focus").ravel()[::4]],
               "detail_1": [float(v) for v in report.grid.feature("detail_1").ravel()[::4]],
               "glass": report.grid.white.tolist(), "none": count_nuclei(image)}
        for method, normalize in METHODS.items():
            try:
                row[method] = count_nuclei(normalize(image, references()["he"]))
            except ValueError:
                row[method] = None
        rows.append(row)
    return rows


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    with Pool(WORKERS) as pool:
        if part in ("scanners", "all"):
            samples = [DATA / SCORPION / f"slide_{s}" / f"sample_{k}"
                       for s in range(25, 49) for k in (1, 3, 5, 7, 9)]
            save("scanners", sum(pool.map(scanners, samples, chunksize=1), []))
        if part in ("ihc", "all"):
            tiles = tiles_per_region(DATA / DEEPLIIF_TEST, 2)
            save("normalization_ihc", sum(pool.map(ihc, tiles, chunksize=1), []))
