"""Turn the raw study output into numbers: results/metrics.json, used by everything else.

python scripts/summary.py          needs only results/raw, no images
"""

import json

import numpy as np
from _common import ROOT, SCANNERS, bootstrap, read

from slideqc.decide import load_thresholds
from slideqc.degrade import DEFECTS

HARM = 5.0  # points of Ki-67 index that this study calls a material shift


def pct(mask) -> float:
    return float(100 * np.mean(mask)) if len(mask) else float("nan")


def natural() -> dict:
    rows = [r for r in read("ki67_natural") if r["annotated"] > 0 and r["index"] is not None]
    error = np.array([r["index"] - r["true_index"] for r in rows])
    regions = [r["region"] for r in rows]
    out = {"tiles": len(rows), "regions": len(set(regions)),
           "mean_abs_error": float(np.abs(error).mean()),
           "mean_abs_error_ci": bootstrap(np.abs(error), regions),
           "median_abs_error": float(np.median(np.abs(error))), "bias": float(error.mean())}
    for call in ("pass", "review", "reject"):
        mine = np.array([r["call"] == call for r in rows])
        out[call] = {"tiles": int(mine.sum()),
                     "mean_abs_error": float(np.abs(error[mine]).mean()) if mine.any() else None}
    return out


def defects(source: str = "ki67_defects") -> dict:
    rows = [r for r in read(source) if r["clean_index"] is not None]
    out: dict = {"tiles": len({r["tile"] for r in rows}), "harm_points": HARM, "by_defect": {}}
    for r in rows:
        r["shift"] = (r["index"] if r["index"] is not None else 0.0) - r["clean_index"]
    for name, (_, amounts, unit) in DEFECTS.items():
        points = []
        for a in amounts:
            mine = [r for r in rows if r["defect"] == name and r["amount"] == a]
            shift = np.array([r["shift"] for r in mine])
            points.append({
                "amount": a, "n": len(mine), "mean": float(np.abs(shift).mean()),
                "mean_ci": bootstrap(np.abs(shift), [r["region"] for r in mine]),
                "p90": float(np.percentile(np.abs(shift), 90)), "bias": float(shift.mean()),
                "moved": pct(np.abs(shift) > HARM),
                "nuclei": float(100 * np.median([r["nuclei"] / r["clean_nuclei"] for r in mine])),
                "h_score": float(np.mean([abs((r["h_score"] or 0) - r["clean_h_score"])
                                          for r in mine])),
                "flagged": pct([r["call"] != "pass" for r in mine]),
                "rejected": pct([r["call"] == "reject" for r in mine])})
        out["by_defect"][name] = {"unit": unit, "points": points}

    one_each = {r["tile"]: r["clean_call"] for r in rows}
    started_clean = [r for r in rows if r["clean_call"] == "pass"]
    harmed = np.array([abs(r["shift"]) > HARM for r in started_clean])
    flagged = np.array([r["call"] != "pass" for r in started_clean])
    regions = np.array([r["region"] for r in started_clean])
    out["warning"] = {
        "clean_flagged": pct([c != "pass" for c in one_each.values()]),
        "images": len(harmed), "harmed": int(harmed.sum()),
        "harmed_flagged": pct(flagged[harmed]),
        "harmed_flagged_ci": bootstrap(100.0 * flagged[harmed], regions[harmed]),
        "unharmed_flagged": pct(flagged[~harmed]),
        "unharmed_flagged_ci": bootstrap(100.0 * flagged[~harmed], regions[~harmed]),
        "harmed_missed_by_defect": {}}
    for name in DEFECTS:
        mine = np.array([r["defect"] == name for r in started_clean])
        if (mine & harmed).any():
            out["warning"]["harmed_missed_by_defect"][name] = {
                "harmed": int((mine & harmed).sum()), "missed": int((mine & harmed & ~flagged).sum())}

    # Does dropping the flagged cells help? Compared with the undamaged tile over the same cells.
    out["masking"] = {}
    for name in ("local_blur", "pen", "fold"):
        mine = [r for r in rows if r["defect"] == name and r["index_usable"] is not None
                and r["clean_index_same_area"] is not None and 0 < r["usable_share"] < 1]
        whole = np.array([abs(r["shift"]) for r in mine])
        same = np.array([abs(r["index_usable"] - r["clean_index_same_area"]) for r in mine])
        kept = np.array([abs(r["index_usable"] - r["clean_index"]) for r in mine])
        out["masking"][name] = {
            "images": len(mine), "whole_image": float(whole.mean()),
            "usable_cells": float(kept.mean()), "usable_cells_same_area": float(same.mean()),
            "helped": pct(kept < whole)}
    return out


def version_1() -> dict:
    """The first set of rules, on its own test tiles. Only what is needed to compare."""
    d = defects("ki67_defects_v1")
    return {"tiles": d["tiles"], "warning": d["warning"],
            "flagged": {name: {str(p["amount"]): p["flagged"] for p in x["points"]}
                        for name, x in d["by_defect"].items()}}


def normalization() -> dict:
    rows = read("normalization_ihc")
    out: dict = {"tiles": len({r["tile"] for r in rows}), "conditions": {}}
    for change, amount in (("none", 0), ("stain", -40), ("stain", 40), ("warm", 20)):
        entry = {}
        for method in ("none", "white_balance", "reinhard", "macenko"):
            mine = [r for r in rows if (r["change"], r["amount"], r["method"]) ==
                    (change, amount, method) and r["index"] is not None]
            shift = np.array([abs(r["index"] - r["clean_index"]) for r in mine])
            error = np.array([abs(r["index"] - r["true_index"]) for r in mine])
            entry[method] = {"images": len(mine), "shift": float(shift.mean()),
                             "shift_ci": bootstrap(shift, [r["region"] for r in mine]),
                             "error": float(error.mean()),
                             "error_ci": bootstrap(error, [r["region"] for r in mine]),
                             "by_reference": {ref: float(np.mean([r["index"] for r in mine
                                                                  if r["reference"] == ref]))
                                              for ref in sorted({r["reference"] for r in mine})}}
        out["conditions"][f"{change}_{amount}"] = entry
    return out


def scanners() -> dict:
    rows = read("scanners")
    groups: dict = {}
    for r in rows:
        groups.setdefault((r["slide"], r["sample"]), {})[r["scanner"]] = r
    out: dict = {"samples": len(groups), "slides": len({k[0] for k in groups}), "methods": {}}
    for method in ("none", "white_balance", "reinhard", "macenko"):
        usable = [(k[0], [g[s][method] for s in SCANNERS]) for k, g in groups.items()
                  if all(g[s][method] is not None for s in SCANNERS) and
                  np.mean([g[s]["none"] for s in SCANNERS]) >= 20]
        counts = np.array([c for _, c in usable], dtype=float)
        spread = 100 * counts.std(axis=1, ddof=1) / counts.mean(axis=1)
        relative = 100 * (counts / counts.mean(axis=1, keepdims=True) - 1)
        out["methods"][method] = {
            "samples": len(usable), "cv": float(spread.mean()),
            "cv_ci": bootstrap(spread, [s for s, _ in usable]),
            "bias": {s: float(relative[:, i].mean()) for i, s in enumerate(SCANNERS)}}
    out["calls"] = {s: {c: sum(r["call"] == c for r in rows if r["scanner"] == s)
                        for c in ("pass", "review", "reject")} for s in SCANNERS}
    out["review_reasons"] = {s: sorted({x for r in rows if r["scanner"] == s
                                        for x in r["reasons"]}) for s in SCANNERS}
    for key in ("focus", "detail_1"):
        out[key] = {s: float(np.median([v for r in rows if r["scanner"] == s for v in r[key]]))
                    for s in SCANNERS}
    return out


def real() -> dict:
    out: dict = {}

    def share(rows) -> dict:
        any_flag = np.array([r["ink"] + r["thick"] + r["blurred"] >= 0.5 for r in rows])
        return {"n": len(rows), "flagged": pct(any_flag),
                **{f: pct(np.array([r[f] >= 0.5 for r in rows])) for f in ("ink", "thick", "blurred")}}

    patches = [r for r in read("real_histoartifacts") if r["split"] == "test"]
    out["histoartifacts"] = {c: share([r for r in patches if r["label"] == c]) for c in
                             ("artifact_free", "blur", "fold", "blood", "damage", "bubble")}
    everything = read("real_tcga_focus") + read("real_marker")
    out["tcga_black"] = {"n": len(everything), "black": sum("black" in r for r in everything)}
    focus = [r for r in read("real_tcga_focus") if "black" not in r]
    out["tcga_focus"] = {label: share([r for r in focus if r["label"] == label])
                         for label in ("In Focus", "Out of Focus")}
    for label, x in out["tcga_focus"].items():
        x["any_blurred"] = pct([r["blurred"] > 0 for r in focus if r["label"] == label])
    sharp, soft = ([-r["focus"] for r in focus if r["label"] == label]
                   for label in ("In Focus", "Out of Focus"))
    # Chance that a random blurred patch scores blurrier than a random sharp one.
    out["tcga_auc"] = float(np.mean([(b > a) + 0.5 * (b == a) for a in sharp for b in soft]))
    marker = [r for r in read("real_marker") if "black" not in r]
    out["marker"] = {**share(marker), "slides": len({r["slide"] for r in marker}),
                     "any_ink": pct([r["ink"] > 0 for r in marker])}
    stack = read("real_focuspath")
    # Several FocusPath slides use blue or green stains that the ink rule was not made for, so
    # only the two focus limits are applied here, to the typical cell of each image.
    he = load_thresholds("he")
    out["focuspath"] = []
    for k in range(8):
        level = [r for r in stack if min(abs(r["level"]), 7) == k]
        out["focuspath"].append({"level": k, "n": len(level), "blurred": pct(
            [r["focus"] < he["focus_cell"] or r["detail_1"] < he["detail_cell"] for r in level])})
    out["painted_simulated"] = read("real_painted")
    return out


def deep() -> dict:
    raw = read("deep_features")
    out = {"classes": raw["classes"], "ki67_tiles": raw["ki67_tiles"], "scorpion": raw["scorpion"]}
    for split in ("validation", "test"):
        c = np.array(raw[split]["confusion"])
        out[split] = {"n": raw[split]["n"], "recall": (100 * c.diagonal() / c.sum(axis=1)).tolist(),
                      "artifact_or_not": float(100 * (c[0, 0] + c[1:, 1:].sum()) / c.sum())}
    return out


if __name__ == "__main__":
    parts = {"natural": natural, "defects": defects, "defects_v1": version_1, "normalization": normalization,
             "scanners": scanners, "real": real, "deep_features": deep}
    metrics = {name: make() for name, make in parts.items()}
    (ROOT / "results" / "metrics.json").write_text(json.dumps(metrics, indent=1) + "\n")
    print(json.dumps(metrics, indent=1))
