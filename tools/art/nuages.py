"""Quatre nuages peints, deux par rangée."""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter
W, H = 512, 256; out = np.zeros((H * 2, W * 2, 4), np.uint8); S = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
y, x = np.meshgrid(np.arange(H), np.arange(W), indexing='ij')
for k in range(4):
    r = np.random.default_rng(40 + k); d = np.full((H, W), -1e9); lum = np.zeros((H, W)); n = 26
    B = []
    for i in range(n): t = r.random(); cx = 256 + (t - .5) * 380; env = np.sin(np.pi * (.08 + .84 * t)); R = 16 + 44 * env * (.45 + .55 * r.random()); cy = 196 - R * .55 - env * 95 * r.random() ** 1.3; B.append((cy, cx, R))
    w = gaussian_filter(r.random((H, W)), 5); w = (w - .5) / w.std() * 3.2
    for cy, cx, R in sorted(B): 
        dd = R - np.hypot(x - cx, (y - cy) * 1.08) + w; m = dd > 0; l = (-(x - cx) * .45 - (y - cy) * .9) / R + (dd / R) * .25; new = m & (dd > -1); lum = np.where(new, np.maximum(l, lum * .35 - .3), lum); d = np.maximum(d, dd)
    base = S(208 - y + w * 2, 0, 14); al = S(d, -.5, 2.5) * base; v = .70 + .15 * S(lum, -.35, -.15) + .15 * S(lum, .3, .45); v -= .07 * S(y, 150, 210); out[(k // 2) * H:(k // 2 + 1) * H, (k % 2) * W:(k % 2 + 1) * W] = np.stack([v * 255] * 3 + [al * 255], -1)
Image.fromarray(out).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/nuages.webp'), quality=88, method=6, exact=True)
