import numpy as np
import pytest
from helpers import tile

from slideqc.degrade import DEFECTS, INK, pen


@pytest.mark.parametrize("name", DEFECTS)
def test_keeps_shape_and_type_and_really_changes_the_image(name):
    img = tile()
    before = img.copy()
    out = DEFECTS[name][0](img, DEFECTS[name][1][-1])
    assert out.shape == img.shape and out.dtype == np.uint8
    assert (out != img).any()
    assert (img == before).all(), "the input must not be modified"


@pytest.mark.parametrize("name", ["blur", "jpeg", "stain", "warm", "dark"])
def test_zero_means_no_change(name):
    img = tile()
    assert (DEFECTS[name][0](img, 0) == img).all()


def test_band_covers_the_area_it_promises():
    img = np.full((400, 400, 3), 200, np.uint8)
    for amount in (10, 25, 50):
        changed = (pen(img, amount) != img).any(axis=2).mean()
        assert changed == pytest.approx(amount / 100, abs=0.01)


def test_every_ink_lets_some_light_through():
    assert all(0 < v < 1 for ink in INK.values() for v in ink)
