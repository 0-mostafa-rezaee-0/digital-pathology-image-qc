"""Build web/: copy settings, cut the sample images, and write study.json from metrics.json.

python scripts/build_web.py              settings and study numbers only
python scripts/build_web.py --samples    also re-create web/samples from the full data
"""

import json
import shutil
import sys

from _common import DATA, DEEPLIIF_TEST, ROOT, SCORPION
from PIL import Image

from slideqc.decide import THRESHOLDS_FILE
from slideqc.ki67.pipeline import PARAMS_FILE

WEB = ROOT / "web"
SAMPLES = [
    # file, title, stain, source file, crop box or None
    ("ki67_30.png", "Ki-67, about 30% brown", "ihc", f"{DEEPLIIF_TEST}/Lung_26000_36000_0_0.png",
     (0, 0, 512, 512)),
    ("ki67_15.png", "Ki-67, about 15% brown", "ihc", f"{DEEPLIIF_TEST}/Bladder_38000_42000_0_1.png",
     (0, 0, 512, 512)),
    ("ki67_6.png", "Ki-67, about 6% brown", "ihc", f"{DEEPLIIF_TEST}/Bladder_48000_56000_0_1.png",
     (0, 0, 512, 512)),
    ("he_at2.png", "H&E, scanner 1", "he", f"{SCORPION}/slide_30/sample_1/AT2.jpg",
     (256, 256, 768, 768)),
    ("he_gt450.png", "Same tissue, scanner 2", "he", f"{SCORPION}/slide_30/sample_1/GT450.jpg",
     (256, 256, 768, 768)),
    ("real_blur.png", "Real blur", "he", "histoartifacts/test__blur__test_blur_1004.png", None),
    ("real_fold.png", "Real fold", "he", "histoartifacts/test__fold__test_fold_102.png", None),
    ("real_bubble.png", "Real air bubble", "he", "histoartifacts/test__bubble__test_bubble_137.png",
     None),
]
REAL_NAMES = {"blur": "Blur", "fold": "Tissue fold", "blood": "Blood", "damage": "Damaged tissue",
              "bubble": "Air bubble", "artifact_free": "No defect (should be 0%)"}


def study(m: dict) -> dict:
    defects, warning = m["defects"], m["defects"]["warning"]
    out = {"defects": {}}
    for name, d in defects["by_defect"].items():
        points = [{k: p[k] for k in ("amount", "mean", "p90", "flagged", "nuclei")}
                  for p in d["points"]]
        if d["points"][0]["amount"] < 0:  # both directions: put the untouched image in between
            points.append({"amount": 0, "mean": 0.0, "p90": 0.0, "nuclei": 100.0,
                           "flagged": warning["clean_flagged"]})
        else:
            points.insert(0, {"amount": 0, "mean": 0.0, "p90": 0.0, "nuclei": 100.0,
                              "flagged": warning["clean_flagged"]})
        points.sort(key=lambda p: p["amount"])
        worst = max(d["points"], key=lambda p: p["mean"])
        out["defects"][name] = {
            "unit": d["unit"], "points": points,
            "summary": f"Change of the Ki-67 index in percentage points, measured on "
                       f"{defects['tiles']} tiles that were not used to set the rules. At the worst "
                       f"amount tested, the index moved by {worst['mean']:.1f} points on average and "
                       f"the check held back {worst['flagged']:.0f}% of the tiles."}
    h = m["real"]["histoartifacts"]
    out["real"] = [{"name": REAL_NAMES[k], "n": h[k]["n"], "flagged": h[k]["flagged"]}
                   for k in REAL_NAMES]
    norm = m["normalization"]["conditions"]["none_0"]
    out["limits"] = [
        f"Of the damaged tiles whose index moved by more than 5 points, the check held back "
        f"{warning['harmed_flagged']:.0f}%. It also held back {warning['unharmed_flagged']:.0f}% of "
        f"the damaged tiles whose index hardly moved.",
        f"Even on untouched tiles the score itself is off by {m['natural']['mean_abs_error']:.1f} "
        f"points on average ({m['natural']['tiles']} tiles). Good image quality does not make a "
        f"score right.",
        f"Matching colours to a reference image, a common fix for H&E, raised that error from "
        f"{norm['none']['error']:.1f} to {norm['macenko']['error']:.1f} points for Ki-67.",
        "The table shows real defects in H&E patches from one hospital. Real air bubbles and damaged "
        "tissue are mostly missed.",
    ]
    return out


def main() -> None:
    (WEB / "samples").mkdir(parents=True, exist_ok=True)
    shutil.copy(THRESHOLDS_FILE, WEB / "thresholds.json")
    shutil.copy(PARAMS_FILE, WEB / "params.json")
    if "--samples" in sys.argv:
        for name, _, _, source, box in SAMPLES:
            image = Image.open(DATA / source).convert("RGB")
            (image.crop(box) if box else image).save(WEB / "samples" / name, optimize=True)
    (WEB / "samples" / "index.json").write_text(json.dumps(
        [{"file": f, "title": t, "stain": s, "source": src} for f, t, s, src, _ in SAMPLES],
        indent=1) + "\n")
    metrics = json.loads((ROOT / "results" / "metrics.json").read_text())
    (WEB / "study.json").write_text(json.dumps(study(metrics)) + "\n")


if __name__ == "__main__":
    main()
