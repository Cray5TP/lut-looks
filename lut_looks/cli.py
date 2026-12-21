import argparse
import dataclasses
import json
import sys

from PIL import Image

from . import charts, tools
from .looks import LOOKS, get_look
from .lut import METHODS, Lut3D


def _look_from_args(a):
    over = {}
    for kv in a.set or []:
        k, v = kv.split("=", 1)
        over[k] = tuple(float(x) for x in v.split(",")) if "," in v else float(v)
    return get_look(a.look, **over)


def main(argv=None):
    p = argparse.ArgumentParser(prog="lut-looks", description="Make, apply and preview color looks as .cube 3D LUTs.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list built-in looks and their parameters")

    m = sub.add_parser("make", help="write a look as a .cube file")
    m.add_argument("look"); m.add_argument("-o", "--out", required=True)
    m.add_argument("--size", type=int, default=33); m.add_argument("--strength", type=float, default=1.0)
    m.add_argument("--set", action="append", metavar="PARAM=VALUE", help="override a parameter, e.g. --set saturation=1.3 (RGB: shadows=0,0.01,0.03)")

    ap = sub.add_parser("apply", help="grade an image with a look name or a .cube file")
    ap.add_argument("input"); ap.add_argument("look", help="look name or path to a .cube"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--strength", type=float, default=1.0); ap.add_argument("--method", choices=METHODS, default="tetrahedral")

    s = sub.add_parser("sheet", help="contact sheet of every look")
    s.add_argument("-o", "--out", required=True); s.add_argument("--source", help="image to grade (default: a built-in synthetic scene)")
    s.add_argument("--cols", type=int, default=4); s.add_argument("--width", type=int, default=320)

    c = sub.add_parser("compare", help="before | after image")
    c.add_argument("input"); c.add_argument("look"); c.add_argument("-o", "--out", required=True)

    v = sub.add_parser("video", help="grade a video (or image) with ffmpeg's lut3d filter")
    v.add_argument("input"); v.add_argument("look"); v.add_argument("-o", "--out", required=True)
    v.add_argument("--interp", choices=("trilinear", "tetrahedral", "nearest"), default="tetrahedral")

    sm = sub.add_parser("sample", help="write a synthetic test image (no photos involved)")
    sm.add_argument("kind", choices=("scene", "chart")); sm.add_argument("-o", "--out", required=True)

    vf = sub.add_parser("verify", help="compare our apply() with ffmpeg lut3d on a color chart (CIEDE2000)")
    vf.add_argument("looks", nargs="*", default=list(LOOKS))

    a = p.parse_args(argv)
    if a.cmd == "list":
        for n, l in LOOKS.items():
            print(f"{n:15s}", {f.name: getattr(l, f.name) for f in dataclasses.fields(l) if getattr(l, f.name) != f.default})
    elif a.cmd == "make":
        lut = _look_from_args(a).to_lut(a.size, a.look)
        (lut if a.strength == 1.0 else lut.strength(a.strength)).write_cube(a.out)
        print(f"wrote {a.out} ({a.size}^3)")
    elif a.cmd == "apply":
        img = tools.load(a.input)
        Image.fromarray(tools.apply_image(img, tools.resolve(a.look, strength=a.strength), a.method)).save(a.out)
        print("wrote", a.out)
    elif a.cmd == "sheet":
        tools.contact_sheet(tools.load(a.source), cols=a.cols, width=a.width).save(a.out)
        print("wrote", a.out)
    elif a.cmd == "compare":
        tools.compare(tools.load(a.input), tools.resolve(a.look), a.look).save(a.out)
        print("wrote", a.out)
    elif a.cmd == "video":
        tools.ffmpeg_lut(a.input, a.out, tools.resolve(a.look), a.interp)
        print("wrote", a.out)
    elif a.cmd == "sample":
        Image.fromarray(charts.scene() if a.kind == "scene" else charts.color_chart()).save(a.out)
        print("wrote", a.out)
    elif a.cmd == "verify":
        for n in a.looks:
            r = tools.verify_against_ffmpeg(n)
            print(f"{n:15s} dE2000 mean {r['mean']:.3f}  p99 {r['p99']:.3f}  max {r['max']:.3f}")


if __name__ == "__main__":
    sys.exit(main())
