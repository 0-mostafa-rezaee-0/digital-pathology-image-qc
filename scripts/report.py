"""Write results/metrics.md and the figures from results/metrics.json."""

import json

import matplotlib
import numpy as np
from _common import ROOT, SCANNERS, load
from PIL import Image, ImageDraw, ImageFont

from slideqc.degrade import blur, fold, pen
from slideqc.overlay import draw
from slideqc.run import check_and_score

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = ROOT / "results"
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
NAMES = {"blur": "Out of focus", "local_blur": "Partly out of focus", "jpeg": "JPEG compression",
         "stain": "Stain strength", "warm": "Colour cast", "dark": "Dark scan", "pen": "Pen mark",
         "fold": "Tissue fold", "bubble": "Air bubble", "lost_tissue": "Missing tissue"}
REAL = {"artifact_free": "No defect", "blur": "Blur", "fold": "Fold", "blood": "Blood",
        "damage": "Damaged tissue", "bubble": "Air bubble"}
METHODS = {"none": "No normalization", "white_balance": "White balance", "reinhard": "Reinhard",
           "macenko": "Macenko"}


def style(ax) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#b8b8b8")
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.set_axisbelow(True)


def figure_defects(m: dict) -> None:
    order = sorted(NAMES, key=lambda k: -max(p["mean"] for p in m["defects"]["by_defect"][k]["points"]))
    fig, axes = plt.subplots(2, 5, figsize=(13, 5.4), sharey=True)
    for ax, name in zip(axes.flat, order, strict=True):
        d = m["defects"]["by_defect"][name]
        points = sorted([{"amount": 0, "mean": 0, "flagged": m["defects"]["warning"]["clean_flagged"]},
                         *d["points"]], key=lambda p: p["amount"])
        x = np.arange(len(points))
        ax.plot(x, [p["mean"] for p in points], color=BLUE, lw=2)
        for i, p in enumerate(points):
            held = p["flagged"] >= 50
            ax.plot(i, p["mean"], "o", ms=8, mec=BLUE, mew=2, mfc=BLUE if held else "white")
        ax.axhline(5, color=MUTED, lw=1, ls=(0, (4, 4)))
        ax.set_xticks(x, [str(p["amount"]) for p in points])
        ax.set_title(NAMES[name], loc="left", fontsize=11, color=INK)
        ax.set_xlabel(d["unit"], fontsize=8.5, color=MUTED)
        ax.grid(axis="y", color=GRID, lw=0.8)
        style(ax)
    for ax in axes[:, 0]:
        ax.set_ylabel("average change, points", fontsize=9, color=MUTED)
    fig.suptitle("How far each defect moves the Ki-67 index. Filled dot: the check held back at least "
                 "half of the tiles. Dashed: 5 points", x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(OUT / "defects.png", dpi=130)
    plt.close(fig)


def figure_normalization(m: dict) -> None:
    entry = m["normalization"]["conditions"]["none_0"]
    fig, ax = plt.subplots(figsize=(8, 3.1))
    rows = ["none", "white_balance", "reinhard", "macenko"][::-1]
    for i, method in enumerate(rows):
        values = sorted(entry[method]["by_reference"].values())
        ax.plot([values[0], values[-1]], [i, i], color=BLUE, lw=2, solid_capstyle="round")
        ax.plot(values, [i] * len(values), "o", ms=9, color=BLUE, mec="white", mew=2)
        if len(values) > 1:
            ax.text(values[0] - 0.8, i, f"{values[0]:.0f}%", ha="right", va="center", fontsize=9, color=INK)
        ax.text(values[-1] + 0.8, i, f"{values[-1]:.0f}%", ha="left", va="center", fontsize=9, color=INK)
    ax.set_yticks(range(4), [METHODS[r] for r in rows], fontsize=10)
    ax.set_xlim(0, 40)
    ax.set_ylim(-0.6, 3.6)
    ax.set_xlabel("average Ki-67 index of the same 94 untouched tiles, %", fontsize=9, color=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.8)
    style(ax)
    ax.tick_params(axis="y", colors=INK)
    fig.suptitle("Each dot is one reference image. With normalization, the reference decides the score",
                 x=0.015, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    fig.savefig(OUT / "normalization.png", dpi=130)
    plt.close(fig)


def figure_real(m: dict) -> None:
    h = m["real"]["histoartifacts"]
    order = ["blur", "fold", "blood", "damage", "bubble", "artifact_free"][::-1]
    fig, ax = plt.subplots(figsize=(8, 3.3))
    values = [h[k]["flagged"] for k in order]
    ax.barh(range(6), values, height=0.55, color=[MUTED if k == "artifact_free" else BLUE for k in order])
    for i, (k, v) in enumerate(zip(order, values, strict=True)):
        ax.text(v + 1.5, i, f"{v:.0f}%  of {h[k]['n']}", va="center", fontsize=9.5, color=INK)
    ax.set_yticks(range(6), [REAL[k] for k in order], fontsize=10)
    ax.set_xlim(0, 115)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("patches flagged, %", fontsize=9, color=MUTED)
    style(ax)
    ax.tick_params(axis="y", colors=INK, length=0)
    ax.set_title("Real defects in H&E patches (HistoArtifacts, test part)", loc="left", fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(OUT / "real_defects.png", dpi=130)
    plt.close(fig)


def figure_example() -> None:
    rgb = load(ROOT / "web" / "samples" / "ki67_15.png")
    font = ImageFont.load_default(size=22)
    sheet = Image.new("RGB", (4 * 400 + 30, 490), "white")
    for i, (title, image) in enumerate((("Original", rgb), ("Blurred", blur(rgb, 4)),
                                        ("Pen mark", pen(rgb, 25)), ("Tissue fold", fold(rgb, 25)))):
        s = check_and_score(image)
        x = i * 410
        sheet.paste(draw(image, s.report).resize((400, 400), Image.LANCZOS), (x, 0))
        text = ImageDraw.Draw(sheet)
        text.text((x + 4, 410), f"{title}: {s.call}", fill=INK, font=font)
        text.text((x + 4, 442), f"Ki-67 index {s.index_all:.1f}%", fill=MUTED, font=font)
    sheet.save(OUT / "example.png", optimize=True)


def interval(low_high) -> str:
    return f"{low_high[0]:.1f} to {low_high[1]:.1f}"


def tables(m: dict) -> str:
    n, d, w, v1 = m["natural"], m["defects"], m["defects"]["warning"], m["defects_v1"]
    norm, sc, real, deep = m["normalization"], m["scanners"], m["real"], m["deep_features"]
    t = ["# Results", "", "Made by `scripts/summary.py` and `scripts/report.py`. Do not edit by hand.",
         "Square brackets hold 95% bootstrap intervals that resample whole tissue regions or slides.", "",
         "## 1. Untouched Ki-67 tiles (real images)", "",
         f"{n['tiles']} tiles from {n['regions']} regions. The score is off by {n['mean_abs_error']:.1f} "
         f"points on average [{interval(n['mean_abs_error_ci'])}], with a bias of {n['bias']:+.1f}.", "",
         "| Call | Tiles | Average error, points |", "|---|---|---|"]
    t += [f"| {c} | {n[c]['tiles']} | {n[c]['mean_abs_error']:.1f} |" for c in ("pass", "review", "reject")]
    t += ["", "The held-back tiles are not clearly worse than the passed ones. This dataset was already "
          "selected by its authors, so it holds few bad images.", "",
          f"## 2. Damaged Ki-67 tiles (simulated, {d['tiles']} tiles)", "",
          "| Defect | Amount | Average change [95%] | 90th percentile | Bias | Moved > 5 points | "
          "Nuclei found | Held back | Rejected |", "|---|---|---|---|---|---|---|---|---|"]
    for name, entry in d["by_defect"].items():
        for p in entry["points"]:
            t.append(f"| {NAMES[name]} | {p['amount']} ({entry['unit']}) | {p['mean']:.1f} "
                     f"[{interval(p['mean_ci'])}] | {p['p90']:.1f} | {p['bias']:+.1f} | {p['moved']:.0f}% | "
                     f"{p['nuclei']:.0f}% | {p['flagged']:.0f}% | {p['rejected']:.0f}% |")
    t += ["", "### Does the check hold back the right images?", "",
          "Damaged images only, from tiles that passed before the damage. Version 1 and version 2 were "
          "tested on different tiles from the same regions.", "",
          "| | Version 1 | Version 2 |", "|---|---|---|",
          f"| Untouched tiles held back | {v1['warning']['clean_flagged']:.0f}% | {w['clean_flagged']:.0f}% |",
          f"| Index moved > 5 points: held back | {v1['warning']['harmed_flagged']:.0f}% of "
          f"{v1['warning']['harmed']} | {w['harmed_flagged']:.0f}% of {w['harmed']} "
          f"[{interval(w['harmed_flagged_ci'])}] |",
          f"| Index moved less: held back | {v1['warning']['unharmed_flagged']:.0f}% | "
          f"{w['unharmed_flagged']:.0f}% [{interval(w['unharmed_flagged_ci'])}] |", "",
          "Harmful images that version 2 let pass, by defect:", "",
          "| Defect | Harmful images | Passed anyway |", "|---|---|---|"]
    t += [f"| {NAMES[k]} | {x['harmed']} | {x['missed']} |" for k, x in w["harmed_missed_by_defect"].items()]
    t += ["", "### Does leaving out the flagged cells help?", "",
          "Average distance to the index of the undamaged tile, in points.", "",
          "| Defect | Images | Score everything | Usable cells only | Usable cells, against the undamaged "
          "tile in the same cells | Images helped |", "|---|---|---|---|---|---|"]
    t += [f"| {NAMES[k]} | {x['images']} | {x['whole_image']:.1f} | {x['usable_cells']:.1f} | "
          f"{x['usable_cells_same_area']:.1f} | {x['helped']:.0f}% |" for k, x in d["masking"].items()]
    t += ["", f"## 3. Stain normalization on Ki-67 ({norm['tiles']} tiles)", "",
          "Average error against the annotation, in points. Reinhard and Macenko were run with three "
          "reference tiles (annotated index 6%, 15% and 35%).", "",
          "| Image | " + " | ".join(METHODS.values()) + " |", "|---|---|---|---|---|"]
    label = {"none_0": "Untouched", "stain_-40": "Stain 40% weaker (simulated)",
             "stain_40": "Stain 40% stronger (simulated)", "warm_20": "Colour cast 20% (simulated)"}
    for key, entry in norm["conditions"].items():
        t.append(f"| {label[key]} | " + " | ".join(
            f"{entry[k]['error']:.1f} [{interval(entry[k]['error_ci'])}]" for k in METHODS) + " |")
    t += ["", "Average index of the same untouched tiles for each reference: " + "; ".join(
        f"{METHODS[k]} " + ", ".join(f"{v:.1f}%" for v in sorted(
            norm["conditions"]["none_0"][k]["by_reference"].values())) for k in METHODS) + ".", "",
          f"## 4. Five real scanners ({sc['samples']} H&E fields from {sc['slides']} slides, SCORPION)", "",
          "Spread of the nucleus count for the same tissue on five scanners (coefficient of variation).", "",
          "| Method | Fields | Spread [95%] | " + " | ".join(SCANNERS) + " |",
          "|---|---|---|" + "---|" * 5]
    t += [f"| {METHODS[k]} | {x['samples']} | {x['cv']:.1f}% [{interval(x['cv_ci'])}] | " + " | ".join(
        f"{x['bias'][s]:+.0f}%" for s in SCANNERS) + " |" for k, x in sc["methods"].items()]
    t += ["", "Scanner columns: average difference from the mean of the five. No annotation exists for these "
          "images, so this shows agreement and not accuracy.", "",
          "| | " + " | ".join(SCANNERS) + " |", "|---|" + "---|" * 5,
          "| Fields passed | " + " | ".join(
              f"{sc['calls'][s]['pass']} of {sum(sc['calls'][s].values())}" for s in SCANNERS) + " |",
          "| Raw fine detail, log10 | " + " | ".join(f"{sc['detail_1'][s]:.2f}" for s in SCANNERS) + " |",
          "| Focus measure used here | " + " | ".join(f"{sc['focus'][s]:.2f}" for s in SCANNERS) + " |", "",
          "## 5. Real defects (H&E)", "", "A patch counts as flagged when at least half of its cells are.", "",
          "| HistoArtifacts, test part | Patches | Flagged | as too dark | as blurred |", "|---|---|---|---|---|"]
    t += [f"| {REAL[k]} | {x['n']} | {x['flagged']:.0f}% | {x['thick']:.0f}% | {x['blurred']:.0f}% |"
          for k, x in real["histoartifacts"].items()]
    mk = real["marker"]
    t += ["", "| TCGA@Focus | Patches | Flagged | as blurred | as ink | At least one blurred cell |",
          "|---|---|---|---|---|---|"]
    t += [f"| {k} | {x['n']} | {x['flagged']:.0f}% | {x['blurred']:.0f}% | {x['ink']:.0f}% | "
          f"{x['any_blurred']:.0f}% |"
          for k, x in real["tcga_focus"].items()]
    t += [f"| Out of focus, with real pen marks | {mk['n']} from {mk['slides']} slides | {mk['flagged']:.0f}% | "
          f"{mk['blurred']:.0f}% | {mk['ink']:.0f}% | |", "",
          f"In {mk['any_ink']:.0f}% of the pen patches at least one block was called ink. "
          f"{real['tcga_black']['black']} of {real['tcga_black']['n']} sampled files are entirely black in the "
          f"published archive and were left out. The focus measure alone separates blurred from sharp patches "
          f"with an AUC of {real['tcga_auc']:.2f}.", "",
          "FocusPath: real focus depth, 0 is sharp. These images helped to choose the focus measure, so "
          "this is not an independent test.", "",
          "| Distance from focus | " + " | ".join("7 or more" if x["level"] == 7 else str(x["level"])
                                                 for x in real["focuspath"]) + " |",
          "|---|" + "---|" * 8, "| Images | " + " | ".join(str(x["n"]) for x in real["focuspath"]) + " |",
          "| Called blurred | " + " | ".join(f"{x['blurred']:.0f}%" for x in real["focuspath"]) + " |", "",
          "Painted-on pen (simulated by the authors of that dataset, and seen while the ink rule was made):", "",
          "| Slide | Pen cells found | Other cells called pen |", "|---|---|---|"]
    t += [f"| {x['packet']} | {x['pen_found']} of {x['pen_cells']} | {x['clean_called_pen']} of "
          f"{x['clean_cells']} |" for x in real["painted_simulated"]]
    ki, so = deep["ki67_tiles"], deep["scorpion"]
    t += ["", "## 6. Experiment: a pretrained network", "",
          "DINOv2-small, frozen, with a linear classifier trained on "
          "2,400 HistoArtifacts patches. Not part of the tool.", "",
          "| Recall | " + " | ".join(REAL[c] for c in deep["classes"]) + " | Defect or not |",
          "|---|" + "---|" * 7]
    t += [f"| {s} ({deep[s]['n']}) | " + " | ".join(f"{v:.0f}%" for v in deep[s]["recall"]) +
          f" | {deep[s]['artifact_or_not']:.0f}% |" for s in ("validation", "test")]
    t += ["", f"On images from other laboratories with no known defect it raised false alarms: "
          f"{100 * (1 - ki['predicted'][0] / ki['n']):.0f}% of {ki['n']} Ki-67 crops and "
          f"{100 * (1 - so['predicted'][0] / so['n']):.0f}% of {so['n']} SCORPION crops.", ""]
    return "\n".join(t)


if __name__ == "__main__":
    metrics = json.loads((OUT / "metrics.json").read_text())
    (OUT / "metrics.md").write_text(tables(metrics))
    figure_defects(metrics)
    figure_normalization(metrics)
    figure_real(metrics)
    figure_example()
