"""Synthetic test images: no photos, nothing to license. Everything is drawn by code."""
import numpy as np


def color_chart(patch: int = 12, steps: int = 12) -> np.ndarray:
    """steps^3 flat patches covering the RGB cube (offset from the LUT grid on purpose) + a gray ramp. uint8."""
    v = (np.arange(steps) + 0.5) / steps
    r, g, b = np.meshgrid(v, v, v, indexing="ij")
    cols = np.stack([r, g, b], -1).reshape(-1, 3)
    per_row = 48
    rows = -(-len(cols) // per_row)
    img = np.zeros((rows, per_row, 3))
    img.reshape(-1, 3)[: len(cols)] = cols
    img = np.kron(img, np.ones((patch, patch, 1)))
    ramp = np.repeat(np.linspace(0, 1, img.shape[1])[None, :, None], 3, 2).repeat(patch * 2, 0)  # gray ramp
    return np.round(np.concatenate([img, ramp], 0) * 255).astype(np.uint8)


def scene(w: int = 960, h: int = 540, seed: int = 7) -> np.ndarray:
    """A procedural landscape at dusk (sky, sun, hills, lake, houses) + gray ramp + 8 color swatches. uint8."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float64)
    yy, xx = y / h, x / w
    hor = 0.52
    sky = np.stack([0.30 + 0.55 * yy / hor, 0.50 + 0.30 * yy / hor, 0.80 - 0.10 * yy / hor], -1)
    d = np.hypot((xx - 0.68) * w, (yy - 0.40) * h)
    sky += (np.exp(-(d / (0.16 * h)) ** 2)[..., None] * np.array([0.55, 0.35, 0.10]))
    sky = np.where((d < 0.035 * h)[..., None], np.array([1.0, 0.96, 0.82]), sky)
    img = np.clip(sky, 0, 1)

    def ridge(base, amp, freq, col, shade):
        ph = rng.uniform(0, 6.28, 4)
        prof = base + amp * sum(np.sin(2 * np.pi * freq * (i + 1) * xx + ph[i]) / (i + 1) for i in range(4))
        m = (yy > prof)[..., None]
        grad = np.array(col) * (1 - shade * (yy - prof)[..., None] * 3)
        return np.where(m, np.clip(grad, 0, 1), img)

    img = ridge(0.40, 0.035, 1.3, (0.35, 0.45, 0.60), 0.6)
    img = ridge(0.47, 0.030, 2.1, (0.20, 0.40, 0.25), 0.8)
    img = ridge(0.52, 0.015, 3.0, (0.50, 0.58, 0.20), 0.5)
    lake = (yy > 0.64) & (yy < 0.86)
    refl = np.stack([0.30 + 0.35 * np.exp(-((xx - 0.68) / 0.08) ** 2), 0.45 + 0.1 * 0.3 * np.sin(yy * 90), 0.62 - 0.1 * yy], -1)
    img = np.where(lake[..., None], np.clip(refl, 0, 1), img)
    shore = (yy >= 0.86)[..., None]
    img = np.where(shore, np.array([0.55, 0.42, 0.28]) * (0.8 + 0.2 * np.sin(xx * 40)[..., None]), img)
    for hx, hw, hh, col in [(0.12, 0.10, 0.09, (0.82, 0.30, 0.22)), (0.25, 0.07, 0.07, (0.92, 0.88, 0.78)), (0.80, 0.09, 0.08, (0.25, 0.35, 0.60))]:
        x0, x1, y1 = int(hx * w), int((hx + hw) * w), int(0.64 * h)
        y0 = y1 - int(hh * h)
        img[y0:y1, x0:x1] = col
        img[y0 - int(0.03 * h):y0, x0:x1] = np.array(col) * 0.55
        for wx in range(x0 + 6, x1 - 8, 18):
            img[y0 + 8:y0 + 20, wx:wx + 9] = (1.0, 0.85, 0.45)
    img += rng.normal(0, 0.004, img.shape)
    sw = int(0.07 * h)  # bottom strip: ramp + swatches
    ramp = np.repeat(np.linspace(0, 1, w // 2)[None, :, None], 3, 2).repeat(sw, 0)
    cols = [(0.9, 0.2, 0.2), (0.95, 0.6, 0.15), (0.95, 0.9, 0.2), (0.2, 0.7, 0.3), (0.15, 0.7, 0.75), (0.2, 0.3, 0.85), (0.6, 0.25, 0.75), (0.5, 0.5, 0.5)]
    sws = np.concatenate([np.ones((sw, (w - w // 2) // 8, 3)) * np.array(c) for c in cols], 1)
    strip = np.concatenate([ramp, np.pad(sws, ((0, 0), (0, w - w // 2 - sws.shape[1]), (0, 0)), mode="edge")], 1)
    img[h - sw:] = strip
    return np.round(np.clip(img, 0, 1) * 255).astype(np.uint8)
