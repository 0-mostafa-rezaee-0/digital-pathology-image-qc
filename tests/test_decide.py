import json

import numpy as np
import pytest
from helpers import tile
from PIL import Image

from slideqc import check
from slideqc.__main__ import main
from slideqc.decide import FLAGS, load_thresholds
from slideqc.degrade import blur, dark, fold, jpeg, local_blur, lost_tissue, pen, stain
from slideqc.normalize import fit, macenko, reinhard, white_balance
from slideqc.nuclei_he import count_nuclei
from slideqc.run import check_and_score


def test_clean_tile_passes_with_no_reasons():
    report = check(tile())
    assert report.call == "pass" and report.reasons == [] and report.usable.any()


@pytest.mark.parametrize("damage,amount,word", [
    (blur, 6, "out of focus"), (local_blur, 50, "out of focus"), (pen, 25, "pen ink"),
    (jpeg, 95, "JPEG"), (fold, 40, "too dark")])
def test_damage_is_not_passed_and_the_reason_names_it(damage, amount, word):
    report = check(damage(tile(), amount))
    assert report.call != "pass"
    assert any(word in reason for reason in report.reasons), report.reasons


def test_a_dark_scan_is_noted_but_does_not_change_the_call():
    report = check(dark(tile(), 20))
    assert report.call == "pass" and report.notes


def test_pale_and_dark_staining_are_reasons():
    for amount, word in ((-60, "paler"), (90, "darker")):
        assert any(word in r for r in check_and_score(stain(tile(), amount)).reasons)


def test_whole_image_blur_is_rejected():
    assert check(blur(tile(), 6)).call == "reject"


def test_empty_glass_is_rejected_for_the_right_reason():
    report = check(np.full((512, 512, 3), 235, np.uint8))
    assert report.call == "reject" and "Almost no tissue" in report.reasons[0]


def test_flagged_cells_are_where_the_pen_is():
    cells = check(pen(tile(), 25)).cells
    assert (cells[:, 1:3] == FLAGS.index("ink")).any()
    assert not (cells[:, [0, 3]] == FLAGS.index("ink")).any()


def test_nuclei_in_flagged_cells_are_left_out():
    scored = check_and_score(pen(tile(), 25))
    assert 0 < scored.keep.sum() < len(scored.keep)


def test_too_few_nuclei_is_a_reason():
    scored = check_and_score(lost_tissue(tile(), 90))
    assert scored.call != "pass" and any("usable nuclei" in r for r in scored.reasons)


def test_a_dark_fold_moves_the_index():
    img = tile()
    assert check_and_score(fold(img, 50)).index_all > check_and_score(img).index_all


def test_unknown_stain_is_an_error():
    with pytest.raises(ValueError):
        load_thresholds("pas")


def test_normalizing_an_image_to_itself_changes_little():
    img = tile()
    ref = fit(img)
    for method in (reinhard, macenko):
        balanced = white_balance(img).astype(int)
        assert np.abs(method(img, ref).astype(int) - balanced).mean() < 6


def test_macenko_refuses_an_empty_image():
    with pytest.raises(ValueError):
        fit(np.full((64, 64, 3), 240, np.uint8))


def test_he_nucleus_count_is_close_to_the_number_drawn():
    img = tile(brown_every=10**6, texture=0.0)
    assert count_nuclei(img) == pytest.approx(100, abs=25)


def test_command_line(tmp_path, capsys):
    path = tmp_path / "tile.png"
    Image.fromarray(pen(tile(), 25)).save(path)
    assert main([str(path), "--json", "--overlay", str(tmp_path / "out.png")]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["call"] != "pass" and out["ki67_index"] is not None
    assert (tmp_path / "out.png").exists()
    assert main([str(tmp_path), "--stain", "he"]) == 0
