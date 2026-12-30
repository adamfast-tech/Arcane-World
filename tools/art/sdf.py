"""Sculpture par champs de distance : formes simples fondues entre elles, puis maillage, couleurs, os et occlusion.
Repère : Y vers le haut, le personnage regarde +Z, sa gauche est +X. Unité : le mètre."""
import numpy as np, json, struct
from skimage.measure import marching_cubes
import fast_simplification

def V(*a): return np.array(a, dtype=np.float64)
def hexc(h):
    if isinstance(h, (tuple, list, np.ndarray)): return np.array(h, float)
    h = h.lstrip('#'); h = h if len(h) == 6 else ''.join(x * 2 for x in h); return np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)])

# ---------- bruit ----------
def _h(i, j, k, s):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def noise(p, s=0):
    p = np.asarray(p); i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                r = r + w * _h(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, s)
    return r * 2 - 1
def fbm(p, o=3, s=0):
    r = 0; a = .5
    for i in range(o): r = r + a * noise(p * 2 ** i, s + i); a *= .5
    return r

def rot(rx=0, ry=0, rz=0):
    rx, ry, rz = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
    Y = np.array([[np.cos(ry), 0, np.sin(ry)], [0, 1, 0], [-np.sin(ry), 0, np.cos(ry)]])
    Z = np.array([[np.cos(rz), -np.sin(rz), 0], [np.sin(rz), np.cos(rz), 0], [0, 0, 1]])
    return Y @ X @ Z

# ---------- formes ----------
class F:
    """Une forme : distance, boîte, couleur, os."""
    def __init__(s, f, lo, hi): s.f, s.lo, s.hi = f, np.array(lo, float), np.array(hi, float); s.c = None; s.b = None; s.k = None; s.sub = False; s.g = 0
    def col(s, c, g=0): s.c = c if callable(c) else hexc(c); s.g = g; return s
    def bone(s, b): s.b = b; return s
    def blend(s, k): s.k = k; return s
    def cut(s): s.sub = True; return s
    def disp(s, fn, m=.03):
        f = s.f; s.f = lambda p: f(p) + fn(p); s.lo -= m; s.hi += m; return s

def ell(c, r, R=None):
    c = V(*c); r = V(*(r if np.ndim(r) else (r, r, r))); Q = np.eye(3) if R is None else rot(*R)
    def f(p):
        q = (p - c) @ Q; k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
    e = np.abs(Q) @ r; return F(f, c - e, c + e)
def cap(a, b, ra, rb=None):
    a, b = V(*a), V(*b); rb = ra if rb is None else rb; ab = b - a; L = max(ab @ ab, 1e-9)
    def f(p):
        t = np.clip(((p - a) @ ab) / L, 0, 1); return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
    m = max(ra, rb); return F(f, np.minimum(a, b) - m, np.maximum(a, b) + m)
def flat(a, b, ra, rb, sx=1, sz=.6, R=(0, 0, 0)):
    """Capsule aplatie."""
    a, b = V(*a), V(*b); mid = (a + b) / 2; Q = rot(*R); S = V(sx, 1, sz)
    A, B = ((a - mid) @ Q) / S, ((b - mid) @ Q) / S; g = cap(A, B, ra, rb); m = max(ra, rb) * max(sx, 1, sz)
    return F(lambda p: g.f(((p - mid) @ Q) / S) * min(sx, 1, sz), np.minimum(a, b) - m, np.maximum(a, b) + m)
def box(c, h, r=.02, R=None):
    c = V(*c); h = V(*h); Q = np.eye(3) if R is None else rot(*R)
    def f(p):
        q = np.abs((p - c) @ Q) - h + r; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - r
    e = np.abs(Q) @ h; return F(f, c - e, c + e)
def cyl(c, r, h, rr=.01, R=None, r2=None):
    """Cylindre (rayon r en bas, r2 en haut), demi-hauteur h."""
    c = V(*c); r2 = r if r2 is None else r2; Q = np.eye(3) if R is None else rot(*R)
    def f(p):
        q = (p - c) @ Q; t = np.clip((q[:, 1] + h) / (2 * h), 0, 1); d = np.hypot(q[:, 0], q[:, 2]) - (r + (r2 - r) * t) + rr; e = np.abs(q[:, 1]) - h + rr
        return np.minimum(np.maximum(d, e), 0) + np.hypot(np.maximum(d, 0), np.maximum(e, 0)) - rr
    m = max(r, r2); e = np.abs(Q) @ V(m, h, m); return F(f, c - e, c + e)
def tor(c, R0, r, R=None, s=(1, 1, 1)):
    c = V(*c); Q = np.eye(3) if R is None else rot(*R); s = V(*s)
    def f(p):
        q = ((p - c) @ Q) / s; return np.hypot(np.hypot(q[:, 0], q[:, 2]) - R0, q[:, 1]) - r
    e = np.abs(Q) @ (V(R0 + r, r, R0 + r) * s); return F(f, c - e, c + e)
def path(pts, rs):
    """Tube le long de points, rayon variable."""
    pts = [V(*p) for p in pts]; rs = list(rs) if np.ndim(rs) else [rs] * len(pts)
    cs = [cap(pts[i], pts[i + 1], rs[i], rs[i + 1]) for i in range(len(pts) - 1)]
    return F(lambda p: np.min([c.f(p) for c in cs], axis=0), np.min([c.lo for c in cs], 0), np.max([c.hi for c in cs], 0))
def blade(a, b, w, t, tip=.18, n=(0, 0, 1), curve=0):
    """Lame de a (garde) vers b (pointe) : largeur w, épaisseur t, face n."""
    a, b, n = V(*a), V(*b), V(*n); L = np.linalg.norm(b - a); u = (b - a) / L; n = n - (n @ u) * u; n /= np.linalg.norm(n); s = np.cross(u, n)
    def f(p):
        q = p - a; y = q @ u; x = q @ s - curve * (np.clip(y / L, 0, 1) ** 2); z = np.abs(q @ n)
        ww = w * np.clip((L - y) / tip, 0, 1) ** .6 * (1 + .12 * np.cos(np.clip(y / L, 0, 1) * 5)); d = np.abs(x) - ww
        e = z * w / t + np.abs(x) - ww; return np.maximum(np.maximum(d, e * t / np.hypot(w, t)), np.maximum(-y, y - L))
    m = w * 1.3 + abs(curve); return F(f, np.minimum(a, b) - m, np.maximum(a, b) + m)

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25

class Part:
    """Coque fermée : formes fondues (k), maille h, triangles visés."""
    def __init__(s, *fs, k=.03, h=.014, tris=800, disp=None, shell=None): s.fs, s.k, s.h, s.tris, s.disp, s.shell = list(fs), k, h, tris, disp, shell
    def dist(s, p):
        d = None
        for f in s.fs:
            e = f.f(p)
            if f.sub: d = -smin(-d, e, s.k if f.k is None else f.k)
            else: d = e if d is None else smin(d, e, s.k if f.k is None else f.k)
        if s.disp is not None: d = d + s.disp(p)
        return d
    def mesh(s):
        a = [f for f in s.fs if not f.sub]; lo = np.min([f.lo for f in a], 0) - s.h * 3 - .02; hi = np.max([f.hi for f in a], 0) + s.h * 3 + .02
        n = np.ceil((hi - lo) / s.h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * s.h for i in range(3)]
        G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); D = np.concatenate([s.dist(g) for g in np.array_split(G, max(1, len(G) // 400000))]).reshape(n)
        v, t, _, _ = marching_cubes(D, 0); v = v * s.h + lo; t = t[:, ::-1]
        if len(t) > s.tris: v, t = fast_simplification.simplify(v.astype(np.float32), t.astype(np.int64), target_reduction=1 - s.tris / len(t), agg=4); v = v.astype(float)
        nn = s.grad(v)
        fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        if (fn * nn[t[:, 0]]).sum() < 0: t = t[:, ::-1]
        return v, t, nn
    def grad(s, v, e=.006):
        g = np.stack([s.dist(v + V(*(e if i == j else 0 for j in range(3)))) - s.dist(v - V(*(e if i == j else 0 for j in range(3)))) for i in range(3)], 1)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    def shade(s, v, bones):
        a = [f for f in s.fs if not f.sub]; D = np.stack([f.f(v) for f in a], 1)
        w = np.exp(-np.maximum(D - D.min(1, keepdims=True), 0) / max(s.h * .35, .003)); w /= w.sum(1, keepdims=True)
        C = np.zeros((len(v), 3)); g = np.zeros(len(v))
        for i, f in enumerate(a):
            c = f.c if not callable(f.c) else f.c(v); C += w[:, i:i+1] * c; g += w[:, i] * f.g
        W = np.zeros((len(v), len(bones)))
        wb = np.exp(-np.maximum(D - D.min(1, keepdims=True), 0) / .028); wb /= wb.sum(1, keepdims=True)
        for i, f in enumerate(a):
            b = f.b or bones[0]
            if callable(b):
                for nme, ww in b(v).items(): W[:, bones.index(nme)] += wb[:, i] * ww
            elif isinstance(b, dict):
                for nme, ww in b.items(): W[:, bones.index(nme)] += wb[:, i] * ww
            else: W[:, bones.index(b)] += wb[:, i]
        return C, g, W

class Sheet:
    """Tissu ouvert (cape) : fonction (u,v)->point, couleur, os."""
    def __init__(s, fn, nu, nv, col, bone, th=.012): s.fn, s.nu, s.nv, s.c, s.b, s.th = fn, nu, nv, col, bone, th
    def mesh(s):
        U, W = np.meshgrid(np.linspace(0, 1, s.nu), np.linspace(0, 1, s.nv), indexing='ij'); s.u, s.w = U.ravel(), W.ravel()
        P = s.fn(s.u, s.w); g = P.reshape(s.nu, s.nv, 3); du = np.gradient(g, axis=0); dw = np.gradient(g, axis=1); n = np.cross(du, dw).reshape(-1, 3); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        t = []
        for i in range(s.nu - 1):
            for j in range(s.nv - 1):
                a = i * s.nv + j; b = a + s.nv; t += [[a, b, a + 1], [b, b + 1, a + 1]]
        t = np.array(t); N = len(P)
        fn_ = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])
        if (fn_ * n[t[:, 0]]).sum() < 0: t = t[:, ::-1]
        v = np.concatenate([P + n * s.th / 2, P - n * s.th / 2]); nn = np.concatenate([n, -n]); tt = np.concatenate([t, t[:, ::-1] + N])
        s.u = np.tile(s.u, 2); s.w = np.tile(s.w, 2); s.side = np.repeat([1, 0], N); return v, tt, nn
    def shade(s, v, bones):
        C = s.c(s.u, s.w, s.side, v); g = np.zeros(len(v)); W = np.zeros((len(v), len(bones)))
        for nme, ww in s.b(s.u, s.w, v).items(): W[:, bones.index(nme)] += ww
        return C, g, W

def build(name, bones, parts, ao=1.0, ink=.55, sc=1.0, aoR=(.02, .05, .11, .2)):
    """bones : [(nom, parent, (x,y,z))]"""
    names = [b[0] for b in bones]; VV, TT, NN, CC, GG, WW = [], [], [], [], [], []; off = 0
    solids = [p for p in parts if isinstance(p, Part)]
    for p in parts:
        v, t, n = p.mesh(); c, g, w = p.shade(v, names); VV.append(v); TT.append(t + off); NN.append(n); CC.append(c); GG.append(g); WW.append(w); off += len(v)
    v, t, n, c, g, w = [np.concatenate(x) for x in (VV, TT, NN, CC, GG, WW)]
    occ = np.zeros(len(v)); tw = 0
    for d, wt in zip(aoR, (1.0, .9, .7, .5)):
        q = v + n * d; D = np.full(len(v), 9.0)
        for p in solids:
            fs = [f for f in p.fs if not f.sub]; lo = np.min([f.lo for f in fs], 0) - d; hi = np.max([f.hi for f in fs], 0) + d; m = np.all((q > lo) & (q < hi), 1)
            if m.any(): D[m] = np.minimum(D[m], p.dist(q[m]))
        occ += wt * np.clip((d - D) / d, 0, 1); tw += wt
    A = np.clip(1 - ao * 1.25 * occ / tw, 0, 1); A = np.where(g > .4, 1, A)
    # encre : les creux virent au sombre
    k = np.clip((.42 - A) / .3, 0, 1)[:, None] * ink; c = c * (1 - k) + c * V(.22, .16, .3) * k
    # quatre os par point
    idx = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, idx, 1)
    if idx.shape[1] < 4: idx = np.pad(idx, ((0, 0), (0, 4 - idx.shape[1]))); ww = np.pad(ww, ((0, 0), (0, 4 - ww.shape[1])))
    ww = np.where(ww < .04, 0, ww); ww /= np.maximum(ww.sum(1, keepdims=True), 1e-9)
    print(f'{name:14s} {len(v):6d} pts {len(t):6d} tri  h={v[:,1].max():.2f}')
    return dict(name=name, bones=bones, v=v * sc, t=t, n=n, c=c, g=g, a=A, idx=idx, w=ww)

def pack(models, out):
    head = []; blob = bytearray()
    def put(a):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(a.tobytes()); return o
    for m in models:
        s = float(np.abs(m['v']).max()) / 32767; e = dict(nom=m['name'], n=len(m['v']), ni=int(m['t'].size), s=s, os=[[b[0], ([x[0] for x in m['bones']].index(b[1]) if b[1] else -1), *map(lambda q: round(float(q), 4), b[2])] for b in m['bones']])
        pos = np.zeros((len(m['v']), 4), np.int16); pos[:, :3] = np.round(m['v'] / s); e['p'] = put(pos)
        nn = np.zeros((len(m['v']), 4), np.int8); nn[:, :3] = np.round(m['n'] * 127); nn[:, 3] = np.round(m['a'] * 127); e['nn'] = put(nn)
        cc = np.zeros((len(m['v']), 4), np.uint8); cc[:, :3] = np.round(np.clip(m['c'], 0, 1) * 255); cc[:, 3] = np.round(np.clip(m['g'], 0, 1) * 255); e['c'] = put(cc)
        W = np.round(m['w'] * 255).astype(int); W[:, 0] += 255 - W.sum(1); e['b'] = put(m['idx'].astype(np.uint8)); e['w'] = put(W.astype(np.uint8)); e['i'] = put(m['t'].astype(np.uint16) if len(m['v']) < 65536 else m['t'].astype(np.uint32))
        lo, hi = m['v'].min(0), m['v'].max(0); e['boite'] = [round(float(x), 3) for x in (*lo, *hi)]; head.append(e)
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    open(out, 'wb').write(struct.pack('<II', 0x31575241, len(h)) + h + bytes(blob)); print(out, round((len(h) + len(blob)) / 1e6, 2), 'Mo')

# ---------- aperçu hors jeu ----------
def preview(models, out, W=360, H=460, views=(0, 140, 35), zoom=None):
    from PIL import Image
    rows = []
    for m in models:
        ims = []
        for yaw in views:
            R = rot(0, yaw, 0).T; v = m['v'] @ R.T; n = m['n'] @ R.T; hh = m['v'][:, 1].max(); lo0 = min(m['v'][:, 1].min(), 0); s = (H - 30) / (hh - lo0) if zoom is None else zoom
            s = min(s, (W - 10) / (2 * np.abs(m['v'][:, [0, 2]]).max() + .01)); x = W / 2 + v[:, 0] * s; y = H - 15 - (v[:, 1] - lo0) * s; z = v[:, 2]
            L = V(-.45, .65, .62); L /= np.linalg.norm(L); d = n @ L; k = np.clip((d + .05) / .25, 0, 1); k2 = np.clip((d - .6) / .15, 0, 1)
            col = m['c'] * (V(.52, .47, .72) * (1 - k)[:, None] + V(1, .97, .9) * k[:, None]) * (.45 + .55 * m['a'])[:, None] + m['c'] * k2[:, None] * .12; col = np.where(m['g'][:, None] > .4, m['c'] * 1.2, col)
            img = np.ones((H, W, 3)) * V(.45, .55, .6); zb = np.full((H, W), -9.0); T = m['t']; X, Y, Z = x[T], y[T], z[T]
            ar = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0])
            for q in np.nonzero(ar < 0)[0]:
                x0, x1 = int(max(X[q].min(), 0)), int(min(X[q].max() + 1, W - 1)); y0, y1 = int(max(Y[q].min(), 0)), int(min(Y[q].max() + 1, H - 1))
                if x1 < x0 or y1 < y0: continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); a = ar[q]
                b1 = ((gx - X[q, 0]) * (Y[q, 2] - Y[q, 0]) - (X[q, 2] - X[q, 0]) * (gy - Y[q, 0])) / a; b2 = ((X[q, 1] - X[q, 0]) * (gy - Y[q, 0]) - (gx - X[q, 0]) * (Y[q, 1] - Y[q, 0])) / a; b0 = 1 - b1 - b2
                ok = (b0 >= -.01) & (b1 >= -.01) & (b2 >= -.01); zz = b0 * Z[q, 0] + b1 * Z[q, 1] + b2 * Z[q, 2]; zs = zb[y0:y1 + 1, x0:x1 + 1]; ok &= zz > zs
                if ok.any():
                    zs[ok] = zz[ok]; cc = b0[..., None] * col[T[q, 0]] + b1[..., None] * col[T[q, 1]] + b2[..., None] * col[T[q, 2]]; img[y0:y1 + 1, x0:x1 + 1][ok] = cc[ok]
            # contour
            e = np.zeros((H, W), bool); dz = .05 * hh
            for ax in (0, 1):
                for sh in (1, -1): e |= (np.roll(zb, sh, ax) - zb) > dz
            img[e] *= .15; ims.append(img)
        rows.append(np.concatenate(ims, 1))
    w = max(r.shape[1] for r in rows); rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]
    Image.fromarray((np.clip(np.concatenate(rows, 0), 0, 1) * 255).astype(np.uint8)).save(out)
