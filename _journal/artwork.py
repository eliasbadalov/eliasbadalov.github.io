"""Render the journal's two paper textures. Optional tools: NumPy and Pillow."""
from pathlib import Path
import numpy as np
from PIL import Image

DEST = Path(__file__).resolve().parents[1] / "assets"


def rgb(value):
    return np.array(list(bytes.fromhex(value)), dtype=np.float32)


def smooth(lo, hi, value):
    unit = np.clip((value - lo) / (hi - lo), 0, 1)
    return unit * unit * (3 - 2 * unit)


def render(dark):
    width, height = 2304, 1440
    x, y = np.meshgrid(np.linspace(0, 1, width, dtype=np.float32),
                       np.linspace(0, 1, height, dtype=np.float32))
    base = rgb("142331" if dark else "f4f7f8")
    color = np.broadcast_to(base, (height, width, 3)).copy()

    def wash(light, night, amount):
        tint = rgb(night if dark else light)
        color[:] += (tint - color) * np.clip(amount, 0, 1)[..., None]

    wash("cedee8", "233b4a", .62 * x + .15 * (1 - y))
    # Each crest has a broad lee side, a narrow reflected light and a fine edge.
    # The crests spread apart toward the margins like a stack of curved sheets.
    def fold(distance, weight, breadth):
        d = distance / breadth
        wash("95afc0", "354f64", weight * .78 * np.exp(-((d + .78) / .94) ** 2))
        wash("b6c5d5", "52657a", weight * .38 * np.exp(-((d + .28) / .24) ** 2))
        wash("fbfcfc", "7393a6", weight * .78 * np.exp(-((d - .075) / .165) ** 2))
        wash("fffefa", "98b8c7", weight * .52 * np.exp(-(d / .028) ** 2))
        wash("c6d5de", "1b3141", weight * .25 * np.exp(-((d - .55) / .54) ** 2))

    lower = .82 - .22*x + .12*np.sin(5.9*x-.28) - .095*np.sin(2.9*x+.47)
    fold(y-lower, .20+.28*x, .12)
    fold(y-lower-.055-.025*np.cos(6*x), .14+.12*x, .048)
    axis = .39 - .42*x + .118*np.sin(6.5*x-.88) + .052*np.sin(3.5*x+1.1)
    spread = .040 + .052*(.5+.5*np.cos(5.4*x+.6)) + .065*x**2
    weight = .30 + .66*smooth(.24, .94, x)
    for depth, strength, breadth in [(-1.55,.55,.082),(-.82,.76,.061),(-.24,.72,.055),(.40,.86,.065),(1.25,.58,.084)]:
        curve = axis + depth*spread + .015*np.sin(6*x + depth*.68)
        fold(y-curve, weight*strength, breadth)
    # A matte reading area lets the figures and type retain their contrast.
    wash("f3f6f8","142330",.38*np.exp(-((x-.26)/.42)**2-((y-.55)/.38)**2))
    wash("f4f7f8","142331",smooth(.76,1,y))
    noise = np.random.default_rng(27).normal(0,.40,(height,width,1))
    image = Image.fromarray(np.uint8(np.clip(color + noise, 0, 255)))
    name = "tide-night.webp" if dark else "tide-day.webp"
    image.save(DEST/name, quality=94, method=6)


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    for dark in (False, True):
        render(dark)
