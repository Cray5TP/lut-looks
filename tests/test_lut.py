import numpy as np
import pytest

from lut_looks import LOOKS, Lut3D, charts, get_look
from lut_looks.metrics import delta_e_2000


def rand(n=5000, seed=1):
    return np.random.default_rng(seed).random((n, 3), dtype=np.float32)


@pytest.mark.parametrize("method", ["nearest", "trilinear", "tetrahedral"])
def test_identity_is_exact_on_grid_and_close_elsewhere(method):
    x = rand()
    tol = 0.04 if method == "nearest" else 1e-5
    assert np.abs(Lut3D.identity(17).apply(x, method) - x).max() <= tol


@pytest.mark.parametrize("method", ["trilinear", "tetrahedral"])
def test_affine_lut_is_reproduced_exactly(method):
    # both schemes are exact for a color map that is linear in RGB
    m = 0.9 * np.array([[0.9, 0.1, 0.0], [0.05, 0.8, 0.1], [0.0, 0.2, 0.7]], np.float32)  # keep outputs below 1 so clipping never bends it
    lut = Lut3D.from_function(lambda x: x @ m.T + 0.02, 9)
    x = rand()
    assert np.abs(lut.apply(x, method) - np.clip(x @ m.T + 0.02, 0, 1)).max() < 1e-5


def test_methods_agree_on_smooth_look():
    lut = get_look("teal_orange").to_lut(33)
    x = rand()
    assert np.abs(lut.apply(x, "trilinear") - lut.apply(x, "tetrahedral")).max() < 0.02


def test_cube_roundtrip_and_red_fastest(tmp_path):
    lut = Lut3D.from_function(lambda x: x[:, ::-1], 5, "swap")  # out = (b, g, r)
    p = tmp_path / "swap.cube"
    lut.write_cube(str(p))
    lines = [l for l in p.read_text().splitlines() if l and l[0].isdigit()]
    assert lines[0] == "0.000000 0.000000 0.000000"
    assert lines[1] == "0.000000 0.000000 0.250000"  # 2nd row = red index +1 -> output blue +0.25
    assert np.abs(Lut3D.read_cube(str(p)).table - lut.table).max() < 1e-6


def test_read_cube_rejects_1d_and_bad_domain(tmp_path):
    for text in ("LUT_1D_SIZE 4\n", "LUT_3D_SIZE 2\nDOMAIN_MAX 2 2 2\n", "LUT_3D_SIZE 2\n0 0 0\n"):
        p = tmp_path / "x.cube"
        p.write_text(text)
        with pytest.raises(ValueError):
            Lut3D.read_cube(str(p))


def test_strength_zero_is_identity_and_one_is_full():
    lut = get_look("vivid_pop").to_lut(9)
    assert np.abs(lut.strength(0).table - Lut3D.identity(9).table).max() < 1e-7
    assert np.abs(lut.strength(1).table - lut.table).max() < 1e-7


@pytest.mark.parametrize("name", list(LOOKS))
def test_every_look_stays_in_range_and_keeps_black_to_white_order(name):
    out = LOOKS[name](np.linspace(0, 1, 50, dtype=np.float32)[:, None].repeat(3, 1))
    assert out.min() >= 0 and out.max() <= 1
    lum = out @ np.array([0.2126, 0.7152, 0.0722])
    assert np.all(np.diff(lum) > -1e-4)  # no tone inversion


def test_mono_noir_is_neutral_gray():
    out = LOOKS["mono_noir"](rand())
    assert np.abs(out - out[:, :1]).max() < 1e-5


def test_overrides():
    assert get_look("warm_film", saturation=0.0).saturation == 0.0
    with pytest.raises(KeyError):
        get_look("nope")


def test_delta_e_2000_matches_published_pairs():
    # Sharma, Wu, Dalal (2005) test data
    pairs = [((50, 2.6772, -79.7751), (50, 0, -82.7485), 2.0425), ((50, 3.1571, -77.2803), (50, 0, -82.7485), 2.8615),
             ((50, 2.8361, -74.0200), (50, 0, -82.7485), 3.4412), ((50, -1.3802, -84.2814), (50, 0, -82.7485), 1.0000),
             ((50, 2.5, 0), (50, 0, -2.5), 4.3065)]
    for a, b, want in pairs:
        assert abs(float(delta_e_2000(np.array(a), np.array(b))) - want) < 1e-3


def test_synthetic_images_are_deterministic():
    assert np.array_equal(charts.scene(160, 90), charts.scene(160, 90))
    assert charts.color_chart().dtype == np.uint8
