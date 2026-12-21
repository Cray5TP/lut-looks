"""Parametric looks: a handful of numbers -> a color function -> a 3D LUT."""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass

import numpy as np

from .lut import Lut3D

LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)  # Rec.709 weights


@dataclass(frozen=True)
class Look:
    exposure: float = 0.0       # stops, + = brighter
    temperature: float = 0.0    # + warm (more red, less blue), - cool
    tint: float = 0.0           # + magenta, - green
    contrast: float = 0.0       # S-curve strength, - = flatter
    saturation: float = 1.0     # 1 = unchanged, 0 = black & white
    shadows: tuple = (0.0, 0.0, 0.0)     # RGB offset added to the dark parts
    highlights: tuple = (0.0, 0.0, 0.0)  # RGB offset added to the bright parts
    bleach: float = 0.0         # 0..1, bleach-bypass mix (gritty, silvery, low color)
    fade: float = 0.0           # lifts the blacks (matte)
    ceiling: float = 1.0        # caps the whites
    gamma: float = 1.0          # > 1 brightens the mid-tones

    def __call__(self, x: np.ndarray) -> np.ndarray:
        x = np.clip(np.asarray(x, np.float32), 0, 1) * 2.0 ** self.exposure
        x = x * np.array([1 + 0.25 * self.temperature, 1 - 0.12 * self.tint, 1 - 0.25 * self.temperature], np.float32)
        x = np.clip(x, 0, 1)
        if self.contrast:
            k = self.contrast * 3.0
            s = lambda v: 1 / (1 + np.exp(-k * (v - 0.5)))
            x = (s(x) - s(0.0)) / (s(1.0) - s(0.0))
        y = x @ LUMA
        x = x + np.outer((1 - y) ** 2, self.shadows) + np.outer(y ** 2, self.highlights)
        y = x @ LUMA
        x = y[:, None] + (x - y[:, None]) * self.saturation
        if self.bleach:
            ov = np.where(y[:, None] < 0.5, 2 * y[:, None] * x, 1 - 2 * (1 - y[:, None]) * (1 - x))  # overlay(luma, color)
            x = x * (1 - self.bleach) + ov * self.bleach
        x = np.clip(x, 0, 1) ** (1.0 / self.gamma)
        return np.clip(self.fade + x * (self.ceiling - self.fade), 0, 1)

    def to_lut(self, size: int = 33, title: str = "look") -> Lut3D:
        return Lut3D.from_function(self, size, title)

    def replace(self, **kw) -> "Look":
        return dataclasses.replace(self, **kw)


LOOKS = {
    "warm_film": Look(temperature=0.35, contrast=0.8, saturation=1.05, fade=0.03, shadows=(-0.01, 0.01, 0.025), highlights=(0.04, 0.015, -0.03)),
    "teal_orange": Look(contrast=0.9, saturation=1.15, shadows=(-0.06, 0.0, 0.05), highlights=(0.07, 0.02, -0.07)),
    "faded_matte": Look(contrast=0.3, saturation=0.88, fade=0.10, ceiling=0.95, shadows=(0.0, 0.01, 0.02)),
    "bleach_bypass": Look(bleach=0.65, contrast=1.0, saturation=0.9),
    "cool_night": Look(exposure=-0.3, temperature=-0.5, contrast=0.6, saturation=0.85, shadows=(-0.02, 0.0, 0.06)),
    "golden_hour": Look(exposure=0.1, temperature=0.65, tint=0.05, saturation=1.1, contrast=0.4, highlights=(0.05, 0.02, -0.04)),
    "vivid_pop": Look(contrast=0.6, saturation=1.4, gamma=1.05),
    "cross_process": Look(contrast=1.0, saturation=1.2, shadows=(0.0, 0.04, 0.06), highlights=(0.07, 0.04, -0.09)),
    "soft_pastel": Look(exposure=0.2, tint=0.1, contrast=-0.5, saturation=0.8, fade=0.06, highlights=(0.02, 0.0, 0.02)),
    "mono_noir": Look(contrast=1.3, saturation=0.0, gamma=0.95),
}


def get_look(name: str, **overrides) -> Look:
    if name not in LOOKS:
        raise KeyError(f"unknown look {name!r}; choose from {', '.join(LOOKS)}")
    return LOOKS[name].replace(**overrides) if overrides else LOOKS[name]
