"""Builds every image in assets/ from REAL runs (analysis/results.json + the library itself).
Run: python assets/src/build.py   (needs playwright + chromium for the text images, ffmpeg for the GIFs)"""
import html, json, os, pathlib, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
OUT = ROOT / "assets"
sys.path.insert(0, str(ROOT))
from lut_looks import LOOKS, tools  # noqa: E402

R = json.load(open(ROOT / "analysis" / "results.json"))
TV, TR = R["vs_ffmpeg_tetrahedral_summary"], R["size_accuracy"]
FF, NP = R["speed_4k_ms_ffmpeg"], R["speed_4k_ms_numpy"]
GEN = HERE / "_gen"
GEN.mkdir(exist_ok=True)
FFMPEG = tools.ffmpeg_exe()

T = {
 "en": dict(
  lang="en", eyebrow="lut-looks · .cube 3D LUTs", h1="Make a <em>look</em>.<br>Ship it as<br>a <em>.cube</em>.",
  sub="Generate color looks from a few numbers, apply them to photos, and export .cube files that DaVinci, Premiere and ffmpeg read. Measured against ffmpeg itself.",
  big=f"{TV['mean_of_means']:.2f}", lbl="average ΔE2000 vs. ffmpeg lut3d", eye=f"{R['looks']} looks · 1,728-patch color chart",
  rows=[("average", TV["mean_of_means"]), ("worst 1% of patches", TV["worst_p99"]), ("single worst patch", TV["worst_max"])],
  note="ΔE ≈ 1 is about the smallest difference you can see side by side. Never more than 1 of 255 levels apart.",
  r_h1="Ours vs. ffmpeg lut3d", r_s1=f"ΔE2000 per look · mean (bright) and worst 1% (dim) · 1.0 = barely visible",
  r_h2="Error vs. LUT size", r_s2="worst 1% ΔE against the exact look function", tri="trilinear", tet="tetrahedral",
  r_h3="Time for one 4K frame", r_s3="log scale · numbers are milliseconds", ff="ffmpeg lut3d", nn="numpy nearest", nt="numpy tetrahedral", nl="numpy trilinear",
  ba_h="Before → After", ba_c=["before (test scene)", "teal_orange", "faded_matte"],
  ba_cmd="lut-looks apply scene.png teal_orange -o graded.png", ba_note="Real outputs of this repo on a synthetic scene. Nothing is a photo.",
  measured="MEASURED", foot="CPU only · synthetic images only"),
 "ko": dict(
  lang="ko", eyebrow="lut-looks · .cube 3D LUT", h1="<em>룩</em>을 만들고<br><em>.cube</em> 파일로<br>내보내요.",
  sub="숫자 몇 개로 색감(룩)을 만들고, 사진에 적용하고, 다빈치·프리미어·ffmpeg가 읽는 .cube 파일로 내보내요. ffmpeg 결과와 직접 비교해서 쟀어요.",
  big=f"{TV['mean_of_means']:.2f}", lbl="ffmpeg lut3d와의 평균 ΔE2000", eye=f"룩 {R['looks']}개 · 색 패치 1,728개 차트",
  rows=[("평균", TV["mean_of_means"]), ("나쁜 쪽 1% 패치", TV["worst_p99"]), ("가장 나쁜 패치 1개", TV["worst_max"])],
  note="ΔE 1 정도가 나란히 놓고 겨우 보이는 차이예요. 255단계 중 1단계를 넘게 다른 곳은 없었어요.",
  r_h1="우리 구현 vs ffmpeg lut3d", r_s1="룩별 ΔE2000 · 평균(진한 막대)과 나쁜 쪽 1%(옅은 막대) · 1.0 = 겨우 보임",
  r_h2="LUT 크기별 오차", r_s2="정확한 룩 함수와 비교한 나쁜 쪽 1% ΔE", tri="trilinear(3선형)", tet="tetrahedral(사면체)",
  r_h3="4K 프레임 1장 처리 시간", r_s3="로그 눈금 · 숫자는 밀리초", ff="ffmpeg lut3d", nn="numpy nearest", nt="numpy tetrahedral", nl="numpy trilinear",
  ba_h="Before → After", ba_c=["적용 전(테스트 장면)", "teal_orange", "faded_matte"],
  ba_cmd="lut-looks apply scene.png teal_orange -o graded.png", ba_note="이 저장소가 실제로 만든 결과예요. 코드로 그린 가상 장면이고 사진은 쓰지 않았어요.",
  measured="실측", foot="CPU만 사용 · 합성 이미지만 사용"),
}

def mean_rgb(n):
    img = tools.apply_image(tools.load(None, 240, 135), tools.resolve(n))
    return "#%02x%02x%02x" % tuple(int(v) for v in img.reshape(-1, 3).mean(0))

def hero(t):
    chips = "".join(f'<span class="chip"><span class="dot" style="background:{mean_rgb(n)}"></span>{n}</span>' for n in ("warm_film", "teal_orange", "faded_matte", "bleach_bypass"))
    bars = "".join(f'<div><div class="row"><span>{k}</span><b>{v:.2f}</b></div><div class="bar" style="background:var(--{c});width:{v / 1.3 * 100:.1f}%"></div></div>'
                   for (k, v), c in zip(t["rows"], ("haiku", "fable", "sonnet")))
    return f"""<!doctype html><html class="{t['lang']}"><head><meta charset="utf-8"><link rel="stylesheet" href="../common.css"><style>
.frame{{width:1280px;height:640px;padding:64px 72px;display:grid;grid-template-columns:1.25fr 1fr;gap:56px;align-items:center}}
h1{{font:800 60px/1.04 Inter;letter-spacing:-.035em;margin:22px 0 20px}}
h1 em{{font-style:normal;background:linear-gradient(90deg,var(--sonnet),var(--fable));-webkit-background-clip:text;color:transparent}}
p.sub{{font:400 20px/1.5 Inter;color:var(--text-secondary);max-width:580px}}
.chips{{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px}}
.stat{{padding:36px 36px 30px;position:relative}}
.stat .big{{font:700 100px/1 'JetBrains Mono';letter-spacing:-.04em;margin:14px 0 10px}}
.stat .lbl{{font:500 18px/1.4 Inter;color:var(--text-primary)}}
.stat .note{{font:400 14px/1.5 Inter;color:var(--text-secondary);margin-top:12px}}
.bars{{margin-top:22px;display:grid;gap:10px}} .bar{{height:14px;border-radius:4px}}
.row{{display:flex;justify-content:space-between;font:500 13px 'JetBrains Mono';color:var(--text-secondary);margin-bottom:5px}}
.row b{{color:var(--text-primary);font-weight:500}}
.badge{{position:absolute;top:22px;right:22px;font:600 12px 'JetBrains Mono';color:#0b0c0e;background:var(--haiku);padding:5px 9px;border-radius:6px}}
</style></head><body><div class="frame"><div>
<div class="eyebrow">{t['eyebrow']}</div><h1>{t['h1']}</h1><p class="sub">{t['sub']}</p><div class="chips">{chips}</div></div>
<div class="card stat"><span class="badge">{t['measured']}</span><div class="eyebrow">{t['eye']}</div><div class="big">{t['big']}</div>
<div class="lbl">{t['lbl']}</div><div class="bars">{bars}</div><div class="note">{t['note']}</div></div></div></body></html>"""

def results(t):
    rows = R["vs_ffmpeg"]["tetrahedral"]
    c1 = "".join(f'<div class="r"><span>{r["look"]}</span><div class="tr"><i style="width:{r["p99"] / 1.3 * 100:.1f}%;background:var(--fable);opacity:.35"></i><i style="width:{r["mean"] / 1.3 * 100:.1f}%;background:var(--sonnet)"></i></div><b>{r["mean"]:.2f}</b></div>' for r in rows)
    c2 = ""
    for s in (9, 17, 33, 65):
        a, b = TR[f"{s}_trilinear"]["worst_p99_dE"], TR[f"{s}_tetrahedral"]["worst_p99_dE"]
        c2 += f'<div class="g"><div class="gl">{s}³</div><div class="bb"><div class="r2"><i style="width:{a / 1.9 * 100:.1f}%;background:var(--opus)"></i><b>{a:.2f}</b></div><div class="r2"><i style="width:{b / 1.9 * 100:.1f}%;background:var(--haiku)"></i><b>{b:.2f}</b></div></div></div>'
    c2 += f'<div class="lg"><span><span class="dot" style="background:var(--opus)"></span> {t["tri"]}</span><span><span class="dot" style="background:var(--haiku)"></span> {t["tet"]}</span></div>'
    import math
    sp = [(t["ff"], FF["lut3d_only"], "var(--haiku)"), (t["nn"], NP["nearest"], "var(--opus)"), (t["nt"], NP["tetrahedral"], "var(--sonnet)"), (t["nl"], NP["trilinear"], "var(--fable)")]
    mx = math.log10(NP["trilinear"]) + 0.15
    c3 = "".join(f'<div class="s"><div class="sl">{k}</div><div class="tr"><i style="width:{math.log10(v) / mx * 100:.1f}%;background:{c}"></i></div><b>{v:,.0f} ms</b></div>' for k, v, c in sp)
    return f"""<!doctype html><html class="{t['lang']}"><head><meta charset="utf-8"><link rel="stylesheet" href="../common.css"><style>
.frame{{width:1280px;height:560px;padding:36px 40px;display:grid;grid-template-columns:1.1fr 1fr 1fr;gap:20px}}
.card{{padding:22px 22px 18px;display:flex;flex-direction:column}}
h2{{font:700 22px/1.2 Inter;margin:8px 0 4px}} .sub{{font:400 13px/1.4 Inter;color:var(--text-secondary);margin-bottom:14px}}
.r{{display:grid;grid-template-columns:108px 1fr 40px;gap:8px;align-items:center;margin:5px 0;font:500 13px 'JetBrains Mono'}}
.tr{{position:relative;height:14px;background:#111;border-radius:4px}} .tr i{{position:absolute;left:0;top:0;height:14px;border-radius:4px}}
.r b,.s b,.r2 b{{font:500 13px 'JetBrains Mono';color:var(--text-primary)}} .r span{{color:var(--text-secondary)}}
.g{{display:grid;grid-template-columns:46px 1fr;gap:8px;margin:12px 0;align-items:center}} .gl{{font:700 18px 'JetBrains Mono'}}
.r2{{display:grid;grid-template-columns:1fr 44px;gap:8px;align-items:center;margin:4px 0}} .r2 i{{display:block;height:14px;border-radius:4px}}
.lg{{display:flex;gap:18px;font:500 13px 'JetBrains Mono';color:var(--text-secondary);margin-top:10px}}
.s{{margin:14px 0}} .sl{{font:500 13px 'JetBrains Mono';color:var(--text-secondary);margin-bottom:5px}} .s b{{display:block;margin-top:5px}}
.ref{{position:absolute;top:0;bottom:0;border-left:2px dashed #888}}
</style></head><body><div class="frame">
<div class="card"><div class="eyebrow">Fig. 1</div><h2>{t['r_h1']}</h2><div class="sub">{t['r_s1']}</div>{c1}</div>
<div class="card"><div class="eyebrow">Fig. 2</div><h2>{t['r_h2']}</h2><div class="sub">{t['r_s2']}</div>{c2}</div>
<div class="card"><div class="eyebrow">Fig. 3</div><h2>{t['r_h3']}</h2><div class="sub">{t['r_s3']}</div>{c3}</div>
</div></body></html>"""

def before_after(t):
    tiles = (GEN / f"ba_{t['lang']}")
    tiles.mkdir(exist_ok=True)
    src = tools.load(None, 480, 270)
    flat = np.asarray(Image.fromarray(src))
    imgs = [flat] + [tools.apply_image(src, tools.resolve(n)) for n in ("teal_orange", "faded_matte")]
    for i, a in enumerate(imgs):
        Image.fromarray(a).save(tiles / f"{i}.png")
    cols = "".join(f'<div><img src="ba_{t["lang"]}/{i}.png"><div class="cap">{c}</div></div>' for i, c in enumerate(t["ba_c"]))
    return f"""<!doctype html><html class="{t['lang']}"><head><meta charset="utf-8"><link rel="stylesheet" href="../common.css"><style>
.frame{{width:1280px;height:470px;padding:30px 40px}} h2{{font:700 26px Inter;margin-bottom:16px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}} img{{width:100%;border-radius:10px;display:block;border:1px solid var(--line)}}
.cap{{font:600 16px 'JetBrains Mono';margin:10px 2px 0}} .cmd{{margin-top:16px;font:500 14px 'JetBrains Mono';color:var(--text-secondary)}} .cmd b{{color:var(--text-primary)}}
</style></head><body><div class="frame"><h2>{t['ba_h']}</h2><div class="grid">{cols}</div>
<div class="cmd">$ <b>{t['ba_cmd']}</b> · {t['ba_note']}</div></div></body></html>"""

def shot(page, name, html_text, w, h, suffix):
    p = GEN / f"{name}{suffix}.html"
    p.write_text(html_text, encoding="utf-8")
    page.set_viewport_size({"width": w, "height": h})
    page.goto(p.as_uri()); page.wait_for_load_state("networkidle"); page.evaluate("document.fonts.ready"); page.wait_for_timeout(300)
    page.screenshot(path=str(OUT / f"{name}{suffix.replace('_', '.')}.png"))

def text_images():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); page = b.new_page(device_scale_factor=1)
        for lang, suf in (("en", ""), ("ko", "_ko")):
            t = T[lang]
            shot(page, "hero", hero(t), 1280, 640, suf)
            shot(page, "results", results(t), 1280, 560, suf)
            shot(page, "before-after", before_after(t), 1280, 470, suf)
        b.close()

def gif(frames, path, fps):
    with tempfile.TemporaryDirectory() as tmp:
        for i, f in enumerate(frames):
            f.save(f"{tmp}/f{i:04d}.png")
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{tmp}/f%04d.png",
                        "-vf", "split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4", "-loop", "0", str(path)], check=True)
    print("wrote", path, path.stat().st_size // 1024, "KB")

def demo_gif():
    src = tools.load(None, 480, 270)
    frames = []
    for n in ("teal_orange", "warm_film", "bleach_bypass", "cool_night"):
        lut = tools.resolve(n)
        ramp = list(np.linspace(0, 1, 9)) + [1.0] * 8 + list(np.linspace(1, 0, 7))
        for s in ramp:
            im = Image.fromarray(tools.apply_image(src, lut.strength(float(s))))
            frames.append(tools.label(im, f"{n}  strength {s:.2f}", 16))
    gif(frames, OUT / "demo.gif", 10)

def terminal_gif():
    from playwright.sync_api import sync_playwright
    W = pathlib.Path(tempfile.mkdtemp())
    py = [sys.executable, "-I", "-m", "lut_looks"]
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    cmds = [("python -m lut_looks sample scene -o scene.png", ["sample", "scene", "-o", "scene.png"]),
            ("python -m lut_looks make teal_orange -o teal_orange.cube", ["make", "teal_orange", "-o", "teal_orange.cube"]),
            ("python -m lut_looks apply scene.png teal_orange.cube -o graded.png", ["apply", "scene.png", "teal_orange.cube", "-o", "graded.png"]),
            ("python -m lut_looks verify teal_orange warm_film", ["verify", "teal_orange", "warm_film"]),
            ("python -m lut_looks sheet -o looks.png", ["sheet", "-o", "looks.png"])]
    lines = []
    for shown, args in cmds:
        out = subprocess.run([sys.executable, "-m", "lut_looks", *args], cwd=W, env=env, capture_output=True, text=True).stdout.strip()
        lines += [["cmd", shown], ["out", html.escape(out)]]
        print(shown, "->", out)
    page_html = (HERE / "terminal.tpl.html").read_text(encoding="utf-8").replace("/*LINES*/", json.dumps(lines))
    (GEN / "terminal.html").write_text(page_html.replace('href="common.css"', 'href="../common.css"'), encoding="utf-8")
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = p.chromium.launch(); page = b.new_page(viewport={"width": 960, "height": 420}, device_scale_factor=1)
        page.goto((GEN / "terminal.html").as_uri()); page.wait_for_load_state("networkidle"); page.evaluate("document.fonts.ready")
        fr = []
        for i in range(int(14.5 * 15)):
            page.evaluate(f"render({i / 15})"); page.screenshot(path=f"{tmp}/s{i}.png"); fr.append(Image.open(f"{tmp}/s{i}.png").convert("RGB"))
        b.close()
        gif(fr, OUT / "terminal.gif", 15)
    shutil.rmtree(W, ignore_errors=True)

def sheet():
    tools.contact_sheet(tools.load(None, 960, 540)).save(OUT / "looks.png")

if __name__ == "__main__":
    steps = sys.argv[1:] or ["sheet", "text", "demo", "terminal"]
    for s in steps:
        {"sheet": sheet, "text": text_images, "demo": demo_gif, "terminal": terminal_gif}[s]()
    shutil.rmtree(GEN, ignore_errors=True)
