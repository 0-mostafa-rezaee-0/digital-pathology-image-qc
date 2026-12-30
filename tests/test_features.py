import numpy as np
import pytest
from helpers import tile

from slideqc.degrade import blur, jpeg, pen, stain
from slideqc.features import blockiness, edges, glass_colour, measure


def test_cells_cover_the_image_without_gaps():
    for length in (1, 63, 224, 512, 700, 1024):
        e = edges(length)
        assert e[0] == 0 and e[-1] == length and (np.diff(e) > 0).all()
    assert len(edges(512)) == 5 and len(edges(224)) == 3


def test_blur_lowers_the_focus_measure_step_by_step():
    img = tile()
    values = [np.median(measure(blur(img, s)).feature("focus")) for s in (0, 1, 2, 4)]
    assert values == sorted(values, reverse=True) and values[0] - values[-1] > 0.5


def test_focus_measure_ignores_stain_strength_but_raw_detail_does_not():
    img = tile(texture=0)
    a, b = measure(img), measure(stain(img, 60))
    assert abs(np.median(a.feature("focus") - b.feature("focus"))) < 0.05
    assert np.median(b.feature("detail_1") - a.feature("detail_1")) > 0.3


# Blue ink over brown nuclei absorbs blue light too, so some blocks escape the blue-ink rule.
@pytest.mark.parametrize("colour,share", [("blue", 0.1), ("green", 0.4), ("black", 0.4)])
def test_ink_is_found_where_it_is_and_nowhere_else(colour, share):
    img = tile()
    assert measure(img).ink.max() == 0
    ink = measure(pen(img, 30, colour)).ink
    assert ink[:, 1:3].mean() > share and ink[0, 0] == 0


def test_dark_blue_nuclei_are_not_ink():
    assert measure(stain(tile(step=30), 60)).ink.max() == 0


def test_blockiness_rises_with_compression_and_survives_a_shifted_crop():
    img = tile()
    assert blockiness(img) < 1.5
    assert blockiness(jpeg(img, 90)) > 5
    assert blockiness(jpeg(img, 90)[3:, 5:]) > 5


def test_glass_colour_never_drops_below_the_floor():
    assert (glass_colour(np.full((64, 64, 3), 90, np.uint8)) == 180).all()


def test_rejects_a_grey_image():
    with pytest.raises(ValueError):
        measure(np.zeros((64, 64), np.uint8))
