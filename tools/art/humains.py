"""Héros et habitants : même squelette, tenues différentes."""
from sdf import *

def squelette(s=1.0, larg=1.0, ht=None):
    y = (lambda v: v * s)
    B = [('hips', None, (0, y(.98), 0)), ('spine', 'hips', (0, y(1.10), 0)), ('chest', 'spine', (0, y(1.27), -.01)), ('neck', 'chest', (0, y(1.50), -.01)), ('head', 'neck', (0, y(1.58), 0)),
         ('armL', 'chest', (.20 * larg, y(1.44), -.01)), ('foreL', 'armL', (.30 * larg, y(1.17), -.02)), ('handL', 'foreL', (.36 * larg, y(.92), .03)),
         ('armR', 'chest', (-.20 * larg, y(1.44), -.01)), ('foreR', 'armR', (-.30 * larg, y(1.17), -.02)), ('handR', 'foreR', (-.36 * larg, y(.92), .03)),
         ('thighL', 'hips', (.10 * larg, y(.94), 0)), ('shinL', 'thighL', (.115 * larg, y(.53), .012)), ('footL', 'shinL', (.12 * larg, y(.10), -.02)),
         ('thighR', 'hips', (-.10 * larg, y(.94), 0)), ('shinR', 'thighR', (-.115 * larg, y(.53), .012)), ('footR', 'shinR', (-.12 * larg, y(.10), -.02)),
         ('armeR', 'handR', (-.37 * larg, y(.86), .045)), ('armeL', 'handL', (.37 * larg, y(.86), .045)), ('tab0', 'hips', (0, y(.95), .10)), ('tab1', 'tab0', (0, y(.70), .13))]
    for j, x in enumerate((-.17, 0, .17)):
        for i in range(4): B.append((f'c{j}{i}', 'chest' if i == 0 else f'c{j}{i-1}', (x * larg * (1 + .12 * i), y(1.45) - y(.32) * i, -.14 - .03 * i)))
    return B

class Corps:
    """Raccourcis : positions des articulations et pièces de base."""
    def __init__(s, B): s.B = B; s.P = {b[0]: V(*b[2]) for b in B}
    def __getitem__(s, k): return s.P[k]
    def both(s, fn): return [fn('L', 1), fn('R', -1)]

def jambes(c, col, bottes, semelle='#2a1d22', gros=1.0, revers=None, tris=1500):
    out = []
    for S, sg in (('L', 1), ('R', -1)):
        h, k, a = c['thigh' + S], c['shin' + S], c['foot' + S]
        out.append(Part(cap(h, k, .092 * gros, .066 * gros).col(col).bone('thigh' + S), cap(k, a + V(0, .12, .005), .064 * gros, .056 * gros).col(col).bone('shin' + S), k=.03, h=.013, tris=tris // 4,
                        disp=lambda p: .005 * np.sin(p[:, 1] * 95 + 3 * np.sin(p[:, 0] * 40 + p[:, 2] * 30))))
        top = a + (k - a) * .62
        out.append(Part(cap(a + V(0, .02, 0), top, .058 * gros, .074 * gros).col(bottes).bone('shin' + S), ell(a + V(.004 * sg, -.035, .06), (.06 * gros, .052, .125)).col(bottes).bone('foot' + S),
                        ell(a + V(0, -.02, -.01), (.058 * gros, .07, .07)).col(bottes).bone('foot' + S), box(a + V(.004 * sg, -.088, .045), (.058 * gros, .014, .135), .012).col(semelle).bone('foot' + S).blend(.006),
                        tor(top, .066 * gros, .019).col(revers or hexc(bottes) * 1.35).bone('shin' + S).blend(.008), tor(a + V(0, .035, .005), .06 * gros, .011, (12, 0, 0)).col(semelle).bone('shin' + S).blend(.004),
                        k=.045, h=.0125, tris=tris // 4))
    return out

def bras(c, manche, avant, gant, gros=1.0, tris=1300, nu=None):
    out = []
    for S, sg in (('L', 1), ('R', -1)):
        a, f, h = c['arm' + S], c['fore' + S], c['hand' + S]; d = (h - f) / np.linalg.norm(h - f)
        out.append(Part(ell(a, .074 * gros).col(manche).bone({'arm' + S: .7, 'chest': .3}), cap(a, f, .068 * gros, .056 * gros).col(manche).bone('arm' + S), cap(f, f + d * .07, .056 * gros, .055 * gros).col(manche).bone('fore' + S), k=.03, h=.0125, tris=tris // 4,
                        disp=lambda p: .005 * np.sin(p[:, 1] * 80 + 4 * np.sin(p[:, 2] * 30))))
        out.append(Part(cap(f + d * .05, h - d * .01, .053 * gros, .04 * gros).col(avant).bone('fore' + S), tor(f + d * .06, .05 * gros, .013, (0, 0, 14 * sg)).col(hexc(avant) * 1.5).bone('fore' + S).blend(.006), tor(h - d * .02, .037 * gros, .012, (0, 0, 14 * sg)).col(hexc(avant) * 1.5).bone('fore' + S).blend(.006), k=.02, h=.011, tris=tris // 5))
        # poing fermé autour d'une poignée orientée vers l'avant
        g = h + d * .055 + V(0, 0, .012); fs = [ell(g + V(.012 * sg, .005, -.004), (.032 * gros, .047 * gros, .046 * gros)).col(gant)]
        for i in range(4): z = -.032 + i * .021; fs.append(path([g + V(.03 * sg, -.028, z), g + V(.004 * sg, -.05, z + .002), g + V(-.026 * sg, -.032, z + .003), g + V(-.024 * sg, -.006, z)], [.0135 * gros, .0135 * gros, .013 * gros, .012 * gros]).col(gant).blend(.006))
        fs.append(path([g + V(.0, .02, .04), g + V(-.026 * sg, .004, .044), g + V(-.03 * sg, -.02, .03)], [.016 * gros, .0145 * gros, .013 * gros]).col(gant).blend(.01))
        out.append(Part(*[x.bone('hand' + S) for x in fs], k=.014, h=.008, tris=tris // 4))
    return out

def tete(c, peau, yeux='#6a3fb8', cheveux=None, sourcil='#2a1a20', nez=1.0, lum=0, bouche='#7a2f36', larg=1.0, coupe='court', barbe=None, oreille=None, humeur=0):
    H = c['head'] + V(0, .105, .012); pk = hexc(peau); out = []
    fs = [ell(H + V(0, .02, -.012), (.088 * larg, .108, .102)).col(peau), ell(H + V(0, -.045, .018), (.066 * larg, .072, .074)).col(peau), ell(H + V(0, -.092, .05), (.03 * larg, .024, .026)).col(peau).blend(.03),
          ell(H + V(.036 * larg, -.03, .066), (.028, .024, .02)).col(pk * V(1.04, .93, .92)).blend(.03), ell(H + V(-.036 * larg, -.03, .066), (.028, .024, .02)).col(pk * V(1.04, .93, .92)).blend(.03),
          path([H + V(0, .028, .088), H + V(0, -.012, .103 + .006 * nez), H + V(0, -.024, .102 + .006 * nez)], [.009, .012 * nez, .0145 * nez]).col(pk * V(1.02, .95, .93)).blend(.018),
          cap(H + V(-.05 * larg, .036, .076), H + V(.05 * larg, .036, .076), .016).col(peau).blend(.03),
          ell(H + V(.036 * larg, .008, .094), (.021, .016, .02)).col(pk * .8).blend(.012).cut(), ell(H + V(-.036 * larg, .008, .094), (.021, .016, .02)).col(pk * .8).blend(.012).cut(),
          cap(H + V(0, -.02, -.02), c['neck'] + V(0, -.05, 0), .052, .06).col(pk * .92)]
    if oreille == 'elfe':
        for sg in (1, -1): fs.append(path([H + V(.082 * sg * larg, 0, -.01), H + V(.115 * sg, .035, -.035), H + V(.165 * sg, .085, -.075)], [.021, .016, .004]).col(pk * V(1.03, .93, .93)).blend(.012))
    elif oreille != 'non':
        for sg in (1, -1): fs.append(ell(H + V(.09 * sg * larg, .0, -.01), (.014, .027, .02), (0, 20 * sg, 0)).col(pk * V(1.03, .9, .9)).blend(.012))
    out.append(Part(*[f.bone('head') for f in fs[:-1]], fs[-1].bone({'neck': .8, 'head': .2}), k=.02, h=.0085, tris=1700))
    for sg in (1, -1):
        e = H + V(.036 * sg * larg, .007, .081)
        out.append(Part(ell(e, (.0185, .0145, .0135)).col('#f6efe6' if not lum else yeux, .9 if lum else 0).bone('head'), ell(e + V(-.001 * sg, 0, .0085), (.0092, .0118, .0085)).col(yeux, .9 if lum else 0).bone('head').blend(0), ell(e + V(-.001 * sg, 0, .0145), (.0048, .0066, .004)).col('#140c18' if not lum else '#ffffff', 0 if not lum else 1).bone('head').blend(0), k=.0, h=.0042, tris=260))
        out.append(Part(path([e + V(-.021 * sg, .006, .009), e + V(-.004 * sg, .0165, .014), e + V(.015 * sg, .0125, .010), e + V(.0255 * sg, .003, -.001)], [.0028, .0042, .0042, .0028]).col('#1c1016').bone('head'), k=0, h=.0042, tris=130))
        if sourcil: out.append(Part(path([e + V(-.018 * sg, .031 - .006 * humeur, .0195), e + V(.004 * sg, .039, .0165), e + V(.027 * sg, .031 + .002 * humeur, .001)], [.0052, .0056, .003]).col(sourcil).bone('head'), k=0, h=.0045, tris=130))
    out.append(Part(path([H + V(-.022, -.0585, .0835), H + V(-.008, -.0615, .0905), H + V(.008, -.0615, .0905), H + V(.022, -.0585, .0835)], [.0028, .004, .004, .0028]).col(bouche).bone('head'), k=0, h=.0045, tris=130))
    if cheveux:
        ck = hexc(cheveux); L = []
        cc = lambda p: ck * (0.8 + .35 * (np.sin(np.arctan2(p[:, 0], p[:, 2] - H[2] + .02) * 13 + p[:, 1] * 22) > .1)[:, None])
        if coupe != 'chauve':
            L = [ell(H + V(0, .042, -.026), (.1 * larg, .102, .112)).col(cc), ell(H + V(0, -.02, .098), (.074 * larg, .07, .06)).col(ck * .7).cut().blend(.02)]
            for i in range(7): a = -1.05 + i * .35; L.append(path([H + V(np.sin(a) * .07, .13, .045), H + V(np.sin(a) * .098, .088, .062 + .034 * np.cos(a)), H + V(np.sin(a) * .108 + .008, .05 - .012 * (i % 2), .06 + .036 * np.cos(a))], [.03, .024, .005]).col(cc).blend(.014))
            if coupe in ('long', 'queue', 'tresse'):
                for sg in (1, -1): L.append(path([H + V(.09 * sg, .05, .0), H + V(.102 * sg, -.05, .012), H + V(.09 * sg, -.15, .03)], [.03, .024, .006]).col(cc).blend(.015))
            if coupe == 'long': L.append(path([H + V(0, .02, -.1), H + V(0, -.12, -.12), H + V(0, -.27, -.14)], [.08, .08, .02]).col(cc).bone({'head': .4, 'chest': .6}))
            if coupe in ('queue', 'tresse'): L.append(path([H + V(0, .07, -.12), H + V(.01, .03, -.2), H + V(.0, -.1, -.2), H + V(-.02, -.24, -.165)], [.035, .045, .042, .008]).col(cc).bone('head'))
            if coupe == 'epis':
                for i in range(12): a = i * 2.4; r = .035 + .06 * ((i * .37) % 1); L.append(path([H + V(np.sin(a) * r, .115, -.02 + np.cos(a) * r), H + V(np.sin(a) * r * 1.9, .17 + .02 * (i % 3), -.03 + np.cos(a) * r * 1.9)], [.034, .004]).col(cc).blend(.012))
            if coupe == 'chignon': L.append(ell(H + V(0, .13, -.09), .05).col(cc))
            out.append(Part(*[x if x.b else x.bone('head') for x in L], k=.02, h=.0095, tris=1100))
    if barbe:
        bk = hexc(barbe); n = 1.0
        bc = lambda p: bk * (.78 + .4 * (np.sin(p[:, 0] * 130 + np.sin(p[:, 1] * 30) * 2) > .0)[:, None])
        L = [ell(H + V(0, -.075, .04), (.082 * larg, .055, .062)).col(bc), path([H + V(0, -.09, .07), H + V(0, -.19, .1), H + V(0, -.27, .09)], [.07, .062, .014]).col(bc), ell(H + V(0, -.02, .11), (.03, .034, .05)).col(bc).cut().blend(.02),
             path([H + V(.008, -.045, .112), H + V(.045, -.058, .1), H + V(.078, -.085, .072)], [.012, .016, .004]).col(bc).blend(.006), path([H + V(-.008, -.045, .112), H + V(-.045, -.058, .1), H + V(-.078, -.085, .072)], [.012, .016, .004]).col(bc).blend(.006)]
        out.append(Part(*[x.bone('head') for x in L], k=.02, h=.0095, tris=900))
    return out

def torse(c, col, larg=1.0, y=1.0, jupe=None, prof=1.0, tris=1700, plis=.007):
    """Tunique : buste, taille, bassin, et un pan qui suit les cuisses."""
    fs = [ell((0, 1.33 * y, 0), (.165 * larg, .165 * y, .118 * prof)).col(col).bone('chest'), ell((0, 1.44 * y, -.012), (.17 * larg, .07, .088 * prof)).col(col).bone('chest'), ell((0, 1.12 * y, .004), (.132 * larg, .15 * y, .1 * prof)).col(col).bone('spine'), ell((0, .985 * y, 0), (.148 * larg, .1 * y, .118 * prof)).col(col).bone('hips')]
    out = [Part(*fs, k=.06, h=.014, tris=tris // 2, disp=lambda p: plis * np.sin(p[:, 0] * 45 + p[:, 1] * 38) * np.clip((1.3 * y - p[:, 1]) * 4, 0, 1))]
    if jupe:
        L, ev, cj = jupe; yb = .99 * y - L
        def bj(p):
            t = np.clip((.98 * y - p[:, 1]) / max(L, .01), 0, 1); l = np.clip(p[:, 0] / .16 + .5, 0, 1); w = t ** .7 * .82; return {'hips': 1 - w, 'thighL': w * l, 'thighR': w * (1 - l)}
        cone = cyl((0, .99 * y - L / 2, 0), .16 * larg + ev, L / 2, .02, r2=.135 * larg).col(cj).bone(bj); inn = cyl((0, .97 * y - L / 2 - .03, 0), .145 * larg + ev, L / 2, .01, r2=.115 * larg).col(hexc('#3a2a3a')).bone(bj).cut().blend(.01)
        cone.disp(lambda p: (.004 + .016 * np.clip((.98 * y - p[:, 1]) / L, 0, 1)) * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 11) + .02 * np.clip((yb + .05 - p[:, 1]) / .05, 0, 1) * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 17 + 1))
        out.append(Part(cone, inn, k=.02, h=.0135, tris=tris // 2))
    return out

def ceinture(c, col, boucle='#e8b04a', y=1.0, larg=1.0, prof=1.0, sac=True):
    out = [Part(tor((0, 1.03 * y, 0), .128 * larg, .02, (4, 0, 0), (1.05, 1.5, .82 * prof)).col(col).bone({'hips': .6, 'spine': .4}), k=0, h=.011, tris=420),
           Part(box((0, 1.03 * y, .121 * prof), (.034, .028, .012), .008).col(boucle).bone('hips'), box((0, 1.03 * y, .131 * prof), (.018, .013, .012), .004).col(boucle).bone('hips').cut(), k=0, h=.0065, tris=240)]
    if sac: out.append(Part(box((.15 * larg, .965 * y, .045), (.036, .046, .042), .018).col(hexc(col) * 1.25).bone('hips'), box((.158 * larg, .985 * y, .05), (.038, .026, .045), .014).col(hexc(col) * .9).bone('hips'), ell((.196 * larg, .965 * y, .05), .009).col(boucle).bone('hips').blend(0), k=.004, h=.008, tris=380))
    return out

def cape(c, col, bord, doublure, y=1.0, larg=1.0, long=1.13, ev=.33, dents=.09, nu=27, nv=17, z0=.0, top=.155):
    ck, cb, cd = hexc(col), hexc(bord), hexc(doublure)
    def pt(u, w):
        x = u * 2 - 1; j = np.abs(np.sin(u * 23.0) * .6 + np.sin(u * 51 + 1) * .4) * dents; L = long * y * (1 - .07 * x * x) - j * np.clip(w * 3 - 2, 0, 1)
        half = (top + (ev - top) * w ** .8) * larg; X = x * half; Y = 1.47 * y - .03 * np.abs(x) - L * w
        Z = -.115 - .10 * w - z0 + .11 * (np.abs(x) ** 2.4) * (1 - w * .35) + (.012 + .034 * w) * np.cos(x * 10.5); return np.stack([X, Y, Z], 1)
    def cc(u, w, side, v):
        t = np.clip((w - .72 - .06 * np.sin(u * 37) - .05 * np.sin(u * 83)) / .1, 0, 1)[:, None]; k = 1 + .16 * np.cos((u * 2 - 1) * 10.5)[:, None]
        o = (ck * (1 - t) + cb * t) * k; i = (cd * (1 - t * .5) + cb * t * .5) * (1 + .1 * np.cos((u * 2 - 1) * 10.5)[:, None])
        # le côté dehors regarde vers l'arrière
        return np.where(side[:, None] == s_out, o, i)
    def bb(u, w, v):
        W = {}; fx = np.clip(u * 2, 0, 1.9999); j0 = np.floor(fx).astype(int); fj = fx - j0; fy = np.clip(w * 3.75 - .35, 0, 2.9999); i0 = np.floor(fy).astype(int); fi = fy - i0
        for j in range(3):
            wj = np.where(j0 == j, 1 - fj, 0) + np.where(j0 + 1 == j, fj, 0)
            for i in range(4): wi = np.where(i0 == i, 1 - fi, 0) + np.where(i0 + 1 == i, fi, 0); W[f'c{j}{i}'] = wj * wi
        return W
    sh = Sheet(pt, nu, nv, cc, bb); P = pt(np.array([.5, .52, .5]), np.array([.5, .5, .55])); n = np.cross(P[1] - P[0], P[2] - P[0]); s_out = 1 if n[2] < 0 else 0
    return [sh]

def capuche(c, col, lisere, y=1.0, ombre='#171224'):
    H = c['head'] + V(0, .105, .012)
    def bk(p): t = np.clip((p[:, 1] - 1.5 * y) / .1, 0, 1); return {'head': t, 'chest': 1 - t}
    fs = [ell(H + V(0, .03, -.03), (.136, .15, .155)).col(col).bone(bk), path([H + V(0, .13, -.06), H + V(0, .155, -.135), H + V(0, .13, -.2)], [.09, .05, .012]).col(col).bone('head').blend(.05), ell(H + V(0, -.12, -.03), (.135, .09, .12)).col(col).bone(bk).blend(.06),
          ell(H + V(0, .008, .07), (.093, .118, .12)).col(ombre).bone('head').cut().blend(.02), ell(H + V(0, 0, -.015), (.104, .125, .118)).col(ombre).bone('head').cut().blend(.01)]
    out = [Part(*fs, k=.03, h=.0115, tris=2000, disp=lambda p: .004 * np.sin(p[:, 1] * 60 + np.abs(p[:, 0]) * 70 + p[:, 2] * 25))]
    pts = []
    for i in range(21):
        a = np.pi * (-.12 + 1.24 * i / 20); pts.append(H + V(np.cos(a) * .101, .008 + np.sin(a) * .128, .083 - .022 * np.sin(a) - .035 * max(0, -np.sin(a))))
    out.append(Part(path(pts, .0105).col(lisere).bone('head'), k=0, h=.008, tris=700)); return out

def mantelet(c, col, lisere, y=1.0, larg=1.0, L=.27):
    """Petite cape d'épaules, bord déchiqueté."""
    def bm(p): t = np.clip((np.abs(p[:, 0]) - .13 * larg) / .13, 0, .72); l = p[:, 0] > 0; return {'chest': 1 - t, 'armL': np.where(l, t, 0), 'armR': np.where(l, 0, t)}
    def cm(p):
        a = np.arctan2(p[:, 0], p[:, 2]); yb = (1.5 * y - L) + .035 * np.sin(a * 5) + .02 * np.sin(a * 13); t = np.clip((yb + .055 - p[:, 1]) / .02, 0, 1)[:, None]; return hexc(col) * (1 - t) + hexc(lisere) * t
    o = ell((0, 1.36 * y, -.012), (.285 * larg, .2, .19)).col(cm).bone(bm); i = ell((0, 1.335 * y, -.01), (.268 * larg, .185, .172)).col('#1a1426').bone(bm).cut().blend(.005)
    bas = box((0, 1.5 * y - L - .3, 0), (.5, .3, .5), .001).col('#1a1426').bone('chest').cut().blend(.004)
    bas.disp(lambda p: .035 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 5) + .02 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 13) - 0, .06)
    return [Part(o, i, bas, k=.02, h=.0125, tris=1500, disp=lambda p: .006 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 14 + p[:, 1] * 12)), Part(tor((0, 1.505 * y, -.005), .085, .035, (8, 0, 0), (1.15, 1, 1)).col(col).bone('chest'), k=0, h=.0125, tris=420)]

def epee(c, lame='#dfe6ff', garde='#e0a840', poignee='#4a2f58', rune='#b070ff', L=.98):
    w = c['armeR']; u = V(0, 0, 1); a = w + u * .10
    return [Part(blade(a, a + u * L, .043, .016, .2, (1, 0, 0)).col(lame).bone('armeR'), k=0, h=.0085, tris=500), Part(blade(a + u * .03, a + u * (L * .72), .010, .021, .1, (1, 0, 0)).col(rune, 1).bone('armeR'), k=0, h=.0065, tris=260),
            Part(cap(w - u * .1, w + u * .1, .0145).col(poignee).bone('armeR'), path([a + V(0, -.12, .05), a + V(0, -.07, .005), a, a + V(0, .07, .005), a + V(0, .12, .05)], [.008, .016, .021, .016, .008]).col(garde).bone('armeR').blend(.006), ell(w - u * .115, .024).col(garde).bone('armeR').blend(.004), ell(a + u * .005, (.026, .02, .02)).col(rune, 1).bone('armeR').blend(0), k=.004, h=.0075, tris=700)]

def necromancien():
    """Nyx : la robe violette à capuche du Nécromancien d'Arcane Surge, et une faux d'os."""
    B = squelette(.99, .97); c = Corps(B); D, Vi, O = '#3b3460', '#a452f5', '#e8ab42'
    P = jambes(c, '#2d2840', '#57403f', revers='#8a6a52', tris=1100) + bras(c, '#453c70', '#3a3158', '#2c2636') + torse(c, '#463d72', jupe=(.70, .16, lambda p: np.where((p[:, 1] < .40 + .05 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 7))[:, None], hexc(Vi) * .8, hexc('#40376a')))) + ceinture(c, '#6b4a35')
    P += tete(c, '#c9b3b8', yeux='#c08bff', lum=1, oreille='elfe', sourcil='#1c1420', humeur=1) + capuche(c, D, '#8f7ad0') + mantelet(c, D, Vi) + cape(c, D, Vi, '#7a35c8')
    P.append(Part(ell((0, 1.452, .172), (.03, .034, .014)).col(O).bone('chest'), ell((0, 1.452, .186), (.014, .017, .009)).col('#c58bff', 1).bone('chest').blend(0), k=0, h=.006, tris=300))
    P.append(Part(box((0, .74, .175), (.062, .25, .008), .006, (-9, 0, 0)).col(lambda p: np.where((np.abs(p[:, 0]) > .046)[:, None] | (p[:, 1] < .53)[:, None], hexc(O), hexc(Vi) * .8)).bone(lambda p: {'tab0': np.clip((p[:, 1] - .55) / .25, 0, 1), 'tab1': 1 - np.clip((p[:, 1] - .55) / .25, 0, 1)}), k=0, h=.0105, tris=420, disp=lambda p: .004 * np.sin(p[:, 0] * 60)))
    # crâne à la ceinture
    q = V(-.165, .95, .06); OS = '#e6dcc0'
    P.append(Part(ell(q, (.046, .05, .052)).col(OS).bone('hips'), box(q + V(0, -.042, .022), (.026, .018, .024), .008).col(OS).bone('hips'), *[ell(q + V(.018 * g, -.002, .046), (.013, .014, .014)).col('#241824').bone('hips').cut().blend(.003) for g in (1, -1)], k=.01, h=.0065, tris=360))
    P += [Part(ell(q + V(.018 * g, -.002, .038), .008).col('#c08bff', 1).bone('hips'), k=0, h=.005, tris=40) for g in (1, -1)]
    # faux : hampe sombre, vertèbres, lame d'os et tranchant violet
    w = c['armeR']; u = V(0, 0, 1); m = w + u * 1.02
    P += [Part(path([w - u * .74, w - u * .3, w + u * .25 + V(0, .012, 0), w + u * .7 - V(0, .01, 0), m], [.013, .018, .018, .019, .024]).col('#3a2a38').bone('armeR'), *[tor(w + u * z, .021, .010, (90, 0, 0)).col(OS).bone('armeR').blend(.003) for z in (-.5, .42, .56, .70, .84)], k=.004, h=.0095, tris=760),
          Part(ell(m, (.052, .062, .058)).col(OS).bone('armeR'), box(m + V(0, -.05, .015), (.03, .02, .028), .008).col(OS).bone('armeR'), *[ell(m + V(.042 * g, .006, .018), (.02, .017, .017)).col('#241824').bone('armeR').cut().blend(.003) for g in (1, -1)], *[path([m + V(0, .05, 0), m + V(0, .12, -.03), m + V(0, .17, -.09)], [.022, .014, .002]).col(OS).bone('armeR')], k=.008, h=.0085, tris=520),
          Part(path([m + V(0, -.03, .0), m + V(0, -.20, .05), m + V(0, -.40, .02), m + V(0, -.58, -.09), m + V(0, -.70, -.25)], [.046, .056, .052, .036, .003]).col(lambda p: np.where((p[:, 2] < m[2] - .0 - (m[1] - p[:, 1]) ** 2 * .62 + .004)[:, None], hexc('#b98cff'), hexc('#cfc6da'))).bone('armeR'), k=0, h=.0115, tris=520, disp=lambda p: .055 * np.clip(np.abs(p[:, 0]) * 12, 0, 1) * 0)]
    L = P[-1]; L.fs[0].sub = False
    P += [Part(ell(m + V(.042 * g, .006, .010), .010).col('#c08bff', 1).bone('armeR'), k=0, h=.006, tris=50) for g in (1, -1)]
    return build('necromancien', B, P)

def epeiste():
    """Le Porteur d'Écho : manteau bleu, écharpe rouge, bras gauche fendu par la Fracture."""
    B = squelette(1.0, 1.0); c = Corps(B); N, I, R, Cy = '#2f4f8f', '#efe6d2', '#d8412f', '#6fe0ff'
    P = jambes(c, '#33384f', '#4a3a3c', revers=I) + torse(c, N, jupe=(.50, .115, lambda p: np.where(((p[:, 1] < .545) | (np.abs(p[:, 0]) < .035) & (p[:, 2] > 0))[:, None], hexc(I), hexc(N)))) + ceinture(c, '#7a4630')
    A = bras(c, N, '#5a4038', '#4a342f'); C = bras(c, N, '#58c6ea', '#7fdcf8'); P += [A[0], C[1], C[2]] + A[3:]
    f, h = c['foreL'], c['handL']; d = (h - f) / np.linalg.norm(h - f)
    P.append(Part(*[path([f + d * (.05 + .045 * i) + V(.035 * np.cos(i * 2.2), 0, .035 * np.sin(i * 2.2)), f + d * (.02 + .04 * i) + V(.085 * np.cos(i * 2.2) + .01, .035, .085 * np.sin(i * 2.2))], [.021, .002]).col(Cy, .8).bone('foreL') for i in range(6)], k=0, h=.0085, tris=420))
    # plastron clair à revers et rangée de boutons
    P.append(Part(path([(-.12, 1.45, .075), (-.045, 1.30, .125), (-.03, 1.08, .112)], [.02, .024, .012]).col(I).bone({'chest': .75, 'spine': .25}), path([(.12, 1.45, .075), (.045, 1.30, .125), (.03, 1.08, .112)], [.02, .024, .012]).col(I).bone({'chest': .75, 'spine': .25}), *[ell((0, 1.36 - .075 * i, .122 - .004 * i), (.011, .011, .008)).col('#e8ab42').bone('chest').blend(0) for i in range(4)], k=0, h=.0095, tris=520))
    P += tete(c, '#d39a74', yeux='#2f8fc8', cheveux='#dfe5ee', sourcil='#8d93a4', coupe='queue', nez=.95, larg=.98, humeur=1)
    # écharpe et ses deux pans au vent
    P += cape(c, R, '#f2a24a', '#b02f28', larg=.60, long=.98, ev=.24, dents=.12, nu=17, nv=15, top=.17)
    P.append(Part(tor((0, 1.49, 0), .088, .044, (10, 0, 4), (1.14, 1.05, 1.04)).col(R).bone('chest'), tor((0, 1.525, .008), .074, .032, (-8, 0, -5), (1.14, 1, 1.05)).col(hexc(R) * .86).bone({'chest': .5, 'neck': .5}), k=.006, h=.0115, tris=620, disp=lambda p: .006 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 9 + p[:, 1] * 60)))
    # épaulière d'acier à droite
    a = c['armR']; P.append(Part(ell(a + V(-.012, .025, 0), (.1, .078, .098)).col('#aab6cc').bone({'armR': .55, 'chest': .45}), ell(a + V(0, -.05, 0), (.12, .08, .12)).col('#444').bone('armR').cut(), tor(a + V(-.012, -.002, 0), .09, .0105).col('#e8ab42').bone({'armR': .55, 'chest': .45}).blend(.004), tor(a + V(-.012, .036, 0), .078, .007).col('#e8ab42').bone({'armR': .55, 'chest': .45}).blend(.004), k=.012, h=.0105, tris=560))
    return build('epeiste', B, P + epee(c, lame='#e4f0ff', garde='#e0a840', poignee='#7a2f2a', rune=Cy, L=1.04))

def clerc():
    """Ssareth, gardien des Archives : reptilien en robe d'ivoire, sceptre solaire."""
    B = squelette(1.03, 1.06); c = Corps(B); E, V2, I, O, T = '#4a9a86', '#d6d8a6', '#f1e7d0', '#e8ae3e', '#2f7f8a'; ek = hexc(E); y = 1.03
    ec = lambda p: ek * (.84 + .3 * (np.sin(p[:, 0] * 110) * np.sin(p[:, 1] * 95 + p[:, 2] * 60) > .15)[:, None])
    P = jambes(c, '#6a5a48', '#8a6238', revers=O, tris=1000) + bras(c, I, '#c9953a', E, gros=1.02) + torse(c, I, larg=1.05, y=y, jupe=(.70, .16, lambda p: np.where((p[:, 1] < .42 + .015 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 12))[:, None], hexc(O), np.where((p[:, 1] < .47)[:, None], hexc(T), hexc(I))))) + ceinture(c, '#8a5a2c', y=y, larg=1.06)
    H = c['head'] + V(0, .10, .012); pc = lambda p: np.where((p[:, 1] < H[1] - .045)[:, None], hexc(V2), ec(p))
    P.append(Part(ell(H + V(0, .028, -.02), (.086, .078, .108)).col(ec).bone('head'), path([H + V(0, .012, .04), H + V(0, -.012, .12), H + V(0, -.028, .185)], [.066, .051, .034]).col(ec).bone('head'), path([H + V(0, -.042, .01), H + V(0, -.058, .09), H + V(0, -.058, .165)], [.055, .036, .024]).col(hexc(V2)).bone('head').blend(.012),
                  *[cap(H + V(.05 * g, .07, .02), H + V(.052 * g, .052, .085), .017, .012).col(ek * .75).bone('head').blend(.012) for g in (1, -1)], *[ell(H + V(.064 * g, .036, .058), (.018, .02, .023)).col(ek * .55).bone('head').cut().blend(.008) for g in (1, -1)], *[ell(H + V(.014 * g, -.004, .216), (.006, .005, .008)).col('#1c2a28').bone('head').cut().blend(.002) for g in (1, -1)],
                  cap(H + V(0, -.03, -.04), c['neck'] + V(0, -.06, -.01), .068, .085).col(pc).bone({'neck': .8, 'head': .2}), k=.026, h=.0098, tris=1700))
    for g in (1, -1): P += [Part(ell(H + V(.060 * g, .036, .056), (.016, .017, .020)).col('#ffcf4a', .9).bone('head'), ell(H + V(.0725 * g, .036, .062), (.006, .014, .004)).col('#1a140c').bone('head').blend(0), k=0, h=.0055, tris=180),
                            Part(path([H + V(.047 * g, -.035, .06), H + V(.044 * g, -.04, .11), H + V(.03 * g, -.044, .185)], .0042).col('#23403a').bone('head'), k=0, h=.0055, tris=90)]
    # crête et collerette
    P.append(Part(*[path([H + V(0, .085 - .012 * i, -.0 - .04 * i), H + V(0, .175 - .03 * i, -.06 - .058 * i)], [.026, .003]).col('#e07a3a').bone('head') for i in range(5)], *[path([H + V(.075 * g, .02 - .035 * i, -.04), H + V((.17 - .012 * i) * g, .065 - .055 * i, -.10)], [.02, .003]).col('#e07a3a').bone('head') for g in (1, -1) for i in range(3)], k=.016, h=.0095, tris=720))
    # auréole solaire portée dans le dos
    q = V(0, 1.62 * y, -.20); P.append(Part(tor(q, .235, .0125, (90, 0, 0)).col(O).bone('chest'), tor(q, .185, .006, (90, 0, 0)).col('#ffe9a0', .8).bone('chest').blend(0), *[path([q + V(np.sin(t) * .24, np.cos(t) * .24, 0), q + V(np.sin(t) * (.345 if i % 2 else .30), np.cos(t) * (.345 if i % 2 else .30), 0)], [.0145, .003]).col(O).bone('chest').blend(.004) for i, t in enumerate(np.linspace(-2.1, 2.1, 13))], cap(q - V(0, .235, 0), V(0, 1.30 * y, -.12), .011).col(O).bone('chest').blend(.004), k=0, h=.0085, tris=1000))
    # étole et mantelet turquoise
    P += [Part(tor((0, 1.475 * y, -.005), .094, .044, (8, 0, 0), (1.18, 1, 1)).col(T).bone('chest'), ell((0, 1.43 * y, .13), (.032, .032, .013)).col(O).bone('chest'), ell((0, 1.43 * y, .143), (.015, .015, .008)).col('#fff2b0', 1).bone('chest').blend(0), k=0, h=.0105, tris=560)]
    P.append(Part(box((0, .80 * y, .172), (.066, .29, .008), .006, (-8, 0, 0)).col(lambda p: np.where((np.abs(p[:, 0]) > .05)[:, None] | (p[:, 1] < .56)[:, None], hexc(O), np.where((np.hypot(p[:, 0], p[:, 1] - .74) < .034)[:, None], hexc('#ffe39a'), hexc(T)))).bone(lambda p: {'tab0': np.clip((p[:, 1] - .58) / .25, 0, 1), 'tab1': 1 - np.clip((p[:, 1] - .58) / .25, 0, 1)}), k=0, h=.0105, tris=460))
    P += cape(c, I, O, T, y=y, larg=.92, long=1.02, ev=.31, dents=.012)
    # queue
    P.append(Part(path([(0, .97, -.1), (0, .84, -.27), (0, .60, -.42), (0, .36, -.55), (0, .20, -.74), (0, .17, -.98)], [.088, .078, .062, .046, .029, .005]).col(ec).bone(lambda p: {'hips': np.clip(1 - (.97 - p[:, 1]) / .35, 0, 1), 'c11': np.clip((.97 - p[:, 1]) / .35, 0, 1) * .5, 'c12': np.clip((.97 - p[:, 1]) / .35, 0, 1) * .5}), k=.02, h=.0135, tris=560))
    w = c['armeR']; u = V(0, 0, 1); m = w + u * .80
    P += [Part(path([w - u * .52, w, w + u * .5, m], [.014, .019, .018, .022]).col('#7a5230').bone('armeR'), tor(m + u * .14, .112, .0165).col(O).bone('armeR') if False else tor(m + u * .14, .112, .0165, (0, 0, 90)).col(O).bone('armeR'), *[path([m + u * .14 + V(0, np.sin(t) * .115, np.cos(t) * .115), m + u * .14 + V(0, np.sin(t) * .19, np.cos(t) * .19)], [.0165, .003]).col(O).bone('armeR').blend(.004) for t in np.linspace(-2.2, 2.2, 9)], tor(w + u * .42, .021, .012, (90, 0, 0)).col(O).bone('armeR').blend(.003), k=.006, h=.0092, tris=1200), Part(ell(m + u * .14, (.05, .068, .068)).col('#fff0a8', 1).bone('armeR'), k=0, h=.0095, tris=220)]
    return build('clerc', B, P)

def hache_(os, w, col='#c8cedb', s=1.0):
    u = V(0, 0, 1); m = w + u * .56 * s
    return [Part(cap(w - u * .2 * s, w + u * .66 * s, .0185).col('#5a3a26').bone(os), *[tor(w + u * z, .021, .008, (90, 0, 0)).col('#c23a2c').bone(os).blend(.002) for z in (-.06, .0, .06, .40)], k=.002, h=.0105, tris=300),
            Part(ell(m + V(0, .125 * s, 0), (.021, .15 * s, .155 * s)).col(lambda p: np.where((p[:, 1] - m[1] > .205 * s)[:, None], hexc('#f4f7ff'), hexc(col) * .72)).bone(os), ell(m + V(0, .05 * s, .19 * s), (.05, .10 * s, .085 * s)).col('#888').bone(os).cut(), ell(m + V(0, .05 * s, -.19 * s), (.05, .10 * s, .085 * s)).col('#888').bone(os).cut(), box(m, (.031, .05, .05), .01).col('#5b5f6c').bone(os), path([m - V(0, .04, 0), m - V(0, .16 * s, .02)], [.026, .003]).col(col).bone(os), k=.006, h=.0095, tris=620),
            Part(path([m + V(.021, .06, -.03), m + V(.021, .10, .02), m + V(.021, .15, -.02)], .0075).col('#ff5a3a', 1).bone(os), path([m + V(-.021, .06, -.03), m + V(-.021, .10, .02), m + V(-.021, .15, -.02)], .0075).col('#ff5a3a', 1).bone(os), k=0, h=.006, tris=140)]

def berserker():
    """Krag : orc du clan, fourrure de loup, peintures rouges, deux haches."""
    B = squelette(1.02, 1.24); c = Corps(B); pk = hexc('#86ad58'); cu, R, y = '#6e4630', '#c8352a', 1.02
    peau = lambda p: np.where(((np.abs(np.sin(p[:, 1] * 38 + np.abs(p[:, 0]) * 22)) > .93) & (p[:, 2] > .05) & (p[:, 1] > 1.18))[:, None], hexc(R), pk)
    P = jambes(c, '#5a3f34', '#4b362c', gros=1.2, revers='#b7a184', tris=1300) + bras(c, pk, cu, pk * .95, gros=1.26) + torse(c, peau, larg=1.24, y=y, prof=1.26, jupe=(.32, .07, lambda p: np.where((np.sin(np.arctan2(p[:, 0], p[:, 2]) * 7) > .1)[:, None], hexc('#7a3226'), hexc('#8a6442')))) + ceinture(c, cu, boucle='#d8c08a', y=y, larg=1.26, prof=1.22, sac=False)
    H = c['head'] + V(0, .10, .015)
    P.append(Part(ell(H + V(0, .018, -.01), (.104, .112, .11)).col(pk).bone('head'), ell(H + V(0, -.066, .036), (.095, .062, .085)).col(pk * .96).bone('head'), cap(H + V(-.058, .036, .09), H + V(.058, .036, .09), .024).col(pk * .84).bone('head').blend(.02), ell(H + V(0, -.012, .112), (.03, .024, .02)).col(pk * .9).bone('head').blend(.012), cap(H + V(0, -.03, -.02), c['neck'] + V(0, -.05, 0), .08, .11).col(pk).bone({'neck': .8, 'head': .2}),
                  *[path([H + V(.1 * g, .01, -.01), H + V(.165 * g, .04, -.035), H + V(.205 * g, .05, -.05)], [.03, .021, .004]).col(pk * .92).bone('head').blend(.01) for g in (1, -1)], k=.025, h=.0100, tris=1500))
    for g in (1, -1): P += [Part(ell(H + V(.044 * g, .008, .1), (.0175, .0125, .0125)).col('#ffd04a', .9).bone('head'), ell(H + V(.043 * g, .008, .1115), (.006, .008, .004)).col('#2a1008').bone('head').blend(0), k=0, h=.0052, tris=150), Part(path([H + V(.05 * g, -.078, .108), H + V(.06 * g, -.03, .132), H + V(.064 * g, .018, .128)], [.016, .0135, .002]).col('#fff2d6').bone('head'), k=0, h=.0078, tris=120),
                            Part(path([H + V(.072 * g, .05, .078), H + V(.078 * g, -.01, .08), H + V(.07 * g, -.06, .092)], [.004, .011, .003]).col(R).bone('head'), k=0, h=.007, tris=90)]
    P.append(Part(path([H + V(-.045, -.07, .117), H + V(.045, -.07, .117)], .0055).col('#2a1a18').bone('head'), k=0, h=.006, tris=70))
    # crête noire nouée
    P.append(Part(*[path([H + V(0, .10 - .012 * i, .055 - i * .04), H + V(0, .185 - .012 * i, .03 - i * .055)], [.032, .007]).col('#1f1a22').bone('head') for i in range(4)], path([H + V(0, .10, -.10), H + V(0, .14, -.17), H + V(0, .02, -.24), H + V(.01, -.14, -.22)], [.03, .038, .034, .006]).col('#1f1a22').bone('head'), tor(H + V(0, .125, -.135), .036, .012, (55, 0, 0)).col(R).bone('head').blend(.003), k=.016, h=.0105, tris=620))
    # fourrure de loup et crocs
    P.append(Part(tor((0, 1.475 * y, -.02), .165, .066, (10, 0, 0), (1.28, 1, 1)).col(lambda p: hexc('#8d8490') * (.75 + .5 * (noise(p * 55) > .0)[:, None])).bone(lambda p: {'chest': 1 - .45 * np.clip((np.abs(p[:, 0]) - .15) / .1, 0, 1), 'armL': .45 * np.clip((p[:, 0] - .15) / .1, 0, 1), 'armR': .45 * np.clip((-p[:, 0] - .15) / .1, 0, 1)}), k=0, h=.0135, tris=1100, disp=lambda p: .024 * noise(p * 32) + .014 * noise(p * 75)))
    P.append(Part(*[path([V(x, 1.40 * y - .02 * np.cos(x * 12), .165 + .02 * np.cos(x * 12)), V(x * 1.05, 1.335 * y - .03 * np.cos(x * 12), .185)], [.013, .002]).col('#fff2d6').bone('chest') for x in (-.09, -.045, 0, .045, .09)], k=0, h=.0075, tris=260))
    P.append(Part(path([(-.2, 1.40, .1), (-.02, 1.24, .19), (.16, 1.06, .15)], .026).col(cu).bone({'chest': .7, 'spine': .3}), *[ell((-.13 + .09 * i, 1.345 - .085 * i, .16 + .012 * (i == 1)), .015).col('#d8c08a').bone('chest').blend(.002) for i in range(3)], k=0, h=.0115, tris=300))
    P += cape(c, '#5f5660', '#b9aebb', '#4a3f4a', y=y, larg=1.18, long=.72, ev=.27, dents=.10, z0=.05, top=.17)
    return build('berserker', B, P + hache_('armeR', c['armeR'], s=1.12) + hache_('armeL', c['armeL'], s=1.12))

def sylwen():
    B = squelette(.97, .93); c = Corps(B); G, G2, Cu = '#b3512f', '#31564a', '#5d3a2a'
    P = jambes(c, '#2f3a42', '#5d3a2a', gros=.9, revers='#d99a4a') + bras(c, '#2f4a48', Cu, '#3f2a22', gros=.88) + torse(c, G, larg=.92, y=.97, jupe=(.30, .07, lambda p: np.where((p[:, 1] < .725)[:, None], hexc('#e0a24a'), hexc('#8a3b28')))) + ceinture(c, '#6b4527', y=.97, larg=.94)
    P += tete(c, '#b97a52', yeux='#8fe07a', cheveux='#26323d', sourcil='#1d252d', coupe='tresse', oreille='elfe', nez=.8, larg=.95) + cape(c, G2, '#e0a24a', '#6fc07a', y=.97, larg=.86, long=.86, ev=.27, dents=.04)
    P += [Part(tor((0, 1.455, -.005), .088, .036, (8, 0, 0), (1.15, 1, 1)).col(G2).bone('chest'), ell((0, 1.42, .118), (.022, .026, .012)).col('#ffe08a').bone('chest').blend(.004), k=.02, h=.0115, tris=480),
          Part(path([(-.15, 1.43, .06), (-.04, 1.27, .122), (.09, 1.1, .115), (.13, 1.04, .06)], .016).col(Cu).bone({'chest': .6, 'spine': .4}), k=0, h=.0095, tris=300)]
    # diadème de rameaux et plumes
    H = c['head'] + V(0, .105, .012)
    P.append(Part(tor(H + V(0, .055, -.012), .118, .012, (-9, 0, 0), (.98, 1, 1.06)).col('#c98a45').bone('head'), *[path([H + V(.108 * s, .06, -.01), H + V((.145 + .012 * i) * s, .125 + .04 * i, -.05 - .03 * i), H + V((.15 + .02 * i) * s, .2 + .05 * i, -.12 - .03 * i)], [.010, .020, .002]).col(('#e0a24a', '#6fc07a')[i]).bone('head') for s in (1, -1) for i in (0, 1)], k=.004, h=.0085, tris=520))
    # carquois
    q = V(-.09, 1.22, -.2); u = V(.28, 1, -.08); u /= np.linalg.norm(u); P.append(Part(cap(q - u * .2, q + u * .18, .05, .058).col(Cu).bone('chest'), tor(q + u * .19, .052, .013, (0, 0, -15)).col('#e0b050').bone('chest').blend(.004), k=.01, h=.012, tris=420))
    for i in range(4): a = i * 1.57; p0 = q + u * .2 + V(np.cos(a) * .026, 0, np.sin(a) * .026); P.append(Part(cap(p0, p0 + u * .13, .006).col('#c9a06a').bone('chest'), box(p0 + u * .12, (.004, .036, .017), .003, (0, i * 45, -16)).col('#f2f2e6' if i % 2 else '#e05a4a').bone('chest').blend(0), k=0, h=.007, tris=150))
    # arc, main gauche, corde vers le corps
    w = c['armeL']; pts = [w + V(0, .68, -.17), w + V(0, .6, -.2), w + V(0, .42, -.045), w + V(0, .2, .045), w + V(0, 0, .02), w + V(0, -.2, .045), w + V(0, -.42, -.045), w + V(0, -.6, -.2), w + V(0, -.68, -.17)]
    P += [Part(path(pts, [.007, .013, .018, .021, .018, .021, .018, .013, .007]).col(lambda p: np.where((np.abs(p[:, 1] - w[1]) < .09)[:, None], hexc('#4a2f20'), hexc('#c98a45'))).bone('armeL'), ell(w + V(0, .2, .05), (.02, .05, .02)).col('#7dffb0', 1).bone('armeL').blend(.0), ell(w + V(0, -.2, .05), (.02, .05, .02)).col('#7dffb0', 1).bone('armeL').blend(.0), k=.004, h=.009, tris=900),
          Part(cap(w + V(0, .62, -.195), w + V(0, -.62, -.195), .004).col('#f0ffe8', .6).bone('armeL'), k=0, h=.006, tris=120)]
    return build('archer', B, P)

def brann():
    B = squelette(.80, 1.28); c = Corps(B); R, A, O = '#c4452f', '#9aa6bd', '#e8b04a'; y = .8
    P = jambes(c, '#4a3b34', '#5d626f', gros=1.35, revers='#c0c8d8') + bras(c, '#7c8699', '#8d98ae', '#5a4238', gros=1.35) + torse(c, R, larg=1.45, y=y, prof=1.45, jupe=(.26, .07, lambda p: np.where((p[:, 1] < .585)[:, None], hexc(O), hexc(R))), plis=.003) + ceinture(c, '#5b3a28', y=y, larg=1.42, prof=1.45, sac=False)
    P += tete(c, '#e0a583', yeux='#3a6fa0', cheveux=None, barbe='#d2692e', sourcil='#b2541f', coupe='court', nez=1.5, larg=1.18, humeur=1) + cape(c, '#7e2a30', O, '#a63a34', y=y, larg=1.2, long=.9, ev=.29, dents=.02, z0=.05, top=.17)
    H = c['head'] + V(0, .105, .012)
    P += [Part(ell(H + V(0, .055, -.015), (.128, .115, .128)).col(A).bone('head'), box(H + V(0, -.07, 0), (.2, .1, .2), .01).col('#555').bone('head').cut(), ell(H + V(0, .03, -.01), (.112, .1, .112)).col('#445').bone('head').cut(), tor(H + V(0, .034, -.015), .119, .0155).col(O).bone('head').blend(.006), box(H + V(0, .08, .105), (.013, .06, .014), .006, (-24, 0, 0)).col(O).bone('head').blend(.004), k=.008, h=.0105, tris=1100)]
    for sg in (1, -1): P.append(Part(path([H + V(.115 * sg, .06, -.01), H + V(.185 * sg, .075, 0), H + V(.225 * sg, .135, .015), H + V(.215 * sg, .205, .03)], [.031, .027, .019, .003]).col(lambda p: np.where((np.abs(p[:, 0]) < .147)[:, None], hexc(O), hexc('#f0e6cf'))).bone('head'), k=0, h=.0095, tris=360))
    for S, sg in (('L', 1), ('R', -1)):
        a = c['arm' + S]; P.append(Part(ell(a + V(.02 * sg, .03, 0), (.118, .09, .115)).col(A).bone({'arm' + S: .55, 'chest': .45}), ell(a + V(.0, -.045, 0), (.14, .09, .14)).col('#444').bone('arm' + S).cut(), tor(a + V(.018 * sg, .005, 0), .108, .0125).col(O).bone({'arm' + S: .55, 'chest': .45}).blend(.004), ell(a + V(.05 * sg, .105, .0), .02).col(O).bone('arm' + S).blend(.006), k=.012, h=.0115, tris=650))
    P.append(Part(ell((0, 1.09, .08), (.18, .15, .115)).col(A).bone('chest'), ell((0, 1.09, .06), (.165, .14, .105)).col('#444').bone('chest').cut(), ell((0, 1.1, .185), (.04, .045, .02)).col(O).bone('chest').blend(.006), k=.01, h=.0125, tris=700))
    # marteau runique
    w = c['armeR']; u = V(0, 0, 1); m = w + u * .72
    P += [Part(cap(w - u * .28, m, .019).col('#6a4228').bone('armeR'), ell(w - u * .29, .03).col(O).bone('armeR'), k=.004, h=.0105, tris=360), Part(box(m, (.105, .17, .105), .022).col('#8592a8').bone('armeR'), box(m + V(0, .155, 0), (.12, .03, .12), .012).col('#b9c3d6').bone('armeR'), box(m - V(0, .155, 0), (.12, .03, .12), .012).col('#b9c3d6').bone('armeR'), box(m, (.112, .034, .112), .01).col(O).bone('armeR'), k=.004, h=.0125, tris=900),
          Part(*[path([m + V(s * .108, .09, -.03), m + V(s * .108, .055, .035), m + V(s * .108, .09, .05)], .0085).col('#6fd8ff', 1).bone('armeR') for s in (1, -1)], *[path([m + V(s * .108, -.05, -.04), m + V(s * .108, -.1, .0), m + V(s * .108, -.05, .04)], .0085).col('#6fd8ff', 1).bone('armeR') for s in (1, -1)], k=0, h=.0065, tris=420)]
    # bouclier au bras gauche
    f = c['foreL'] * .35 + c['handL'] * .65 + V(.075, 0, .02)
    P.append(Part(ell(f, (.035, .25, .22)).col(lambda p: np.where((np.hypot((p[:, 1] - f[1]) / .25, (p[:, 2] - f[2]) / .22) > .78)[:, None], hexc(A), np.where((np.sin(np.arctan2(p[:, 1] - f[1], p[:, 2] - f[2]) * 4) > 0)[:, None], hexc(R), hexc('#e6c26a')))).bone('foreL'), ell(f - V(.03, 0, 0), (.035, .23, .2)).col('#5a4030').bone('foreL').cut().blend(.004), ell(f + V(.034, 0, 0), (.028, .055, .055)).col(O).bone('foreL').blend(.006), k=.004, h=.0125, tris=900))
    return build('chevalier', B, P)

def ignara():
    B = squelette(.99, .96); c = Corps(B); R, N, O = '#a8332c', '#3a2230', '#f0a63c'; pk = '#c96f55'
    P = jambes(c, '#3a2430', '#4a2a2c', gros=.92, revers=O) + bras(c, '#5a2534', '#7a3a30', '#c06550', gros=.9) + torse(c, N, larg=.93, y=.99, jupe=(.62, .15, lambda p: np.where((p[:, 1] < .43 + .03 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 9))[:, None], hexc(O), hexc(R)))) + ceinture(c, '#7a4a28', y=.99, larg=.95)
    P += tete(c, pk, yeux='#ffc84a', cheveux='#f2682a', sourcil='#5a1f1a', coupe='epis', oreille='elfe', lum=0, nez=.85, humeur=1) + cape(c, '#7a2430', O, '#e0702c', y=.99, larg=.84, long=.8, ev=.3, dents=.1)
    H = c['head'] + V(0, .105, .012)
    for sg in (1, -1): P.append(Part(path([H + V(.05 * sg, .1, .045), H + V(.085 * sg, .17, .01), H + V(.105 * sg, .225, -.07), H + V(.1 * sg, .245, -.15)], [.024, .021, .014, .003]).col(lambda p: hexc('#4a2a34') * (1 + .5 * (np.sin(p[:, 2] * 160) > .3)[:, None])).bone('head'), k=0, h=.0085, tris=400))
    P += [Part(tor((0, 1.475, -.005), .092, .042, (8, 0, 0), (1.15, 1.1, 1)).col(lambda p: hexc(R) * (1 + .25 * (noise(p * 40) > .1)[:, None])).bone('chest'), k=0, h=.0115, tris=520, disp=lambda p: .01 * noise(p * 45)), Part(ell((0, 1.40, .118), (.026, .032, .013)).col(O).bone('chest'), ell((0, 1.40, .13), (.013, .017, .008)).col('#ffdf6a', 1).bone('chest').blend(0), k=0, h=.006, tris=260)]
    # queue draconique
    P.append(Part(path([(0, .97, -.1), (0, .86, -.24), (0, .66, -.36), (0, .46, -.45), (0, .33, -.58), (0, .33, -.72)], [.062, .055, .045, .034, .022, .005]).col(lambda p: hexc(pk) * (.8 + .3 * (np.sin(p[:, 2] * 70 + p[:, 1] * 40) > 0)[:, None])).bone(lambda p: {'hips': np.clip(1 - (.97 - p[:, 1]) / .35, 0, 1), 'c11': np.clip((.97 - p[:, 1]) / .35, 0, 1) * .5, 'c12': np.clip((.97 - p[:, 1]) / .35, 0, 1) * .5}), k=.02, h=.012, tris=520))
    w = c['armeR']; u = V(0, 1, 0)
    # bâton tenu droit : la poignée suit l'axe avant de la main
    u = V(0, 0, 1); m = w + u * .92; pts = [w - u * .72, w - u * .2, w + u * .3, w + u * .62, m]
    P += [Part(path(pts, [.013, .019, .018, .021, .026]).col('#4a2b26').bone('armeR'), *[path([m, m + V(np.cos(a) * .1, np.sin(a) * .1, .06), m + V(np.cos(a) * .085, np.sin(a) * .085, .18), m + V(np.cos(a) * .02, np.sin(a) * .02, .25)], [.022, .019, .014, .004]).col('#5a3028').bone('armeR').blend(.01) for a in (0, 2.09, 4.19)], tor(w + u * .5, .02, .012, (90, 0, 0)).col(O).bone('armeR').blend(.003), k=.006, h=.0095, tris=1000), Part(ell(m + u * .11, (.052, .052, .062)).col('#ffb13a', 1).bone('armeR'), k=0, h=.0095, tris=260)]
    return build('mage', B, P)

def habitant(nom, haut, bas, peau, chev, coupe, s=.95, larg=.95, tablier=None, chapeau=None, barbe=None, jupe=None, sour='#4a3222', yeux='#5a4030', capec=None, ventre=1.0):
    B = squelette(s, larg); c = Corps(B)
    P = jambes(c, bas, '#5a4032', tris=1000) + bras(c, haut, hexc(haut) * .85, peau, gros=.95, tris=1000) + torse(c, haut, larg=larg * (1 + .25 * (ventre - 1)), y=s, prof=ventre, jupe=jupe, tris=1300) + ceinture(c, '#6b4a30', y=s, larg=larg * (1 + .3 * (ventre - 1)) + .02, prof=ventre)
    P += tete(c, peau, yeux=yeux, cheveux=chev, sourcil=sour, coupe=coupe, barbe=barbe, nez=1.15)
    H = c['head'] + V(0, .105, .012)
    if tablier: P.append(Part(box((0, .9 * s, .125 * ventre), (.12, .26, .012), .01).col(tablier).bone({'hips': .7, 'spine': .3}), k=0, h=.012, tris=400, disp=lambda p: .006 * np.sin(p[:, 0] * 50)))
    if chapeau: P.append(Part(cyl(H + V(0, .09, -.015), .2, .009, .008).col(chapeau).bone('head'), cyl(H + V(0, .14, -.015), .108, .055, .03, r2=.09).col(chapeau).bone('head'), tor(H + V(0, .102, -.015), .108, .012).col('#c23f34').bone('head').blend(.003), k=.012, h=.012, tris=600))
    if capec: P += cape(c, capec, '#e8c060', hexc(capec) * 1.3, y=s, larg=.9, long=.95, ev=.27, dents=.02, nu=15, nv=9)
    return build(nom, B, P)

TOUS = dict(necromancien=necromancien, epeiste=epeiste, clerc=clerc, berserker=berserker, archer=sylwen, chevalier=brann, mage=ignara)
def habitants():
    return [habitant('tobin', '#7a86a8', '#4a4450', '#e6b896', '#e8e4dc', 'long', s=.93, barbe='#eee9e0', jupe=(.6, .1, '#6a7698'), sour='#d8d2c8', capec='#5a5078'),
            habitant('durgan', '#8a5a3a', '#4a3a34', '#d89a74', '#3a2a26', 'chauve', s=.78, larg=1.25, barbe='#4a3028', tablier='#5b3a2a', ventre=1.35),
            habitant('ysolde', '#3f7f9f', '#3a3a50', '#f0c8a8', '#b84a2c', 'chignon', s=.94, larg=.9, jupe=(.68, .16, '#2f6684'), sour='#8a3a24', yeux='#3f8f8a'),
            habitant('fermier', '#d8b04a', '#5a6a8a', '#e2ae88', '#7a4a28', 'court', chapeau='#e0c070'),
            habitant('villageoise', '#c25a4a', '#4a3a3a', '#d9a47c', '#4a2c20', 'queue', s=.92, larg=.88, jupe=(.66, .17, '#8a3f4a'), tablier='#f0e6d4')]

if __name__ == '__main__':
    import sys
    M = habitants() if len(sys.argv) > 2 and sys.argv[2] == 'habitants' else [globals()[k]() for k in (sys.argv[2:] or ['epeiste', 'necromancien', 'clerc', 'berserker'])]; preview(M, sys.argv[1])
