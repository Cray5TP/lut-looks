"""3D LUT container: build from a function, read/write .cube, apply with trilinear / tetrahedral lookup."""
from __future__ import annotations

import numpy as np

METHODS = ("trilinear", "tetrahedral", "nearest")


class Lut3D:
    """table[r, g, b] -> output RGB (float32, 0..1). Inputs are RGB in 0..1."""

    def __init__(self, table: np.ndarray, title: str = "lut-looks"):
        table = np.asarray(table, dtype=np.float32)
        n = table.shape[0]
        if table.shape != (n, n, n, 3) or n < 2:
            raise ValueError(f"table must be (N,N,N,3) with N>=2, got {table.shape}")
        self.table, self.size, self.title = table, n, title

    # ---- construction -------------------------------------------------
    @classmethod
    def identity(cls, size: int = 33, title: str = "identity") -> "Lut3D":
        return cls.from_function(lambda x: x, size, title)

    @classmethod
    def from_function(cls, fn, size: int = 33, title: str = "lut-looks") -> "Lut3D":
        """Sample fn((M,3) array in 0..1) -> (M,3) on a size^3 grid."""
        g = np.linspace(0.0, 1.0, size, dtype=np.float32)
        r, gg, b = np.meshgrid(g, g, g, indexing="ij")
        grid = np.stack([r, gg, b], -1).reshape(-1, 3)
        out = np.clip(np.asarray(fn(grid), dtype=np.float32), 0.0, 1.0)
        return cls(out.reshape(size, size, size, 3), title)

    def strength(self, s: float) -> "Lut3D":
        """Blend with the identity LUT: 0 = no change, 1 = full look (exact, a LUT is linear in its table)."""
        ident = Lut3D.identity(self.size).table
        return Lut3D(ident + float(s) * (self.table - ident), self.title)

    # ---- .cube I/O ----------------------------------------------------
    def write_cube(self, path: str) -> None:
        # .cube order: the RED index changes fastest, then green, then blue
        flat = self.table.transpose(2, 1, 0, 3).reshape(-1, 3)
        with open(path, "w", newline="\n") as f:
            f.write(f'TITLE "{self.title}"\nLUT_3D_SIZE {self.size}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n')
            np.savetxt(f, flat, fmt="%.6f")

    @classmethod
    def read_cube(cls, path: str) -> "Lut3D":
        size, title, rows = None, "cube", []
        for raw in open(path, encoding="utf-8-sig"):
            line = raw.split("#")[0].strip()
            if not line:
                continue
            key = line.split()[0]
            if key == "TITLE":
                title = line[5:].strip().strip('"')
            elif key == "LUT_3D_SIZE":
                size = int(line.split()[1])
            elif key == "LUT_1D_SIZE":
                raise ValueError("1D LUTs are not supported")
            elif key == "DOMAIN_MIN" and [float(v) for v in line.split()[1:]] != [0, 0, 0]:
                raise ValueError("DOMAIN_MIN other than 0 0 0 is not supported")
            elif key == "DOMAIN_MAX" and [float(v) for v in line.split()[1:]] != [1, 1, 1]:
                raise ValueError("DOMAIN_MAX other than 1 1 1 is not supported")
            elif key[0] in "-+.0123456789":
                rows.append([float(v) for v in line.split()[:3]])
        if size is None or len(rows) != size ** 3:
            raise ValueError(f"bad .cube: size={size}, rows={len(rows)}")
        t = np.asarray(rows, dtype=np.float32).reshape(size, size, size, 3)  # index [b, g, r]
        return cls(t.transpose(2, 1, 0, 3), title)

    # ---- apply --------------------------------------------------------
    def apply(self, rgb: np.ndarray, method: str = "tetrahedral", chunk: int = 1 << 20) -> np.ndarray:
        """rgb: float array (..., 3) in 0..1 -> float32 array of the same shape."""
        if method not in METHODS:
            raise ValueError(f"method must be one of {METHODS}")
        shape = rgb.shape
        flat = np.clip(rgb.reshape(-1, 3), 0.0, 1.0).astype(np.float32, copy=False)
        out = np.empty_like(flat)
        t = self.table.reshape(-1, 3)
        for a in range(0, len(flat), chunk):  # chunks keep memory flat on 4K frames
            out[a:a + chunk] = _lookup(t, self.size, flat[a:a + chunk], method)
        return out.reshape(shape)


def _lookup(t, n, x, method):
    p = x * (n - 1)
    if method == "nearest":
        i = np.rint(p).astype(np.int64)
        return t[(i[:, 0] * n + i[:, 1]) * n + i[:, 2]]
    i0 = np.minimum(np.floor(p).astype(np.int64), n - 2)
    f = p - i0
    base = (i0[:, 0] * n + i0[:, 1]) * n + i0[:, 2]
    sr, sg, sb = n * n, n, 1  # flat-index steps for +1 in r, g, b

    def at(dr, dg, db):
        return t[base + dr * sr + dg * sg + db * sb]

    fr, fg, fb = f[:, :1], f[:, 1:2], f[:, 2:]
    if method == "trilinear":
        c00 = at(0, 0, 0) * (1 - fr) + at(1, 0, 0) * fr
        c01 = at(0, 0, 1) * (1 - fr) + at(1, 0, 1) * fr
        c10 = at(0, 1, 0) * (1 - fr) + at(1, 1, 0) * fr
        c11 = at(0, 1, 1) * (1 - fr) + at(1, 1, 1) * fr
        c0 = c00 * (1 - fg) + c10 * fg
        c1 = c01 * (1 - fg) + c11 * fg
        return c0 * (1 - fb) + c1 * fb
    # tetrahedral: walk from corner 000 to 111 along the axes, biggest fraction first
    out = np.empty((len(x), 3), np.float32)
    r, g, b = f[:, 0], f[:, 1], f[:, 2]
    cases = [  # (mask, path of three axes, fractions in that order)
        ((r >= g) & (g >= b), "rgb"), ((r >= b) & (b > g), "rbg"), ((b > r) & (r >= g), "brg"),
        ((g > r) & (r >= b), "grb"), ((g >= b) & (b > r), "gbr"), ((b > g) & (g > r), "bgr"),
    ]
    step = {"r": (1, 0, 0), "g": (0, 1, 0), "b": (0, 0, 1)}
    for mask, path in cases:
        if not mask.any():
            continue
        idx, bs = np.nonzero(mask)[0], base[mask]
        pos, acc = [0, 0, 0], t[bs].copy()
        for ax in path:
            prev = t[bs + pos[0] * sr + pos[1] * sg + pos[2] * sb]
            pos = [a + s for a, s in zip(pos, step[ax])]
            cur = t[bs + pos[0] * sr + pos[1] * sg + pos[2] * sb]
            acc += (cur - prev) * f[idx, "rgb".index(ax)][:, None]
        out[idx] = acc
    return out
