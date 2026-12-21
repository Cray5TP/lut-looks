import numpy as np
import pytest
from PIL import Image

from lut_looks import tools
from lut_looks.cli import main


def test_apply_image_identity_keeps_pixels():
    img = np.asarray(Image.fromarray(tools.load(None, 96, 54)))
    assert np.array_equal(tools.apply_image(img, tools.resolve("warm_film").strength(0)), img)


def test_contact_sheet_has_original_plus_all_looks():
    sheet = tools.contact_sheet(tools.load(None, 160, 90), cols=4, width=80)
    assert sheet.width == 4 * 80 + 5 * 6 and sheet.height == 3 * 45 + 4 * 6  # 11 tiles -> 4 columns x 3 rows


def test_cli_make_apply_sheet(tmp_path):
    cube, out, sheet = tmp_path / "a.cube", tmp_path / "o.png", tmp_path / "s.png"
    main(["make", "teal_orange", "-o", str(cube), "--size", "9", "--set", "saturation=1.3"])
    src = tmp_path / "in.png"
    main(["sample", "scene", "-o", str(src)])
    main(["apply", str(src), str(cube), "-o", str(out), "--strength", "0.5", "--method", "trilinear"])
    main(["sheet", "-o", str(sheet), "--width", "64"])
    assert Image.open(out).size == (960, 540) and sheet.exists()


@pytest.mark.skipif(tools.ffmpeg_exe() is None, reason="ffmpeg not installed")
def test_matches_ffmpeg_lut3d_within_one_8bit_level():
    r = tools.verify_against_ffmpeg("teal_orange")
    assert r["max_levels"] <= 1 and r["mean"] < 0.5
