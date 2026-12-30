"""The web demo repeats the Python code in JavaScript. Both must give the same answer."""

import base64
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
from helpers import tile
from PIL import Image

from slideqc import check
from slideqc.decide import THRESHOLDS_FILE
from slideqc.degrade import DEFECTS
from slideqc.ki67.pipeline import PARAMS_FILE
from slideqc.run import check_and_score

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")


def run_js(img, stain="ihc", defect=None, amount=0) -> dict:
    h, w = img.shape[:2]
    rgba = np.dstack([img, np.full((h, w), 255, np.uint8)]).tobytes()
    payload = json.dumps({"w": w, "h": h, "stain": stain, "defect": defect, "amount": amount,
                          "rgba": base64.b64encode(rgba).decode()})
    done = subprocess.run(["node", str(Path(__file__).with_name("run_web.mjs"))],
                          input=payload, capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


def same_grid(js, grid):
    np.testing.assert_allclose(np.array(js["values"]).reshape(grid.values.shape), grid.values,
                               atol=1e-6)
    np.testing.assert_allclose(np.array(js["ink"]).reshape(grid.ink.shape), grid.ink, atol=1e-9)
    np.testing.assert_allclose(js["white"], grid.white)
    assert js["blockiness"] == pytest.approx(grid.blockiness, abs=1e-6)


@needs_node
@pytest.mark.parametrize("defect,amount", [
    (None, 0), ("blur", 3), ("local_blur", 40), ("stain", -40), ("stain", 60), ("warm", 15),
    ("dark", 20), ("pen", 25), ("fold", 25), ("bubble", 25), ("lost_tissue", 60)])
def test_same_damage_same_measurements_same_call(defect, amount):
    img = tile()
    damaged = DEFECTS[defect][0](img, amount) if defect else img
    js, py = run_js(img, "ihc", defect, amount), check_and_score(damaged)
    pixels = np.frombuffer(base64.b64decode(js["pixels"]), np.uint8).reshape(*img.shape[:2], 4)
    assert np.abs(pixels[..., :3].astype(int) - damaged).max() <= 1  # rounding of exact halves
    if not (pixels[..., :3] == damaged).all():
        py = check_and_score(pixels[..., :3])
    same_grid(js["grid"], py.report.grid)
    assert js["cells"] == py.report.cells.ravel().tolist()
    assert js["call"] == py.call
    assert js["reasons"] == py.reasons
    assert js["notes"] == py.report.notes
    assert js["nuclear_stain"] == pytest.approx(py.nuclear_stain)
    assert js["all"]["labeling_index"] == pytest.approx(py.index_all)
    assert js["usable"]["nuclei"] == int(py.keep.sum())


@needs_node
@pytest.mark.parametrize("path", sorted((WEB / "samples").glob("*.jpg")) +
                         sorted((WEB / "samples").glob("*.png")), ids=lambda p: p.stem)
def test_same_result_on_the_demo_images(path):
    stain = {s["file"]: s["stain"] for s in json.loads(
        (WEB / "samples" / "index.json").read_text())}[path.name]
    img = np.asarray(Image.open(path).convert("RGB"))
    js, report = run_js(img, stain), check(img, stain=stain)
    same_grid(js["grid"], report.grid)
    assert js["cells"] == report.cells.ravel().tolist()
    if stain == "ihc":
        assert js["reasons"] == check_and_score(img).reasons
    else:
        assert js["reasons"] == report.reasons


def test_web_uses_the_same_settings():
    for web, source in (("thresholds.json", THRESHOLDS_FILE), ("params.json", PARAMS_FILE)):
        assert json.loads((WEB / web).read_text()) == json.loads(source.read_text())
