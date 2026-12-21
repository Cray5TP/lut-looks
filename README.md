<p align="center"><img src="assets/hero.png" alt="Make a look, ship it as a .cube. Average ΔE2000 of 0.23 against ffmpeg lut3d." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-27_passing-00a888?style=flat-square" alt="27 tests passing">
  <img src="https://img.shields.io/badge/vs_ffmpeg-ΔE2000_0.23-00a888?style=flat-square" alt="measured against ffmpeg">
</p>

<h1 align="center">🎞️ 10 color looks from a few numbers,<br>and the .cube files match ffmpeg to 0.23 ΔE.</h1>

<h3 align="center">Create, apply and preview color looks as .cube 3D LUTs for photos and video: warm film, teal and orange, faded matte, bleach bypass and more.<br>Measured on a 1,728-patch color chart against ffmpeg's own lut3d filter, CPU only.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 0.23 ΔE</h2><b>average difference from ffmpeg lut3d</b><br><sub>never more than 1 of 255 levels · worst single patch 1.19 · 10 looks</sub></td>
<td align="center" width="33%"><h2>📐 0.16 ΔE</h2><b>worst 1% error of a 33³ LUT</b><br><sub>against the exact look function · 0.74 at 17³, 0.05 at 65³</sub></td>
<td align="center" width="33%"><h2>⚡ 11 ms</h2><b>per 4K frame with ffmpeg lut3d</b><br><sub>the pure-numpy path takes 2.9 s per 4K frame, use it for stills</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#-glossary">📖 Glossary</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Ours vs ffmpeg, error vs LUT size, time per 4K frame" width="100%"></p>

<p align="center"><img src="assets/demo.gif" alt="Four looks fading in from strength 0 to 1 on a synthetic scene" width="60%"></p>

## 🌱 New here?

A **look** is a color style: "warm like old film", "cold like a night scene". Photo and video editors store a look in a small file called a **LUT** (look-up table) so you can apply the same style to many pictures. The most common LUT file is a text file ending in `.cube`.

This tool does three things. It **makes** a look from a few numbers (temperature, contrast, saturation and so on) and writes it as a `.cube`. It **applies** a look to a picture so you can see the result at once. And it **makes a contact sheet** that shows one picture in every look next to each other. The `.cube` files it writes open in DaVinci Resolve, Premiere Pro and ffmpeg.

The headline **0.23** answers one question: "if I apply my `.cube` here and apply the same file with ffmpeg, how different are the colors?" The answer is a tiny difference, so the file really behaves the same in other programs.

> [!TIP]
> **Just want to try it?** Run `python -m lut_looks sheet -o looks.png` and open `looks.png`. Then run `python -m lut_looks make warm_film -o warm_film.cube` and load that file in your editor.

### 🔢 How to read the numbers

| Number | What it is | How to read it |
|---|---|---|
| **ΔE2000** (e.g. 0.23) | the distance between two colors, as a person's eye would judge it | 0 = identical · about 1 = the smallest difference you can see with two patches touching · 2 to 3 = noticeable · above 5 = clearly different colors |
| **n of 255 levels** | one step of an 8-bit color channel (a normal JPG/PNG/video channel has 256 steps, 0 to 255) | "1 level" is the smallest step a normal image can show, so it is the rounding noise of the format |
| **33³** (LUT size) | the LUT stores colors on a 33 × 33 × 33 grid, 35,937 points | bigger = more accurate and a bigger file: 17³ is 133 KB, 33³ is 970 KB as text |
| **worst 1%** (p99) | the error that 99% of the pixels stay below | shows the bad corners, not just the average |
| **ms per 4K frame** | milliseconds to grade one 3840×2160 frame | video at 30 fps needs under 33 ms per frame |

## Before → After

<p align="center"><img src="assets/before-after.png" alt="A synthetic test scene before and after two looks" width="100%"></p>

All three tiles are real outputs of this repository on a procedurally drawn scene (sky, hills, lake, a gray ramp and color swatches). Regenerate them with `python assets/src/build.py`. Every built-in look on one sheet:

<p align="center"><img src="assets/looks.png" alt="Contact sheet with the original and all 10 looks" width="100%"></p>

## 🤔 Why

Free LUT packs are everywhere, but their license is often unclear and you cannot tell how they were made. Here a look is a handful of numbers you can read, change and version, and the `.cube` is just the export. The part that usually goes unchecked is whether another program reads the file the same way, so this repo compares its own result with ffmpeg's `lut3d` on a color chart and shows the difference as a number.

| Command | What it does |
|---|---|
| `list` | show the 10 built-in looks and their numbers |
| `make LOOK -o x.cube` | write a look as `.cube` (`--size`, `--strength`, `--set saturation=1.3`) |
| `apply IMG LOOK_OR_CUBE -o out.png` | grade an image (`--strength`, `--method trilinear\|tetrahedral\|nearest`) |
| `sheet -o looks.png` | contact sheet of all looks (`--source your.jpg` to use your own image) |
| `compare IMG LOOK -o ba.png` | before and after side by side |
| `video IN LOOK -o out.mp4` | grade a video with ffmpeg's `lut3d` |
| `sample scene\|chart -o x.png` | write the synthetic test images |
| `verify [LOOK ...]` | compare with ffmpeg on the color chart (CIEDE2000) |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="make, apply, verify and sheet commands with their real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/lut-looks
cd lut-looks
pip install -e .                      # needs numpy and Pillow; ffmpeg is optional (video, verify)
lut-looks sheet -o looks.png          # every look on a synthetic scene
lut-looks make teal_orange -o teal_orange.cube
```

Ready-made `.cube` files (17³, generated by this code) are in `examples/looks/`. For a 33³ file run `make` as above, it is the default size.

```python
from lut_looks import get_look, Lut3D
lut = get_look("warm_film", saturation=1.2).to_lut(33)   # override any number
lut.write_cube("mine.cube")
graded = Lut3D.read_cube("mine.cube").apply(rgb_float_array, "tetrahedral")   # (..., 3) floats in 0..1
```

Use it in ffmpeg directly: `ffmpeg -i in.mp4 -vf "lut3d=file=teal_orange.cube:interp=tetrahedral" out.mp4`. In DaVinci Resolve copy the file into the LUT folder; in Premiere use Lumetri Color, Creative, Look, Browse.

## 📊 Results

<table align="center">
<tr>
<td align="center"><b>ΔE2000 against ffmpeg lut3d</b><br>mean 0.23, worst 1% 0.94, worst patch 1.19<br><sub><b>Fig. 1</b> in the figure above</sub></td>
<td align="center"><b>Identity LUT</b><br>0 levels of change, trilinear and tetrahedral<br><sub>and a .cube write then read changes a value by at most 5.1e-7</sub></td>
</tr>
<tr>
<td align="center"><b>LUT size</b><br>9³: 1.71 · 17³: 0.74 · 33³: 0.20 · 65³: 0.05 (trilinear, worst 1% ΔE)<br><sub><b>Fig. 2</b> above · tetrahedral is 1.63, 0.74, 0.16, 0.06</sub></td>
<td align="center"><b>Speed, one 4K frame</b><br>ffmpeg 11 ms · numpy nearest 328 ms · tetrahedral 2.9 s · trilinear 4.2 s<br><sub><b>Fig. 3</b> above</sub></td>
</tr>
</table>

How it was measured (`python analysis/bench.py`, raw numbers in `analysis/results.json`): AMD64 with 32 threads, numpy 2.4.6, ffmpeg N-118175 (2024-12-27 build), 2026-12-16, CPU only. The chart is 1,728 flat patches (12³ colors placed between the LUT grid points on purpose) plus a gray ramp. Both programs read the same 8-bit PNG and write 8-bit, so the compared values are already rounded. In 10 looks, the two results differ by at most 1 level in any channel, and 19.7% of the pixels are bit-identical on average. Trilinear and tetrahedral give nearly the same mean (0.235 and 0.234 against ffmpeg). Speed is the median of 3 runs on random 4K data for numpy, and for ffmpeg the per-frame time over 60 frames (median of 3 runs) minus a run without the filter.

## ⚙️ How it works

1. A **look** is a small set of numbers, applied in this order: exposure, temperature and tint, S-curve contrast, shadow and highlight tints, saturation, bleach bypass, gamma, then fade (lifted blacks) and ceiling.
2. The function is sampled on an N×N×N grid of colors (N = 33 by default). That grid is the **3D LUT**.
3. `.cube` stores the grid as text, one `R G B` line per grid point, with the **red index changing fastest** (the order DaVinci, Premiere and ffmpeg expect).
4. To apply a LUT, each pixel is found inside a small cube of grid cells and the stored colors are blended. **Trilinear** blends all 8 corners. **Tetrahedral** splits the cell into 6 tetrahedra and blends only 4 corners, which follows the gray axis more closely.
5. `--strength 0.5` blends the LUT halfway with the identity LUT, which is exact because a LUT is linear in its table.

| Look | Idea |
|---|---|
| `warm_film` | warm highlights, slightly green-blue shadows, lifted blacks |
| `teal_orange` | teal shadows, orange highlights, strong contrast |
| `faded_matte` | raised blacks, lowered whites, soft color |
| `bleach_bypass` | silvery and gritty, low color, high contrast |
| `cool_night` | darker, blue, muted |
| `golden_hour` | warm light, soft contrast |
| `vivid_pop` | saturated and punchy |
| `cross_process` | green-blue shadows, orange-yellow highlights, strong contrast |
| `soft_pastel` | bright, flat, light colors |
| `mono_noir` | black and white with strong contrast |

## 🖼️ Using your own photos (optional)

Nothing here needs a photo. The contact sheet and the demo use a scene drawn by code. If you want to grade your own file, pass it explicitly: `lut-looks apply my.jpg warm_film -o out.png` or `lut-looks sheet --source my.jpg -o looks.png`. The tool only reads the files you name.

## ⚠️ Limits

- **Display-referred sRGB / Rec.709 only.** The looks assume normal gamma-encoded 0..1 video or photos. Log or HDR footage (S-Log, V-Log, HLG, PQ) needs a conversion LUT first.
- **No gamut mapping.** Colors outside 0..1 are clipped, which is also how a plain `.cube` behaves.
- **8-bit images in the CLI.** `apply` reads and writes 8-bit RGB (alpha and 16-bit files are not preserved). The numpy API itself works in float.
- **The numpy path is slow for video.** 2.9 s per 4K frame in tetrahedral; use `lut-looks video` (ffmpeg) for clips.
- **Tetrahedral is only a little better than trilinear for these smooth looks** (worst 1% at 33³: 0.16 against 0.20 ΔE; same mean). It helps more with sharp, hand-made LUTs.
- **3D LUTs only.** 1D LUTs and `DOMAIN_MIN/MAX` other than 0..1 are rejected with an error. Looks are tasteful starting points, not film-stock emulation.
- Measured against ffmpeg only; DaVinci Resolve and Premiere were not tested here.

## 📖 Glossary

- **LUT (look-up table):** a table that says "this input color becomes that output color", used to apply a color style quickly.
- **.cube:** a plain text LUT file format (Adobe/Resolve style): a header with the size and then one RGB line per grid point.
- **3D LUT:** a LUT with three inputs (R, G and B together), so it can change hue and saturation, not just brightness.
- **Interpolation:** guessing the output for a color that sits between two grid points. Trilinear and tetrahedral are two ways to do it.
- **ΔE (delta E), CIEDE2000:** a number for how different two colors look to a human. Smaller is closer.
- **Gamut:** the range of colors a screen or format can show. sRGB and Rec.709 share the same one.
- **Rec.709:** the standard color setup for HD video, nearly the same colors as sRGB for photos.
- **Level (0 to 255):** one step of an 8-bit color channel.
- **Identity LUT:** a LUT that changes nothing, used to check the pipeline.
- **Strength:** how much of a look to apply, 0 (none) to 1 (full).

## ⭐ If this helped

A star helps others find it. Issues with looks you would like to see are welcome.

## 📄 License

MIT, see [LICENSE](LICENSE) and [CREDITS.md](CREDITS.md). Every look, LUT and test image is generated by the code in this repo.
