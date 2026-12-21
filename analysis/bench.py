"""Measures every number quoted in the README. Run: python analysis/bench.py  ->  analysis/results.json"""
import json, os, platform, statistics, subprocess, sys, tempfile, time
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lut_looks import LOOKS, Lut3D, charts, tools
from lut_looks.metrics import delta_e_rgb

HERE = os.path.dirname(__file__)
R = {"machine": f"{platform.processor() or platform.machine()}, {os.cpu_count()} threads, numpy {np.__version__}, {platform.system()} (CPU only)"}
chart, scene = charts.color_chart(), charts.scene(960, 540)

# 1. identity LUT and .cube round trip
ident = Lut3D.identity(33)
f = chart.astype(np.float32) / 255
R["identity"] = {m: {"max_abs_float": float(np.abs(ident.apply(f, m) - f).max()),
                     "max_levels_8bit": int(np.abs(tools.apply_image(chart, ident, m).astype(int) - chart).max())} for m in ("trilinear", "tetrahedral")}
rt = []
with tempfile.TemporaryDirectory() as tmp:
    for n, lk in LOOKS.items():
        a = lk.to_lut(33, n); p = os.path.join(tmp, n + ".cube"); a.write_cube(p)
        rt.append(float(np.abs(Lut3D.read_cube(p).table - a.table).max()))
R["cube_roundtrip_max_abs"] = max(rt)

# 2. ours vs ffmpeg lut3d (8-bit chart, CIEDE2000)
ff = tools.ffmpeg_exe()
R["ffmpeg_version"] = subprocess.run([ff, "-version"], capture_output=True, text=True).stdout.splitlines()[0]
R["vs_ffmpeg"] = {i: [tools.verify_against_ffmpeg(n, i) for n in LOOKS] for i in ("tetrahedral", "trilinear")}
for i, rows in R["vs_ffmpeg"].items():
    R[f"vs_ffmpeg_{i}_summary"] = {"mean_of_means": statistics.mean(r["mean"] for r in rows), "worst_p99": max(r["p99"] for r in rows), "worst_max": max(r["max"] for r in rows), "max_levels": max(r["max_levels"] for r in rows), "same_pct_mean": statistics.mean(r["same_pct"] for r in rows)}

# 3. LUT size accuracy vs the exact look function (float, no 8-bit rounding)
sf = scene.astype(np.float32) / 255
flat = sf.reshape(-1, 3)
acc = {}
for size in (9, 17, 33, 65):
    for m in ("trilinear", "tetrahedral"):
        means, p99s = [], []
        for n, lk in LOOKS.items():
            exact = lk(flat)
            de = delta_e_rgb(Lut3D.from_function(lk, size).apply(sf, m).reshape(-1, 3), exact)
            means.append(de.mean()); p99s.append(np.percentile(de, 99))
        acc[f"{size}_{m}"] = {"mean_dE": float(np.mean(means)), "worst_p99_dE": float(np.max(p99s))}
R["size_accuracy"] = acc

# 4. speed on one 4K frame (numpy, single process) + ffmpeg lut3d
rng = np.random.default_rng(0)
frame = rng.random((2160, 3840, 3), dtype=np.float32)
lut = LOOKS["teal_orange"].to_lut(33)
sp = {}
for m in ("nearest", "trilinear", "tetrahedral"):
    ts = []
    for _ in range(3):
        t = time.perf_counter(); lut.apply(frame, m); ts.append(time.perf_counter() - t)
    sp[m] = statistics.median(ts) * 1000
R["speed_4k_ms_numpy"] = sp
with tempfile.TemporaryDirectory() as tmp:
    lut.write_cube(os.path.join(tmp, "k.cube"))
    def run(vf):
        t = time.perf_counter()
        subprocess.run([ff, "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=3840x2160:rate=30", "-frames:v", "60", "-vf", vf, "-f", "null", "-"], check=True, cwd=tmp)
        return (time.perf_counter() - t) / 60 * 1000
    base = statistics.median(run("format=rgb24") for _ in range(3))
    full = statistics.median(run("format=rgb24,lut3d=file=k.cube:interp=tetrahedral") for _ in range(3))
    R["speed_4k_ms_ffmpeg"] = {"baseline_per_frame": base, "with_lut3d_per_frame": full, "lut3d_only": full - base}

# 5. file sizes
with tempfile.TemporaryDirectory() as tmp:
    for s in (17, 33):
        p = os.path.join(tmp, "a.cube"); lut_ = LOOKS["warm_film"].to_lut(s); lut_.write_cube(p)
        R[f"cube_bytes_{s}"] = os.path.getsize(p)
R["looks"] = len(LOOKS)
json.dump(R, open(os.path.join(HERE, "results.json"), "w"), indent=1)
print(json.dumps(R, indent=1))
