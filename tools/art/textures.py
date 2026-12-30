"""Textures peintes à l'encre (répétables) et planche de découpes (feuilles, fleurs, effets)."""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates
N = 512; rng = np.random.default_rng(7); Y, X = np.meshgrid(np.arange(N) / N, np.arange(N) / N, indexing='ij')
def pn(f, s=0, o=4, fy=None):
    """bruit périodique 0..1"""
    out = np.zeros((N, N)); a = 1; t = 0; fy = fy or f
    for k in range(o):
        r = np.random.default_rng(s * 97 + k * 13 + 5); fx_, fy_ = f * 2 ** k, fy * 2 ** k; g = r.random((fy_, fx_)); u = X * fx_; v = Y * fy_; i = u.astype(int); j = v.astype(int); a0 = u - i; b0 = v - j; a0 = a0 * a0 * (3 - 2 * a0); b0 = b0 * b0 * (3 - 2 * b0)
        G = lambda jj, ii: g[jj % fy_, ii % fx_]; out += a * ((G(j, i) * (1 - a0) + G(j, i + 1) * a0) * (1 - b0) + (G(j + 1, i) * (1 - a0) + G(j + 1, i + 1) * a0) * b0); t += a; a *= .5
    return out / t
def voro(pts, sx=1, sy=1, wx=0, wy=0):
    """F1, F2, indice ; points périodiques"""
    P = np.concatenate([pts + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]) * [sx, sy]; q = np.stack([(X + wx).ravel() * sx, (Y + wy).ravel() * sy], 1); d, i = cKDTree(P).query(q, k=2); return d[:, 0].reshape(N, N), d[:, 1].reshape(N, N), (i[:, 0] % len(pts)).reshape(N, N), P[i[:, 0]].reshape(N, N, 2) / [sx, sy]
def strokes(n, l, w, amp, s, ang=0, dev=.4, base=None):
    """coups de pinceau"""
    im = Image.new('L', (N * 3, N * 3), 128); d = ImageDraw.Draw(im); r = np.random.default_rng(s)
    for _ in range(n):
        x, y = r.random(2) * N; a = ang + r.normal() * dev; L = l * (.5 + r.random()); c = int(128 + r.normal() * amp); W = max(1, int(w * (.5 + r.random())))
        for i in (0, 1, 2):
            for j in (0, 1, 2): d.line([(x + i * N - np.cos(a) * L / 2, y + j * N - np.sin(a) * L / 2), (x + i * N, y + j * N + r.normal() * 0), (x + i * N + np.cos(a) * L / 2, y + j * N + np.sin(a) * L / 2)], fill=c, width=W)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)).crop((N, N, 2 * N, 2 * N)), float) / 255
S = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def tint(v, warm=0, cool=0): return np.stack([v * (1 + warm), v, v * (1 + cool)], -1)
INK = np.array([.20, .15, .24])
def ink(c, m): return c * (1 - m[..., None]) + INK * .5 * m[..., None]
def stones(rows, per, jit, s, gap, asp=1.0, rnd=.5):
    r = np.random.default_rng(s); pts = np.array([[((c + .5 * (k % 2) + r.normal() * jit) / per) % 1, ((k + .5 + r.normal() * jit * .6) / rows) % 1] for k in range(rows) for c in range(per)]); wx = (pn(6, s) - .5) * .05; wy = (pn(6, s + 1) - .5) * .05
    f1, f2, id_, ctr = voro(pts, per / rows * asp, 1, wx, wy); e = f2 - f1; e += (pn(24, s + 2, 2) - .5) * .02; return e * rows, id_, ctr, pts, r
def layer_brush(): v = .5 + (strokes(900, 90, 14, 26, 1, .5, .5) - .5) * .8 + (strokes(1500, 40, 5, 22, 2, .6, .6) - .5) * .5 + (pn(3, 3) - .5) * .12; return tint(v, .02, -.02)
def layer_mur():
    e, id_, ctr, pts, r = stones(7, 6, .17, 11, .1, 1.25); t = r.normal(size=len(pts)) * .06; w = r.normal(size=len(pts)) * .05; v = .52 + t[id_] + (strokes(1400, 34, 7, 30, 12, .4, .7) - .5) * .42
    dy = (Y + (pn(6, 12) - .5) * .05 - ctr[..., 1]); dx = X - ctr[..., 0]; lit = np.clip(-(dy * 7 + dx * 3), -1, 1); v += lit * .07; v += .13 * S(e, .07, .16) * (1 - S(e, .16, .3)) * (lit > .15); c = np.stack([v * (1 + w[id_] + .03), v, v * (1 - w[id_])], -1); return ink(c * (.62 + .38 * S(e, .02, .17))[..., None], 1 - S(e, .03, .085 + .05 * pn(9, 31)))
def layer_pave():
    e, id_, ctr, pts, r = stones(8, 8, .16, 21, .1, 1.0); t = r.normal(size=len(pts)) * .06; w = r.normal(size=len(pts)) * .04; v = .54 + t[id_] + (strokes(1400, 26, 6, 26, 22, .2, 1.2) - .5) * .35 + .08 * S(e, .1, .5); c = np.stack([v * (1 + w[id_] + .03), v, v * (1 - w[id_] - .02)], -1); return ink(c * (.6 + .4 * S(e, .03, .24))[..., None], .85 * (1 - S(e, .05, .13)))
def layer_toit():
    R, C = 8, 8; j = (Y * R).astype(int) % R; fy = Y * R - np.floor(Y * R); u = X * C + .5 * (j % 2); i = np.floor(u).astype(int) % C; fx = u - np.floor(u); r = np.random.default_rng(31); T = r.normal(size=(R, C)) * .075; O = r.normal(size=(R, C)) * .05
    bas = 1 - .17 * (np.abs(fx - .5) * 2) ** 2.4 + O[j, i]; v = .53 + T[j, i] + (strokes(1600, 40, 5, 26, 32, 1.57, .18) - .5) * .5 - .12 * (1 - S(fy, 0, .4)); v += .12 * (S(fy, bas - .2, bas - .08) * (1 - S(fy, bas - .08, bas))); m = np.maximum(S(np.abs(fx - .5), .455, .49) * (fy < bas), np.maximum(S(fy, bas - .055, bas - .01), 0) * (1 - S(fy, bas + .03, bas + .1))); c = np.stack([v * (1 + O[j, i]), v, v * (1 - O[j, i] * .8)], -1); c = np.where((fy > bas)[..., None], c * .55, c); return ink(c, np.clip(m, 0, 1) * .9)
def layer_planche():
    C = 6; w = (pn(3, 41, 3) - .5) * .02; u = (X + w) * C; i = np.floor(u).astype(int) % C; fx = u - np.floor(u); r = np.random.default_rng(41); T = r.normal(size=C) * .07; g = pn(48, 42, 3, 3); v = .5 + T[i] + (g - .5) * .34 + (strokes(900, 110, 4, 26, 43, 1.57, .05) - .5) * .4; veine = S(np.abs(np.sin((g + X * .3) * 34)), .0, .14); v *= .88 + .12 * veine; v += .09 * S(fx, .05, .1) * (1 - S(fx, .1, .2)); m = 1 - S(np.minimum(fx, 1 - fx), .018, .05); cut = np.zeros((N, N))
    for k in range(C): y0 = r.random(); dd = np.abs((Y - y0 + .5) % 1 - .5); cut = np.maximum(cut, (i == k) * (1 - S(dd, .002, .006)))
    return ink(tint(v, .05, -.05), np.maximum(m, cut) * .9)
def layer_crepi():
    v = .56 + (strokes(900, 90, 18, 20, 51, .3, .8) - .5) * .42 + (strokes(1200, 30, 5, 18, 52, .3, 1) - .5) * .3 + (pn(4, 53) - .5) * .12; n = pn(5, 54, 5); cr = 1 - S(np.abs(n - .5), .002, .008); cr *= S(pn(3, 55, 2), .56, .66); return ink(tint(v, .015, -.015), cr * .5)
def layer_roche():
    r = np.random.default_rng(61); pts = r.random((46, 2)); wx = (pn(4, 62) - .5) * .16; wy = (pn(4, 63) - .5) * .1; f1, f2, id_, ctr = voro(pts, 1, 1.9, wx, wy); e = f2 - f1; t = r.normal(size=len(pts)) * .06; g = r.normal(size=(len(pts), 2)); v = .52 + t[id_] + (((X - ctr[..., 0]) * g[id_, 0] + (Y - ctr[..., 1]) * g[id_, 1])) * .8 + (strokes(1500, 60, 9, 32, 64, .25, .35) - .5) * .5 + (pn(5, 65) - .5) * .16
    cr = (1 - S(e, .004, .022)) * S(pn(5, 66, 3), .36, .6); n = pn(6, 67, 5, 4); c2 = (1 - S(np.abs(n - .5), .002, .009)) * S(pn(4, 68, 2), .55, .7); li = S(e, .02, .035) * (1 - S(e, .035, .06)) * .12; return ink(tint(v + li, .02, .0), np.maximum(cr, c2 * .8) * .85)
def layer_terre():
    v = .53 + (strokes(1500, 46, 9, 22, 71, .1, .7) - .5) * .5 + (pn(5, 72) - .5) * .12; c = tint(v, .03, -.04); r = np.random.default_rng(73); pts = r.random((260, 2)); f1, f2, id_, ctr = voro(pts, 1, 1); sz = (.006 + .015 * r.random(len(pts)) ** 2.5) * (r.random(len(pts)) < .75); q = f1 + (pn(24, 74, 2) - .5) * .008; s = sz[id_]; dedans = (q < s); T = r.normal(size=len(pts)) * .08; dy = Y - ctr[..., 1]; pc = tint(.6 + T[id_] - dy * 9, .02, .01); c = np.where(dedans[..., None], pc, c); bord = (np.abs(q - s) < .0028) * (s > .004) * (dy > -.004); om = (q < s + .008) * (~dedans) * (dy > 0) * .3 * (s > .004); return ink(c, np.clip(bord * .75 + om, 0, 1))
def layer_herbe(): v = .5 + (strokes(5200, 26, 4, 34, 81, 1.57, .35) - .5) * .85 + (pn(4, 82) - .5) * .18; return tint(v, .05, -.06)
def layer_ecorce():
    g = pn(14, 91, 4, 3); w = (pn(4, 92) - .5) * .12; rr = np.abs(np.sin((X + w) * np.pi * 9 + g * 3)); v = .4 + .22 * rr ** .6 + (strokes(1500, 80, 5, 26, 93, 1.57, .12) - .5) * .5; return ink(tint(v, .04, -.03), (1 - S(rr, .05, .22)) * .75 * S(pn(9, 94, 2), .3, .5))
def layer_neige(): v = .56 + (strokes(500, 150, 26, 16, 101, .12, .2) - .5) * .4 + .03 * np.sin((Y + (pn(3, 102) - .5) * .12) * 2 * np.pi * 9); return tint(v, -.01, .02)
def layer_feuilles():
    v = np.full((N, N), .3); r = np.random.default_rng(111); im = Image.new('L', (N * 3, N * 3), 70); d = ImageDraw.Draw(im)
    for k in range(1500):
        x, y = r.random(2) * N; a = r.random() * 6.28; L = 13 + 8 * r.random(); c = int(70 + 95 * k / 1500 + r.normal() * 14); p = [(np.cos(a) * L, np.sin(a) * L), (-np.sin(a) * L * .42, np.cos(a) * L * .42), (-np.cos(a) * L * .8, -np.sin(a) * L * .8), (np.sin(a) * L * .42, -np.cos(a) * L * .42)]
        for i in (0, 1, 2):
            for j in (0, 1, 2): q = [(x + i * N + u, y + j * N + w) for u, w in p]; d.polygon(q, fill=c, outline=36 if k % 3 == 0 else c - 12)
    v = np.asarray(im.crop((N, N, 2 * N, 2 * N)), float) / 255; return tint(v, .03, -.05)
LAYERS = [layer_brush, layer_mur, layer_pave, layer_toit, layer_planche, layer_crepi, layer_roche, layer_terre, layer_herbe, layer_ecorce, layer_neige, layer_feuilles]

# ---------- découpes ----------
Q = 256; SS = 4
def cell(): im = Image.new('RGBA', (Q * SS, Q * SS), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def fin(im, bl=.6): 
    a = np.asarray(im.resize((Q, Q), Image.LANCZOS)).astype(float); al = a[..., 3:]; rgb = a[..., :3]
    # étaler la couleur sous le transparent
    w = al / 255; b = np.stack([gaussian_filter(rgb[..., i] * w[..., 0], 9) for i in range(3)], -1) / np.maximum(gaussian_filter(w[..., 0], 9), 1e-3)[..., None]; rgb = np.where(al > 8, rgb, np.clip(b, 0, 255)); return np.concatenate([rgb, al], -1).astype(np.uint8)
def leaf(d, x, y, a, L, w, c, o=(40, 40, 48, 255), nerv=True):
    p = []; 
    for t in np.linspace(0, 1, 9): p.append((t, np.sin(t * np.pi) ** .8 * w))
    for t in np.linspace(1, 0, 9): p.append((t, -np.sin(t * np.pi) ** .8 * w))
    q = [((x + np.cos(a) * t * L - np.sin(a) * s * L) * SS, (y + np.sin(a) * t * L + np.cos(a) * s * L) * SS) for t, s in p]; d.polygon(q, fill=c); 
    if o: d.line(q + [q[0]], fill=o, width=int(1.3 * SS))
    if nerv: d.line([(x * SS, y * SS), ((x + np.cos(a) * L * .8) * SS, (y + np.sin(a) * L * .8) * SS)], fill=tuple(int(v * .78) for v in c[:3]) + (255,), width=int(.9 * SS))
G = lambda v, r=1, b=1: (int(np.clip(v * r, 0, 255)), int(np.clip(v, 0, 255)), int(np.clip(v * b, 0, 255)), 255)
def c_feuillage(s, n=95, L=46, w=.26):
    im, d = cell(); r = np.random.default_rng(s); L_ = []
    for k in range(n): a = r.random() * 6.28; q = 92 * np.sqrt(r.random()); L_.append((q, a))
    for q, a in sorted(L_, reverse=True):
        x, y = 128 + np.cos(a) * q * .82, 128 + np.sin(a) * q * .82; v = 150 + 80 * (1 - y / 256) + r.normal() * 14; leaf(d, x, y, a + r.normal() * .7, L * (.65 + .5 * r.random()) * (.7 if q > 80 else .95), w, G(v), o=(70, 72, 82, 255))
    return fin(im)
def c_sapin(s):
    im, d = cell(); r = np.random.default_rng(s)
    for k in range(170):
        t = r.random(); x = 128 + r.normal() * 3; y = 236 - t * 205; sd = 1 if k % 2 else -1; L = (1 - t) * 92 + 18; a = -np.pi / 2 + sd * (1.15 - .35 * t) + r.normal() * .13; v = 135 + 80 * t + r.normal() * 14; leaf(d, x, y, a, L * (.55 + .5 * r.random()), .075, G(v), o=(66, 70, 80, 255) if k % 2 else None, nerv=False)
    return fin(im)
def c_fougere(s):
    im, d = cell(); r = np.random.default_rng(s)
    for k in range(9):
        a = -np.pi / 2 + (k - 4) * .28; px, py = 128, 250
        for i in range(17):
            t = i / 17; aa = a + (k - 4) * .06 * i * .55; nx, ny = px + np.cos(aa) * 9.6, py + np.sin(aa) * 13; d.line([(px * SS, py * SS), (nx * SS, ny * SS)], fill=G(110), width=3 * SS)
            for sd in (1, -1): leaf(d, nx, ny, aa + sd * 1.15, 24 * np.sin(np.pi * (t * .85 + .12)), .2, G(150 + 65 * t + r.normal() * 10), o=(66, 70, 80, 255), nerv=False)
            px, py = nx, ny
    return fin(im)
def fleur(d, x, y, R, n, c, coeur, w=.24):
    for i in range(n): leaf(d, x, y, i * 6.283 / n + .3, R, w, c, o=tuple(int(v * .62) for v in c[:3]) + (255,), nerv=False)
    d.ellipse([(x - R * .27) * SS, (y - R * .27) * SS, (x + R * .27) * SS, (y + R * .27) * SS], fill=coeur, outline=(90, 60, 40, 255), width=SS)
def tige(d, x, y, x0, h=250): d.line([(x0 * SS, h * SS), ((x + x0) / 2 * SS + 8, (y + h) / 2 * SS), (x * SS, y * SS)], fill=(92, 140, 62, 255), width=4 * SS); leaf(d, (x + x0) / 2, (y + h) / 2 + 20, -.9 if x > 128 else -2.2, 44, .16, (104, 158, 70, 255), o=(50, 80, 40, 255), nerv=False)
def c_marguerite():
    im, d = cell(); P = [(70, 96, 100), (178, 74, 150), (128, 150, 126)]; [tige(d, x, y, x0) for x, y, x0 in P]; [fleur(d, x, y, 44, 10, (250, 248, 240, 255), (250, 196, 60, 255), .17) for x, y, _ in P]; return fin(im)
def c_lupin():
    im, d = cell(); r = np.random.default_rng(4)
    for x0, x, top in ((104, 78, 60), (150, 172, 22), (128, 126, 92)):
        tige(d, x, top + 20, x0)
        for i in range(26): t = i / 26; y = top + 118 * (1 - t); w = 20 * (1 - t) ** .7 + 4; xx = x + (x0 - x) * (1 - t) * .45; [d.ellipse([(xx + q * w - 8 + 3 * t) * SS, (y - 7) * SS, (xx + q * w + 8 - 3 * t) * SS, (y + 7) * SS], fill=(int(215 + 25 * t + r.normal() * 9), int(200 + 40 * t), int(238), 255), outline=(120, 100, 160, 255), width=SS) for q in (-1, .1, 1)]
    return fin(im)
def c_coquelicot():
    im, d = cell(); P = [(76, 84, 108), (174, 108, 146)]; [tige(d, x, y, x0) for x, y, x0 in P]; [fleur(d, x, y, 50, 5, (252, 246, 240, 255), (60, 40, 50, 255), .42) for x, y, _ in P]; return fin(im)
def blob(s, n=9, R=60, amp=.18):
    """nuage à bandes, contour irrégulier"""
    r = np.random.default_rng(s); y, x = np.meshgrid(np.arange(Q) - 127.5, np.arange(Q) - 127.5, indexing='ij'); d = np.full((Q, Q), 1e9)
    for i in range(n): a = i * 6.283 / n + r.normal() * .2; q = R * (.62 + .2 * r.random()) if i else 0; rr = R * (.55 + .3 * r.random()); d = np.minimum(d, np.hypot(x - np.cos(a) * q, y - np.sin(a) * q) - rr)
    return d, x, y
def c_bouffee(s):
    d, x, y = blob(s); al = S(-d, -1, 2.5); l = (-(x * .55 + y * .85)) / 80 + np.clip(-d / 60, 0, 1) * .55; v = np.where(l > .62, 255, np.where(l > .22, 222, np.where(l > -.12, 176, 128))); v = np.where(d > -5, 84, v); return np.stack([v, v, v, al * 255], -1).astype(np.uint8)
def c_flamme(s):
    d, x, y = blob(s, 11, 58); w = gaussian_filter(np.random.default_rng(s).random((Q, Q)), 12); w = (w - w.mean()) / w.std() * 7; d = d + w; al = S(-d, -1, 2.5); v = np.where(-d > 44, 255, np.where(-d > 24, 200, np.where(-d > 7, 140, 78))); return np.stack([v, v, v, al * 255], -1).astype(np.uint8)
def c_halo(p=2.2): y, x = np.meshgrid((np.arange(Q) - 127.5) / 127.5, (np.arange(Q) - 127.5) / 127.5, indexing='ij'); a = np.clip(1 - np.hypot(x, y), 0, 1) ** p; return np.stack([a * 0 + 255] * 3 + [a * 255], -1).astype(np.uint8)
def c_etoile(): y, x = np.meshgrid((np.arange(Q) - 127.5) / 127.5, (np.arange(Q) - 127.5) / 127.5, indexing='ij'); r = np.hypot(x, y); a = np.clip((.02 / (np.abs(x) * np.abs(y) * 14 + .012) * .7) * (1 - r) ** 2 + np.clip(1 - r * 3.4, 0, 1) ** 1.5 * 1.2, 0, 1); return np.stack([a * 0 + 255] * 3 + [a * 255], -1).astype(np.uint8)
def c_eclat():
    im, d = cell(); p = [(128, 12), (166, 110), (146, 244), (112, 236), (88, 122)]; d.polygon([(a * SS, b * SS) for a, b in p], fill=(205, 205, 205, 255)); d.polygon([(a * SS, b * SS) for a, b in [(128, 12), (166, 110), (146, 244), (126, 130)]], fill=(150, 150, 150, 255)); d.polygon([(a * SS, b * SS) for a, b in [(128, 12), (126, 130), (88, 122)]], fill=(255, 255, 255, 255)); d.line([(a * SS, b * SS) for a, b in p + [p[0]]], fill=(60, 56, 72, 255), width=4 * SS); return fin(im)
def c_rune():
    im, d = cell(); W = (255, 255, 255, 255); c = 128
    for R, w in ((122, 4), (108, 2), (74, 3)): d.ellipse([(c - R) * SS, (c - R) * SS, (c + R) * SS, (c + R) * SS], outline=W, width=w * SS)
    for i in range(12):
        a = i * np.pi / 6; r = np.random.default_rng(i); px, py = c + np.cos(a) * 91, c + np.sin(a) * 91; pts = [(-8, -9), (0, -11), (8, -9), (-8, 0), (0, 0), (8, 0), (-8, 9), (0, 11), (8, 9)]; k = r.choice(9, 4, replace=False); q = [((px + pts[j][0] * np.cos(a + 1.57) - pts[j][1] * np.sin(a + 1.57)) * SS, (py + pts[j][0] * np.sin(a + 1.57) + pts[j][1] * np.cos(a + 1.57)) * SS) for j in k]; d.line(q, fill=W, width=3 * SS, joint='curve')
    for o in (0, np.pi / 3): d.polygon([((c + np.cos(o - np.pi / 2 + i * 2.0944) * 72) * SS, (c + np.sin(o - np.pi / 2 + i * 2.0944) * 72) * SS) for i in range(3)], outline=W, width=3 * SS)
    d.ellipse([(c - 22) * SS, (c - 22) * SS, (c + 22) * SS, (c + 22) * SS], outline=W, width=3 * SS); return fin(im)
def c_fissure():
    im, d = cell(); r = np.random.default_rng(9)
    def br(x, y, a, L, w):
        for i in range(int(L)): a += r.normal() * .34; nx, ny = x + np.cos(a) * 11, y + np.sin(a) * 11; d.line([(x * SS, y * SS), (nx * SS, ny * SS)], fill=(255, 255, 255, 255), width=max(1, int(w * SS * (1 - i / L) + SS * .6))); x, y = nx, ny; (r.random() < .2 and L > 4) and br(x, y, a + r.choice([-1, 1]) * .8, L * .45, w * .55)
    for i in range(9): br(128, 128, i * .698 + r.normal() * .15, 9 + r.integers(0, 3), 7)
    return fin(im)
def c_touffe():
    im, d = cell(); r = np.random.default_rng(3)
    for k in range(26): x = 128 + r.normal() * 36; a = -np.pi / 2 + (x - 128) / 120 + r.normal() * .12; leaf(d, x, 252, a, 130 + 100 * r.random(), .045, G(140 + 80 * r.random()), o=(70, 76, 80, 255) if k % 3 == 0 else None, nerv=False)
    return fin(im)
CELLS = [lambda: c_feuillage(1), lambda: c_feuillage(2, 120, 38, .3), lambda: c_sapin(3), lambda: c_fougere(5), c_marguerite, c_lupin, c_coquelicot, c_touffe, lambda: c_bouffee(1), lambda: c_bouffee(6), lambda: c_flamme(2), lambda: c_halo(), c_etoile, c_eclat, c_rune, c_fissure]
def icone(n): pass
if __name__ == '__main__':
    out = sys.argv[1]; A = [np.clip(f(), 0, 1) for f in LAYERS]
    A = [a * (.5 / a.mean()) for a in A]; strip = np.concatenate(A, 0); Image.fromarray((np.clip(strip, 0, 1) * 255).astype(np.uint8)).save(out + '/matieres.webp', quality=86, method=6)
    B = np.zeros((Q * 4, Q * 4, 4), np.uint8)
    for i, f in enumerate(CELLS): B[(i // 4) * Q:(i // 4 + 1) * Q, (i % 4) * Q:(i % 4 + 1) * Q] = f()
    Image.fromarray(B).save(out + '/decoupes.webp', quality=88, method=6, exact=True, alpha_quality=90)
    if len(sys.argv) > 2:
        P = np.zeros((N * 3 // 1, N * 6, 3)); 
        for i, a in enumerate(A): P[(i // 6) * N:(i // 6 + 1) * N, (i % 6) * N:(i % 6 + 1) * N] = np.clip(a, 0, 1)
        bg = np.array([.45, .55, .5]); al = B[..., 3:] / 255; Z = B[..., :3] / 255 * al + bg * (1 - al); Z = np.asarray(Image.fromarray((Z * 255).astype(np.uint8)).resize((N, N))) / 255.; P[2 * N:, :N] = Z; Image.fromarray((P * 255).astype(np.uint8)).resize((N * 3, N * 3 // 2)).save(sys.argv[2])
