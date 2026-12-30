"""The page, its script and its files fit together. This does not open a browser."""

import base64
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
from helpers import tile

from slideqc.degrade import DEFECTS

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
HTML = (WEB / "index.html").read_text()
STUDY = json.loads((WEB / "study.json").read_text())


def run_page(steps) -> dict:
    img = tile()
    rgba = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)]).tobytes()
    done = subprocess.run(
        ["node", str(Path(__file__).with_name("page_stub.mjs")), json.dumps(steps)],
        input=json.dumps({"w": 512, "h": 512, "rgba": base64.b64encode(rgba).decode()}),
        capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_a_visit_from_start_to_finish():
    out = run_page([["amount", "5"], ["defect", "fold"], ["amount", "40"], ["stain", "he"]])
    start, blurred, new_defect, folded, he = out["log"]
    assert out["samples"] == 8 and out["defects"] == len(DEFECTS)
    assert "Pass" in start["call"] and start["before"] == start["after"] != "–"
    assert "Reject" in blurred["call"] and "out of focus" in blurred["reasons"]
    assert blurred["before"] == start["before"], "the original score must stay on screen"
    assert "Pass" in new_defect["call"], "a new defect starts from the undamaged image"
    assert "too dark" in folded["reasons"] and "point" in folded["shift"] and folded["painted"]
    assert not folded["scoresHidden"] and he["scoresHidden"], "no Ki-67 score for H&E"


def test_every_element_the_script_uses_exists():
    wanted = set(re.findall(r'\$\("(\w+)"\)', (WEB / "app.mjs").read_text()))
    assert wanted and wanted <= set(re.findall(r'id="(\w+)"', HTML))


def test_controls_and_study_cover_every_defect():
    controls = re.findall(r"^  (\w+): \{ name:", (WEB / "controls.mjs").read_text(), re.M)
    assert set(controls) == set(DEFECTS) == set(STUDY["defects"])


def test_linked_files_exist():
    for name in re.findall(r'(?:src|href)="(?!https:)([^"#]+)"', HTML):
        assert (WEB / name).is_file(), name
    for sample in json.loads((WEB / "samples" / "index.json").read_text()):
        assert (WEB / "samples" / sample["file"]).is_file()


def test_nothing_the_security_policy_would_block():
    headers = json.loads((WEB / "vercel.json").read_text())["headers"][0]["headers"]
    policy = next(h["value"] for h in headers if h["key"] == "Content-Security-Policy")
    assert "unsafe" not in policy
    assert not re.search(r"<script(?![^>]*\bsrc=)", HTML)
    assert "style=" not in HTML and not re.search(r"\son\w+=", HTML)


def test_study_text_matches_the_results():
    metrics = json.loads((ROOT / "results" / "metrics.json").read_text())
    text = " ".join(STUDY["limits"])
    warning = metrics["defects"]["warning"]
    assert f"held back {warning['harmed_flagged']:.0f}%" in text
    assert f"off by {metrics['natural']['mean_abs_error']:.1f} points" in text
    assert "not a diagnostic tool" in " ".join(HTML.split())
