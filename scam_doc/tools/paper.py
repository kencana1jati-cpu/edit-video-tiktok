#!/usr/bin/env python3
"""Procedural warm mustard-yellow paper (aged texture, fibres, grain, soft stains, darker edges) - no stock assets.
Usage: python3 tools/paper.py out_dir"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(42)
def noise(h, w, s): return gaussian_filter(rng.standard_normal((h, w)), s)
def paper(w, h, base=(232, 196, 104), seed_edge=True):
    n = 0.55 * noise(h, w, 60) / 0.0066 * 0.004 + 0.35 * noise(h, w, 14) / 0.02 * 0.004 + 0.25 * noise(h, w, 2.5) / 0.1 * 0.006
    n = (n - n.mean()) / (n.std() + 1e-6)
    img = np.ones((h, w, 3)) * np.array(base, float)
    img += n[..., None] * np.array([9, 8, 5])                      # mottling
    g = rng.standard_normal((h, w)); img += g[..., None] * 3.2      # grain
    # fibres: short thin streaks
    f = np.zeros((h, w))
    for _ in range(int(w * h / 900)):
        y, x = rng.integers(0, h), rng.integers(0, w); L = rng.integers(6, 30); a = rng.uniform(0, np.pi)
        xs = (x + np.cos(a) * np.arange(L)).astype(int) % w; ys = (y + np.sin(a) * np.arange(L)).astype(int) % h
        f[ys, xs] += rng.uniform(-1, 1)
    img += gaussian_filter(f, 0.6)[..., None] * np.array([10, 9, 6])
    # soft stains
    for _ in range(max(2, int(w * h / 1.5e6))):
        cy, cx, r = rng.integers(0, h), rng.integers(0, w), rng.integers(80, 260)
        yy, xx = np.ogrid[:h, :w]; d = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
        ring = np.exp(-((d - r) / 10) ** 2) * 0.6 + np.exp(-(d / r) ** 2) * 0.25
        img -= ring[..., None] * np.array([14, 16, 12])
    if seed_edge:   # darker, burnt edges
        yy, xx = np.mgrid[:h, :w]; e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)).astype(float)
        img *= (0.80 + 0.20 * np.clip(e / (0.09 * min(w, h)), 0, 1) ** 0.6)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
paper(3240, 5760).save(os.path.join(OUT, "board.jpg"), quality=86)
paper(1080, 1920).save(os.path.join(OUT, "screen.jpg"), quality=88)          # the investigation board (camera pans over it)
paper(900, 1200, (240, 210, 132), False).save(os.path.join(OUT, "card.jpg"), quality=90)   # lighter note cards
paper(900, 1200, (204, 162, 84), False).save(os.path.join(OUT, "kraft.jpg"), quality=90)  # darker kraft strips
print("ok")
# film grain tile and vignette (overlay textures)
g = rng.standard_normal((960, 540)); g = gaussian_filter(g, 0.7); g = (g - g.min()) / (g.max() - g.min())
a = (np.abs(g - 0.5) * 2) ** 2 * 60
Image.fromarray(np.dstack([g * 255, g * 255, g * 255, a]).astype(np.uint8), "RGBA").save(os.path.join(OUT, "grain.png"))
yy, xx = np.mgrid[:960, :540]; d = np.sqrt(((xx - 270) / 270) ** 2 + ((yy - 480) / 480) ** 2)
v = np.clip((d - 0.55) / 0.75, 0, 1) ** 1.6 * 150
Image.fromarray(np.dstack([np.full_like(v, 40), np.full_like(v, 24), np.full_like(v, 6), v]).astype(np.uint8), "RGBA").save(os.path.join(OUT, "vignette.png"))
print("textures ok")
