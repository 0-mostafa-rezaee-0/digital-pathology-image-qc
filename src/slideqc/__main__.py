"""Command line: python -m slideqc image.png [--stain he] [--overlay out.png] [--json]"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from .decide import check
from .overlay import draw
from .run import check_and_score

IMAGES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="slideqc", description=__doc__)
    parser.add_argument("path", type=Path, help="an image, or a folder of images")
    parser.add_argument("--stain", choices=["ihc", "he"], default="ihc",
                        help="ihc: brown and blue, also scored for Ki-67. he: checked only")
    parser.add_argument("--overlay", type=Path, help="save the image with its flagged cells")
    parser.add_argument("--json", action="store_true", help="one JSON object per image")
    args = parser.parse_args(argv)

    files = sorted(p for p in args.path.iterdir() if p.suffix.lower() in IMAGES) \
        if args.path.is_dir() else [args.path]
    if not files:
        parser.error(f"no images in {args.path}")
    if args.overlay and len(files) > 1:
        parser.error("--overlay works with a single image")

    for path in files:
        rgb = np.asarray(Image.open(path).convert("RGB"))
        out = {"file": path.name}
        if args.stain == "ihc":
            scored = check_and_score(rgb)
            report = scored.report
            out |= {"call": scored.call, "reasons": scored.reasons,
                    "ki67_index": scored.index_all, "ki67_index_usable": scored.index_usable,
                    "nuclei": len(scored.keep), "nuclei_usable": int(scored.keep.sum())}
        else:
            report = check(rgb, stain="he")
            out |= {"call": report.call, "reasons": report.reasons}
        out |= {"notes": report.notes, "measurements": report.numbers}
        if args.json:
            print(json.dumps(out))
        else:
            print(f"{path.name}: {out['call'].upper()}")
            for reason in out["reasons"]:
                print(f"  - {reason}")
            for note in out["notes"]:
                print(f"  (note: {note})")
            if out.get("ki67_index") is not None:
                usable = out["ki67_index_usable"]
                print(f"  Ki-67 index {out['ki67_index']:.1f}% ({out['nuclei']} nuclei); usable "
                      f"cells only: {'none' if usable is None else f'{usable:.1f}%'} "
                      f"({out['nuclei_usable']} nuclei)")
        if args.overlay:
            draw(rgb, report).save(args.overlay)
    return 0


if __name__ == "__main__":
    sys.exit(main())
