"""Image-level helpers: resolve a look/.cube, apply to files, contact sheet, before/after, ffmpeg bridge."""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import charts
from .looks import LOOKS, get_look
from .lut import Lut3D
from .metrics import delta_e_rgb


def resolve(spec: str, size: int = 33, strength: float = 1.0) -> Lut3D:
    """'warm_film' (a built-in look) or 'path/to/file.cube'."""
    lut = Lut3D.read_cube(spec) if spec.lower().endswith(".cube") else get_look(spec).to_lut(size, spec)
    return lut if strength == 1.0 else lut.strength(strength)


def load(path: str | None, w: int = 960, h: int = 540) -> np.ndarray:
    """uint8 RGB image from a file, or the built-in synthetic scene when path is None."""
    return charts.scene(w, h) if path is None else np.asarray(Image.open(path).convert("RGB"))


def apply_image(img: np.ndarray, lut: Lut3D, method: str = "tetrahedral") -> np.ndarray:
    out = lut.apply(img.astype(np.float32) / 255.0, method)
    return np.round(out * 255).astype(np.uint8)


def _font(size: int):
    return ImageFont.load_default(size=size)  # Pillow's bundled public-domain font


def label(img: Image.Image, text: str, size: int = 18) -> Image.Image:
    d = ImageDraw.Draw(img, "RGBA")
    f = _font(size)
    tw = d.textlength(text, font=f)
    d.rectangle([0, 0, tw + 16, size + 12], fill=(0, 0, 0, 170))
    d.text((8, 5), text, font=f, fill=(255, 255, 255))
    return img


def contact_sheet(src: np.ndarray, names=None, cols: int = 4, width: int = 320, method: str = "tetrahedral") -> Image.Image:
    """Original + every look in a grid, each tile labelled."""
    names = list(names or LOOKS)
    h = round(width * src.shape[0] / src.shape[1])
    small = np.asarray(Image.fromarray(src).resize((width, h), Image.LANCZOS))
    tiles = [label(Image.fromarray(small), "original")]
    for n in names:
        tiles.append(label(Image.fromarray(apply_image(small, resolve(n), method)), n))
    rows, gap = -(-len(tiles) // cols), 6
    sheet = Image.new("RGB", (cols * width + (cols + 1) * gap, rows * h + (rows + 1) * gap), (16, 16, 18))
    for i, t in enumerate(tiles):
        sheet.paste(t, (gap + (i % cols) * (width + gap), gap + (i // cols) * (h + gap)))
    return sheet


def compare(src: np.ndarray, lut: Lut3D, name: str, method: str = "tetrahedral") -> Image.Image:
    """Left = original, right = graded."""
    a, b = Image.fromarray(src), Image.fromarray(apply_image(src, lut, method))
    out = Image.new("RGB", (a.width * 2 + 6, a.height), (16, 16, 18))
    out.paste(label(a, "before"), (0, 0))
    out.paste(label(b, name), (a.width + 6, 0))
    return out


def ffmpeg_exe() -> str | None:
    return shutil.which("ffmpeg") or (r"C:\ffmpeg\ffmpeg.exe" if os.path.exists(r"C:\ffmpeg\ffmpeg.exe") else None)


def ffmpeg_lut(inp: str, out: str, lut: Lut3D, interp: str = "tetrahedral") -> None:
    """Run ffmpeg's lut3d filter with our .cube (works for images and video)."""
    exe = ffmpeg_exe()
    if not exe:
        raise RuntimeError("ffmpeg not found on PATH")
    inp, out = os.path.abspath(inp), os.path.abspath(out)
    with tempfile.TemporaryDirectory() as tmp:  # cwd + bare file name avoids Windows drive-colon escaping in filters
        lut.write_cube(os.path.join(tmp, "look.cube"))
        subprocess.run([exe, "-y", "-v", "error", "-i", inp, "-vf", f"lut3d=file=look.cube:interp={interp}", out],
                       check=True, cwd=tmp)


def verify_against_ffmpeg(name: str, interp: str = "tetrahedral", size: int = 33) -> dict:
    """CIEDE2000 between our apply() and ffmpeg lut3d on the synthetic color chart."""
    chart = charts.color_chart()
    lut = resolve(name, size)
    with tempfile.TemporaryDirectory() as tmp:
        a, b = os.path.join(tmp, "chart.png"), os.path.join(tmp, "ff.png")
        Image.fromarray(chart).save(a)
        ffmpeg_lut(a, b, lut, interp)
        theirs = np.asarray(Image.open(b).convert("RGB"))
    ours = apply_image(chart, lut, interp)
    de = delta_e_rgb(ours, theirs)
    diff = np.abs(ours.astype(int) - theirs)
    return {"max_levels": int(diff.max()), "same_pct": float((diff.max(-1) == 0).mean() * 100), "look": name, "interp": interp, "mean": float(de.mean()), "p99": float(np.percentile(de, 99)), "max": float(de.max())}
