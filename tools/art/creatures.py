"""Créatures et gardiens."""
from sdf import *
from humains import squelette, Corps, tete, jambes, bras, torse, ceinture, cape, mantelet, capuche, epee

def strie(c, f=60, a=.25, ax=1, s=0):
    c = hexc(c); return lambda p: c * (1 + a * (noise(p * V(f, f * .35, f) if ax == 1 else p * f, s) > .12)[:, None])
def grad(c0, c1, y0, y1):
    a, b = hexc(c0), hexc(c1); return lambda p: a + (b - a) * np.clip((p[:, 1] - y0) / (y1 - y0), 0, 1)[:, None]
def oeil(p, r, c='#ff4a5a', b='tete', g=1): return Part(ell(p, r).col(c, g).bone(b), k=0, h=max(min(np.atleast_1d(r)) * .45, .006), tris=120)

def champignon():
    B = [('corps', None, (0, .12, 0)), ('chapeau', 'corps', (0, .46, 0)), ('piedL', 'corps', (.11, .12, 0)), ('piedR', 'corps', (-.11, .12, 0)), ('brasL', 'corps', (.17, .34, .03)), ('brasR', 'corps', (-.17, .34, .03))]
    ch = hexc('#c43a4a'); 
    def cc(p):
        d = np.zeros(len(p))
        for i in range(11): a = i * 2.4; r = .1 + .27 * ((i * .618) % 1); d = np.maximum(d, (np.linalg.norm(p - V(np.sin(a) * r, .80 - r * r * 1.4, np.cos(a) * r), axis=1) < .05 + .02 * (i % 3)).astype(float))
        k = np.where(p[:, 1] < .5, .55, 1)[:, None]; return (ch * (1 - d[:, None]) + hexc('#ffe9d2') * d[:, None]) * k
    P = [Part(ell((0, .3, 0), (.2, .25, .19)).col(grad('#cdb394', '#f1dfc2', .1, .5)).bone('corps'), ell((0, .15, 0), (.21, .12, .2)).col('#cdb394').bone('corps'), k=.06, h=.016, tris=700),
         Part(ell((0, .56, 0), (.41, .28, .40)).col(cc).bone('chapeau'), ell((0, .35, 0), (.36, .17, .35)).col('#e8b09a').bone('chapeau').cut().blend(.03), k=.02, h=.018, tris=1300, disp=lambda p: .012 * noise(p * 9))]
    for sg, S in ((1, 'L'), (-1, 'R')):
        P += [Part(ell((.1 * sg, .055, .03), (.085, .06, .12)).col('#8a6a55').bone('pied' + S), k=0, h=.016, tris=180), Part(path([(.17 * sg, .33, .03), (.25 * sg, .25, .06), (.27 * sg, .17, .12)], [.04, .038, .045]).col('#e3cba8').bone('bras' + S), k=0, h=.015, tris=200),
              oeil((.075 * sg, .335, .182), (.032, .045, .02), '#2a1420', 'corps', 0), oeil((.082 * sg, .35, .198), (.012, .015, .01), '#ff5a78', 'corps'), Part(path([(.03 * sg, .395, .19), (.115 * sg, .425, .165)], [.013, .017]).col('#8a5a4a').bone('corps'), k=0, h=.009, tris=90)]
    P.append(Part(path([(-.05, .235, .195), (0, .222, .2), (.05, .235, .195)], .011).col('#3a1420').bone('corps'), k=0, h=.008, tris=100))
    return build('champignon', B, P)

def quadr(nom, H=.7, L=.9, corps=.2, col='#888', col2=None, pattes='#555', tetef=None, cou=.25, queue=None, dos=None, jambe=.055, extra=None, disp=None, tris=1500, tetey=.12, poil=.012, h=.016, bosse=0):
    y = H; z0, z1 = -L / 2, L / 2; x = corps * .62; ty, tz = y + corps * .3 + cou * .75 + tetey, z1 + cou * .75
    B = [('corps', None, (0, y, 0)), ('poitrail', 'corps', (0, y + corps * .15, z1 * .55)), ('cou', 'poitrail', (0, y + corps * .3, z1 * .9)), ('tete', 'cou', (0, ty, tz)), ('queue', 'corps', (0, y + corps * .3, z0 - corps * .5))]
    for S, sg in (('L', 1), ('R', -1)): B += [('av' + S, 'poitrail', (x * sg, y - corps * .1, z1 * .75)), ('av2' + S, 'av' + S, (x * sg, y * .46, z1 * .75 - .02)), ('ar' + S, 'corps', (x * sg, y - corps * .1, z0 * .8)), ('ar2' + S, 'ar' + S, (x * sg, y * .46, z0 * .8 - .05))]
    c2 = col2 or hexc(col) * .75
    fs = [ell((0, y + corps * .12, z1 * .55), (corps * 1.02, corps * 1.18, L * .34)).col(grad(c2, col, y - corps * .9, y - corps * .1)).bone('poitrail'), ell((0, y + bosse, 0), (corps * .9, corps * .98, L * .42)).col(grad(c2, col, y - corps * .9, y - corps * .1)).bone('corps'), ell((0, y + corps * .05, z0 * .7), (corps * .98, corps * 1.08, L * .27)).col(grad(c2, col, y - corps * .9, y - corps * .1)).bone('corps'),
          cap((0, y + corps * .3, z1 * .75), (0, ty - .02, tz - .05), corps * .8, corps * .52).col(col).bone(lambda p: {'poitrail': np.clip(1 - (p[:, 1] - y - corps * .3) / (cou * .5 + .05), 0, 1), 'cou': np.clip((p[:, 1] - y - corps * .3) / (cou * .5 + .05), 0, 1)})]
    P = [Part(*fs, k=.1, h=h, tris=tris, disp=disp or (lambda p: poil * noise(p * V(26, 26, 9)) + poil * .6 * np.sin(p[:, 2] * 40 + p[:, 1] * 50)))]
    for S, sg in (('L', 1), ('R', -1)):
        for n, z, g in (('av', z1 * .75, 1.0), ('ar', z0 * .8, 1.25)):
            P.append(Part(cap((x * sg, y - corps * .05, z), (x * 1.02 * sg, y * .46, z - (.02 if n == 'av' else .06)), jambe * 1.7 * g, jambe * 1.0).col(col).bone(n + S), cap((x * 1.02 * sg, y * .46, z - (.02 if n == 'av' else .06)), (x * sg, .06, z + (.0 if n == 'av' else -.02)), jambe * .95, jambe * .8).col(pattes).bone(n + '2' + S), ell((x * sg, .045, z + .03), (jambe * 1.25, .05, jambe * 1.7)).col(hexc(pattes) * .8).bone(n + '2' + S), k=.04, h=h * .9, tris=330))
    c = dict(y=y, tete=V(0, ty, tz), z0=z0, z1=z1, corps=corps, q=V(0, y + corps * .3, z0 - corps * .5), x=x)
    if tetef: P += tetef(c)
    if queue: P += queue(c)
    if dos: P += dos(c)
    return build(nom, B, P)

def lapin():
    def T(c):
        t = c['tete']; O = [Part(ell(t, (.11, .115, .13)).col('#b9a27e').bone('tete'), ell(t + V(0, -.03, .09), (.07, .062, .065)).col('#e5d6b8').bone('tete'), ell(t + V(0, .0, .152), (.02, .014, .012)).col('#7a3040').bone('tete').blend(0), k=.04, h=.013, tris=600)]
        for sg in (1, -1): O += [Part(path([t + V(.045 * sg, .08, -.03), t + V(.075 * sg, .23, -.08), t + V(.1 * sg, .38, -.16)], [.034, .045, .008]).col(lambda p, t=t: np.where((p[:, 2] - t[2] > -.05 - (p[:, 1] - t[1] - .08) * .27)[:, None], hexc('#d88a80'), hexc('#a48c68'))).bone('tete'), k=0, h=.012, tris=260), oeil(t + V(.082 * sg, .025, .07), (.024, .03, .024), '#ff3a50')]
        O += [Part(box(t + V(.012 * s, -.085, .135), (.009, .022, .006), .003).col('#fff4dc').bone('tete'), k=0, h=.007, tris=60) for s in (1, -1)]; return O
    def D(c):
        O = []
        for i in range(9): a = i * .7; z = c['z0'] * .8 + i * .055; x = np.sin(i * 2.4) * .06; p0 = V(x, c['y'] + .12, z); O.append(path([p0, p0 + V(x * .9, .15 + .04 * (i % 2), -.075)], [.03, .003]).col('#5a7a3a').bone('corps' if z < .05 else 'poitrail'))
        return [Part(*O, k=.004, h=.0125, tris=520)]
    return quadr('lapin', H=.30, L=.42, corps=.15, col='#a48c68', col2='#d9c7a4', pattes='#8a7352', cou=.12, tetef=T, dos=D, jambe=.036, poil=.008, h=.013, tris=800, queue=lambda c: [Part(ell(c['q'] + V(0, .02, .04), .06).col('#f0e6d0').bone('queue'), k=0, h=.014, tris=120, disp=lambda p: .01 * noise(p * 50))])

def museau(c, col, clair, nez='#2a1c22', larg=1.0, L=.16, yeux='#ff4a4a', oreilles='pointe', crocs=True, s=1.0):
    t = c['tete']; O = [Part(ell(t, V(.12 * larg, .115, .13) * s).col(col).bone('tete'), cap(t + V(0, -.02, .07) * s, t + V(0, -.045, .1 + L) * s, .075 * larg * s, .046 * larg * s).col(clair).bone('tete'), ell(t + V(0, -.018, .13 + L) * s, V(.026 * larg, .02, .018) * s).col(nez).bone('tete').blend(.004), cap(t + V(0, -.075, .06) * s, t + V(0, -.095, .06 + L) * s, .042 * larg * s, .028 * larg * s).col(hexc(clair) * .8).bone('tete').blend(.012), k=.045 * s, h=.013 * s, tris=800, disp=lambda p: .006 * noise(p * 40 / s))]
    for sg in (1, -1):
        if oreilles == 'pointe': O.append(Part(path([t + V(.075 * sg, .075, -.03) * s, t + V(.1 * sg, .2, -.055) * s], [.045 * s, .006 * s]).col(hexc(col) * .8).bone('tete'), k=0, h=.012 * s, tris=140))
        elif oreilles == 'rond': O.append(Part(ell(t + V(.1 * larg * sg, .1, -.03) * s, V(.045, .045, .022) * s).col(hexc(col) * .8).bone('tete'), k=0, h=.012 * s, tris=140))
        O.append(oeil(t + V(.062 * larg * sg, .035, .102) * s, V(.018, .015, .013) * s, yeux)); O.append(Part(path([t + V(.03 * larg * sg, .045, .125) * s, t + V(.09 * larg * sg, .072, .08) * s], [.012 * s, .017 * s]).col(hexc(col) * .5).bone('tete'), k=0, h=.01 * s, tris=80))
        if crocs: O.append(Part(cap(t + V(.026 * larg * sg, -.065, .08 + L * .85) * s, t + V(.028 * larg * sg, -.115, .09 + L * .85) * s, .011 * s, .002).col('#fff6e2').bone('tete'), k=0, h=.008 * s, tris=60))
    return O
def loup():
    return quadr('loup', H=.62, L=.86, corps=.19, col='#dfe6f2', col2='#aab6cc', pattes='#c3cde0', cou=.22, tetef=lambda c: museau(c, '#e6ecf6', '#f7f9fd', yeux='#58d6ff'), jambe=.05, poil=.022, tetey=.1,
                 queue=lambda c: [Part(path([c['q'] + V(0, 0, .06), c['q'] + V(0, -.02, -.14), c['q'] + V(0, -.1, -.34), c['q'] + V(0, -.12, -.46)], [.05, .085, .07, .008]).col(strie('#cfd8ea', 30)).bone('queue'), k=0, h=.016, tris=300, disp=lambda p: .012 * noise(p * 28))],
                 dos=lambda c: [Part(*[path([V(np.sin(i * 2.4) * .06, c['y'] + .2, .12 + i * .04), V(np.sin(i * 2.4) * .1, c['y'] + .33 + .02 * (i % 2), .02 + i * .035)], [.05, .004]).col('#b8c4da').bone('poitrail') for i in range(8)], k=.02, h=.015, tris=420)])
def ours():
    def D(c):
        O = [Part(*[ell(V(np.sin(i * 2.4) * .26, c['y'] + .36 + .03 * np.cos(i * 3.1), -.45 + i * .1), (.13 + .03 * (i % 3), .075, .12)).col(strie('#6f9a3e' if i % 2 else '#8fb84a', 22, .22, 0)).bone('corps' if i < 5 else 'poitrail') for i in range(10)], k=.05, h=.022, tris=900, disp=lambda p: .02 * noise(p * 22))]
        for i, (x, z) in enumerate(((.12, -.2), (-.16, .1), (.05, .3))): O.append(Part(cap((x, c['y'] + .38, z), (x * 1.2, c['y'] + .52, z), .022, .018).col('#f0e0c8').bone('corps'), ell((x * 1.2, c['y'] + .53, z), (.075, .042, .075)).col('#ffb04a', .5).bone('corps').blend(.004), k=.004, h=.0135, tris=200))
        return O
    return quadr('ours', H=.78, L=1.25, corps=.40, col='#5a4632', col2='#3f3226', pattes='#40322a', cou=.24, tetef=lambda c: museau(c, '#5f4a35', '#8a6e50', larg=1.35, L=.14, oreilles='rond', s=1.65, yeux='#ff5a3a'), jambe=.115, poil=.03, dos=D, tris=2000, h=.024, tetey=.04, bosse=.04)
def cerf():
    def T(c):
        O = museau(c, '#7a5a40', '#a5825c', larg=.8, L=.2, oreilles='', crocs=False, s=1.55, yeux='#b8ff6a'); t = c['tete']
        for sg in (1, -1):
            O.append(Part(path([t + V(.12 * sg, .1, -.05), t + V(.28 * sg, .15, -.08), t + V(.36 * sg, .1, -.1)], [.05, .055, .006]).col('#6a4c36').bone('tete'), k=0, h=.018, tris=160))
            m = [t + V(.07 * sg, .14, -.02), t + V(.2 * sg, .42, -.16), t + V(.46 * sg, .72, -.2), t + V(.5 * sg, 1.08, -.05), t + V(.42 * sg, 1.3, .1)]; F_ = [path(m, [.055, .05, .044, .034, .008]).col(strie('#d8c6a0', 30)).bone('tete')]
            for a, d, r in ((1, V(.02 * sg, .2, .3), .034), (2, V(.32 * sg, .16, .06), .034), (2, V(.05 * sg, .3, -.3), .03), (3, V(.26 * sg, .22, -.02), .026), (3, V(-.16 * sg, .2, .02), .024)): F_.append(path([m[a], m[a] + d * .55 + V(0, -.02, 0), m[a] + d], [r, r * .8, .005]).col('#d8c6a0').bone('tete').blend(.02))
            O.append(Part(*F_, k=.02, h=.017, tris=1100)); O.append(Part(*[ell(m[i] + V(0, .02, 0), .055 - .006 * i).col('#a8ff5a', .8).bone('tete') for i in (2, 3)], k=0, h=.02, tris=160))
        return O
    def D(c):
        return [Part(*[ell(V(np.sin(i * 2.4) * .13, c['y'] + .26 + .02 * np.cos(i * 3.1), -.5 + i * .13), (.13, .06, .13)).col('#7da04a').bone('corps' if i < 5 else 'poitrail') for i in range(9)], k=.05, h=.022, tris=700, disp=lambda p: .02 * noise(p * 22)),
                Part(*[path([c['tete'] + V(np.sin(i * 1.9) * .1, -.2 - .06 * i, -.1 - .015 * i), c['tete'] + V(np.sin(i * 1.9) * .14, -.42 - .06 * i, -.02 - .01 * i)], [.075, .008]).col(strie('#c9b58c', 24)).bone('cou' if i < 3 else 'poitrail') for i in range(6)], k=.03, h=.02, tris=500)]
    return quadr('cerf', H=1.25, L=1.35, corps=.34, col='#7a5a40', col2='#4f3a2e', pattes='#4a372c', cou=.62, tetef=T, jambe=.075, poil=.02, dos=D, tris=1900, h=.024, tetey=.18, queue=lambda c: [Part(path([c['q'] + V(0, 0, .1), c['q'] + V(0, -.15, -.08)], [.08, .02]).col('#d8c6a0').bone('queue'), k=0, h=.02, tris=120)])

def follet():
    B = [('corps', None, (0, .9, 0)), ('halo', 'corps', (0, .9, 0)), ('brasL', 'corps', (.2, .86, .04)), ('brasR', 'corps', (-.2, .86, .04)), ('voile', 'corps', (0, .7, 0))]
    P = [Part(ell((0, .92, 0), (.2, .22, .19)).col(grad('#4fd8ff', '#d8fbff', .72, 1.05), .85).bone('corps'), path([(0, 1.05, 0), (.03, 1.2, -.05), (-.02, 1.36, -.12)], [.14, .075, .006]).col('#8fe9ff', .85).bone('halo'), path([(.08, 1.03, 0), (.16, 1.14, -.05), (.15, 1.25, -.1)], [.08, .045, .004]).col('#7be0ff', .85).bone('halo'), path([(-.08, 1.03, 0), (-.17, 1.12, -.05), (-.2, 1.22, -.09)], [.08, .045, .004]).col('#7be0ff', .85).bone('halo'), path([(0, .8, 0), (.02, .6, -.05), (-.03, .42, -.12), (.03, .28, -.2)], [.16, .1, .055, .004]).col('#2f9fe8', .75).bone('voile'), k=.06, h=.016, tris=1100, disp=lambda p: .012 * np.sin(p[:, 1] * 40 + p[:, 0] * 20))]
    for sg, S in ((1, 'L'), (-1, 'R')): P += [oeil((.075 * sg, .945, .172), (.034, .05, .02), '#0c2038', 'corps', 0), oeil((.075 * sg, .955, .19), (.012, .02, .01), '#ffffff', 'corps'), Part(path([(.19 * sg, .86, .05), (.28 * sg, .8, .1), (.3 * sg, .84, .19)], [.035, .04, .012]).col('#8fe9ff', .8).bone('bras' + S), k=0, h=.014, tris=150)]
    P.append(Part(ell((0, .86, .182), (.03, .018, .015)).col('#0c2038').bone('corps'), k=0, h=.009, tris=80)); return build('follet', B, P)

def crapaud():
    B = [('corps', None, (0, .3, 0)), ('gorge', 'corps', (0, .3, .2)), ('machoire', 'corps', (0, .42, .05)), ('patL', 'corps', (.24, .25, -.1)), ('patR', 'corps', (-.24, .25, -.1)), ('avL', 'corps', (.2, .25, .2)), ('avR', 'corps', (-.2, .25, .2))]
    v = strie('#6d8a4a', 14, .22, 0, 3)
    P = [Part(ell((0, .33, -.05), (.32, .26, .36)).col(v).bone('corps'), ell((0, .47, .16), (.25, .13, .2)).col(v).bone('machoire'), k=.07, h=.02, tris=1100, disp=lambda p: -.03 * np.clip(noise(p * 14) - .35, 0, 1)), Part(ell((0, .3, .2), (.23, .17, .16)).col('#d6d49a').bone('gorge'), k=0, h=.02, tris=400), Part(path([(-.21, .385, .22), (-.1, .385, .335), (.1, .385, .335), (.21, .385, .22)], .014).col('#3a2030').bone('machoire'), k=0, h=.011, tris=140)]
    for sg, S in ((1, 'L'), (-1, 'R')):
        P += [Part(ell((.14 * sg, .58, .17), .075).col('#7f9c54').bone('machoire'), ell((.155 * sg, .6, .205), (.055, .05, .05)).col('#ffc83a', .6).bone('machoire').blend(0), ell((.16 * sg, .6, .247), (.026, .012, .02)).col('#201018').bone('machoire').blend(0), k=.01, h=.012, tris=380),
              Part(cap((.24 * sg, .26, -.12), (.38 * sg, .3, .02), .12, .08).col(v).bone('pat' + S), cap((.38 * sg, .3, .02), (.36 * sg, .06, -.18), .075, .05).col(v).bone('pat' + S), ell((.4 * sg, .035, -.03), (.09, .035, .15)).col('#5a743c').bone('pat' + S), k=.05, h=.018, tris=360), Part(cap((.2 * sg, .26, .2), (.27 * sg, .05, .27), .07, .045).col(v).bone('av' + S), ell((.28 * sg, .03, .32), (.085, .03, .09)).col('#5a743c').bone('av' + S), k=.03, h=.018, tris=220)]
    P.append(Part(*[ell((np.sin(i * 2.4) * .2, .5 + .05 * np.cos(i * 2.4), -.12 - .13 * ((i * .37) % 1)), .045 + .015 * (i % 2)).col('#b48ad8', .4).bone('corps') for i in range(7)], k=.0, h=.017, tris=350)); return build('crapaud', B, P)

def orc(nom='pillard', peau='#7d9a5a', tissu='#6a4a3a', cuir='#7a5236', larg=1.12, s=1.0, arme='hache', gros=1.15, chef=False):
    B = squelette(s, larg); c = Corps(B)
    P = jambes(c, tissu, '#4f3a30', gros=gros, revers='#a89070', tris=900) + bras(c, peau, cuir, peau, gros=gros * 1.08, tris=1000) + torse(c, peau if not chef else '#6a3a34', larg=larg * 1.08, y=s, prof=1.2, jupe=(.3, .05, tissu), tris=1100, plis=.002) + ceinture(c, cuir, boucle='#c8b48a', y=s, larg=larg * 1.1, prof=1.15, sac=False)
    H = c['head'] + V(0, .105, .012); pk = hexc(peau)
    P.append(Part(ell(H + V(0, .015, -.01), (.105, .112, .11)).col(peau).bone('head'), ell(H + V(0, -.065, .035), (.095, .062, .085)).col(pk * .95).bone('head'), cap(H + V(-.06, .035, .088), H + V(.06, .035, .088), .024).col(pk * .85).bone('head').blend(.02), ell(H + V(0, -.012, .11), (.03, .024, .02)).col(pk * .9).bone('head').blend(.012), cap(H + V(0, -.03, -.02), c['neck'] + V(0, -.05, 0), .075, .1).col(peau).bone({'neck': .8, 'head': .2}),
                  *[path([H + V(.1 * g, .01, -.01), H + V(.17 * g, .045, -.035), H + V(.215 * g, .055, -.05)], [.03, .022, .004]).col(pk * .92).bone('head').blend(.01) for g in (1, -1)], k=.025, h=.0115, tris=1100))
    for g in (1, -1): P += [oeil(H + V(.044 * g, .008, .098), (.017, .012, .012), '#ff7a2a' if not chef else '#c04aff', 'head'), Part(path([H + V(.05 * g, -.075, .105), H + V(.058 * g, -.03, .128), H + V(.062 * g, .012, .125)], [.015, .013, .002]).col('#fff2d6').bone('head'), k=0, h=.0085, tris=90)]
    P.append(Part(path([H + V(-.045, -.07, .115), H + V(.045, -.07, .115)], .006).col('#2a1a18').bone('head'), k=0, h=.007, tris=60))
    if not chef: P.append(Part(*[path([H + V(0, .1 - .01 * i, .05 - i * .035), H + V(.0, .2 - .012 * i, .02 - i * .05)], [.032, .005]).col('#3a2420').bone('head') for i in range(5)], k=.02, h=.011, tris=280))
    a = c['armL']; P.append(Part(ell(a + V(.02, .03, 0), (.105, .08, .1)).col(cuir).bone({'armL': .6, 'chest': .4}), *[path([a + V(.03 + .03 * i, .08, -.04 + .04 * i), a + V(.06 + .04 * i, .18, -.05 + .05 * i)], [.022, .002]).col('#eadfc0').bone('armL').blend(.003) for i in range(3)], k=.01, h=.012, tris=420))
    P.append(Part(path([(-.17 * larg, 1.42 * s, .07), (-.02, 1.26 * s, .15), (.13 * larg, 1.06 * s, .11)], .026).col(cuir).bone('chest'), k=0, h=.012, tris=160))
    w = c['armeR']; u = V(0, 0, 1)
    if arme == 'hache':
        m = w + u * .55; P += [Part(cap(w - u * .2, w + u * .66, .017).col('#5a3a26').bone('armeR'), k=0, h=.0115, tris=140), Part(cyl(m + V(0, .13, 0), .15, .014, .004, (0, 0, 90)).col('#aab0bc').bone('armeR'), cyl(m + V(0, .33, 0), .15, .05, .004, (0, 0, 90)).col('#888').bone('armeR').cut(), cyl(m + V(0, .1, .17), .1, .05, .004, (0, 0, 90)).col('#888').bone('armeR').cut(), cyl(m + V(0, .1, -.17), .1, .05, .004, (0, 0, 90)).col('#888').bone('armeR').cut(), k=.0, h=.0105, tris=340)]
        P[-1] = Part(ell(m + V(0, .11, 0), (.02, .14, .13)).col(lambda p: np.where((p[:, 1] - m[1] > .185)[:, None], hexc('#e8ecf6'), hexc('#8a909e'))).bone('armeR'), box(m, (.03, .045, .045), .01).col('#6a6f7c').bone('armeR'), k=.01, h=.0105, tris=300)
    elif arme == 'baton':
        u = V(0, 0, 1); m = w + u * .8; P += [Part(path([w - u * .55, w, m], [.016, .02, .022]).col('#5a3a26').bone('armeR'), ell(m, (.07, .08, .075)).col('#efe2c4').bone('armeR'), *[path([m, m + V(.05 * g, .11, .03), m + V(.03 * g, .2, .0)], [.03, .02, .003]).col('#efe2c4').bone('armeR') for g in (1, -1)], k=.01, h=.012, tris=460), Part(ell(m + V(0, .0, .06), .038).col('#ffe04a', 1).bone('armeR'), k=0, h=.011, tris=120)]
        P += cape(c, '#8a5a2a', '#ffd45a', '#a8702f', y=s, larg=1.1, long=.9, ev=.3, nu=13, nv=8)
    elif arme == 'masse':
        m = w + u * .75; P += [Part(cap(w - u * .25, m, .024, .05).col('#6a4a30').bone('armeR'), ell(m, (.12, .12, .17)).col(strie('#7a5636', 20)).bone('armeR'), *[path([m + V(np.cos(q) * .09, np.sin(q) * .09, z), m + V(np.cos(q) * .19, np.sin(q) * .19, z + .02)], [.026, .003]).col('#d8d2c0').bone('armeR').blend(.003) for q in (0, 1.57, 3.14, 4.71) for z in (-.06, .06)], k=.02, h=.015, tris=620)]
    if chef:
        O, A = '#e8a83a', '#4a4050'
        P += cape(c, '#6a2030', O, '#8a2a3a', y=s, larg=1.25, long=1.1, ev=.4, dents=.1, z0=.05) + [Part(ell(H + V(0, .06, -.015), (.125, .11, .13)).col(A).bone('head'), box(H + V(0, -.06, 0), (.2, .095, .2), .01).col('#333').bone('head').cut(), *[path([H + V(.1 * g, .09, 0), H + V(.2 * g, .14, .02), H + V(.23 * g, .27, .07)], [.04, .032, .003]).col('#e6d8b4').bone('head').blend(.01) for g in (1, -1)], tor(H + V(0, .04, -.015), .118, .018).col(O).bone('head').blend(.004), k=.01, h=.012, tris=900)]
        P += [Part(ell((0, 1.32 * s, .03), (.2 * larg, .16, .15)).col(A).bone('chest'), ell((0, 1.32 * s, .17), (.055, .06, .03)).col('#c04aff', 1).bone('chest').blend(.002), k=.01, h=.014, tris=700, disp=lambda p: .008 * np.sin(p[:, 1] * 60))]
        for S, g in (('L', 1), ('R', -1)): a = c['arm' + S]; P.append(Part(ell(a + V(.02 * g, .04, 0), (.14, .11, .14)).col(A).bone({'arm' + S: .55, 'chest': .45}), *[path([a + V((.03 + .04 * i) * g, .11, -.06 + .05 * i), a + V((.08 + .06 * i) * g, .28, -.09 + .06 * i)], [.034, .003]).col(O).bone('arm' + S).blend(.004) for i in range(3)], k=.01, h=.0135, tris=620))
    return build(nom, B, P)

def chaman(): return orc('chaman', '#6f8f62', '#4a3a55', '#5a4a6a', larg=1.0, s=.95, arme='baton', gros=.95)
def ogre():
    B = squelette(1.0, 1.55); c = Corps(B); pk = '#c89a5a'; h = hexc(pk)
    P = jambes(c, '#5a4030', '#8a6a48', gros=1.6, revers='#b08a5a', tris=1000) + bras(c, pk, '#6a4a34', pk, gros=1.75, tris=1200)
    P += [Part(ell((0, 1.30, -.02), (.31, .22, .23)).col(pk).bone('chest'), ell((0, 1.05, .07), (.30, .26, .28)).col(grad('#d8b078', '#c89a5a', .85, 1.2)).bone('spine'), ell((0, .92, 0), (.26, .16, .22)).col('#6a4a34').bone('hips'), ell((0, 1.45, -.06), (.26, .12, .17)).col(pk).bone('chest'), k=.1, h=.02, tris=1500), Part(cyl((0, .82, .0), .3, .17, .02, r2=.27).col(strie('#7a5236', 16)).bone(lambda p: {'hips': .5 + 0 * p[:, 0], 'thighL': .5 * (p[:, 0] > 0), 'thighR': .5 * (p[:, 0] <= 0)}), k=0, h=.02, tris=500, disp=lambda p: .02 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 13))]
    H = c['head'] + V(0, .05, .08); P.append(Part(ell(H, (.115, .12, .12)).col(pk).bone('head'), ell(H + V(0, -.075, .03), (.13, .075, .11)).col(h * .95).bone('head'), cap(H + V(-.06, .03, .1), H + V(.06, .03, .1), .028).col(h * .8).bone('head').blend(.02), ell(H + V(0, -.02, .125), (.036, .03, .026)).col('#d08a6a').bone('head').blend(.01), cap(H + V(0, -.05, -.05), (0, 1.42, -.03), .12, .16).col(pk).bone('neck'), k=.03, h=.0145, tris=900))
    for g in (1, -1): P += [oeil(H + V(.047 * g, 0, .112), (.017, .013, .012), '#ff6a2a', 'head'), Part(path([H + V(.07 * g, -.09, .11), H + V(.08 * g, -.02, .15)], [.022, .003]).col('#fff2d6').bone('head'), k=0, h=.011, tris=90)]
    # cristaux d'ambre dans le dos
    P.append(Part(*[path([V(np.sin(i * 2.4) * .19, 1.36 - .06 * (i % 3), -.17), V(np.sin(i * 2.4) * .3, 1.62 - .1 * (i % 3), -.36 - .05 * (i % 2))], [.065, .004]).col('#ffae2e', .7).bone('chest') for i in range(8)], k=0, h=.017, tris=520))
    w = c['armeR']; u = V(0, 0, 1); P.append(Part(cap(w - u * .28, w + u * 1.02, .035, .12).col(strie('#6a4a30', 18)).bone('armeR'), *[path([w + u * (.6 + .16 * (i % 3)) + V(np.cos(i * 2.1) * .08, np.sin(i * 2.1) * .08, 0), w + u * (.6 + .16 * (i % 3)) + V(np.cos(i * 2.1) * .21, np.sin(i * 2.1) * .21, .03)], [.04, .004]).col('#ffae2e', .7).bone('armeR').blend(.003) for i in range(7)], k=.01, h=.0185, tris=800))
    return build('ogre', B, P)

def squelettem():
    B = squelette(.98, .98); c = Corps(B); O = '#e6dcc0'; o = hexc(O); P = []
    for S, g in (('L', 1), ('R', -1)):
        for a, b, r0, r1 in (('arm', 'fore', .026, .022), ('fore', 'hand', .024, .017), ('thigh', 'shin', .034, .028), ('shin', 'foot', .03, .022)):
            A, D = c[a + S], c[b + S]; P.append(Part(cap(A, D, r0 * .7, r1 * .7).col(O).bone(a + S), ell(A, r0 * 1.35).col(O).bone(a + S), ell(D, r1 * 1.5).col(o * .92).bone(a + S), k=.03, h=.011, tris=260))
        h, f = c['hand' + S], c['foot' + S]; P += [Part(ell(h + V(0, -.05, .012), (.032, .045, .042)).col(o * .95).bone('hand' + S), *[path([h + V(.02 * g, -.075, -.02 + i * .02), h + V(-.02 * g, -.09, -.02 + i * .02)], .011).col(O).bone('hand' + S).blend(.004) for i in range(4)], k=.01, h=.0085, tris=220), Part(ell(f + V(0, -.06, .05), (.04, .03, .1)).col(o * .9).bone('foot' + S), k=0, h=.013, tris=130)]
    P.append(Part(cap((0, .98, -.02), (0, 1.5, -.04), .03).col(o * .9).bone(lambda p: {'spine': (p[:, 1] < 1.22) * 1., 'chest': (p[:, 1] >= 1.22) * 1.}), ell((0, .95, 0), (.13, .065, .08)).col(O).bone('hips'), ell((0, .93, .05), (.05, .05, .08)).col(O).bone('hips').cut(), k=.02, h=.0125, tris=420, disp=lambda p: .007 * np.sin(p[:, 1] * 130)))
    P.append(Part(*[tor((0, 1.16 + i * .062, .0), .096 + .022 * np.sin(i * .75 + .5), .0135, (14, 0, 0), (1.1, 1, .9)).col(O).bone('chest') for i in range(5)], cap((0, 1.2, .1), (0, 1.42, .1), .017).col(O).bone('chest'), cap((-.19, 1.44, 0), (.19, 1.44, 0), .017).col(O).bone('chest'), k=.004, h=.0105, tris=1000))
    H = c['head'] + V(0, .105, .012); P.append(Part(ell(H + V(0, .025, -.012), (.094, .1, .105)).col(O).bone('head'), box(H + V(0, -.055, .035), (.052, .035, .052), .02).col(O).bone('head'), *[ell(H + V(.037 * g, .002, .088), (.026, .027, .03)).col('#241824').bone('head').cut().blend(.004) for g in (1, -1)], ell(H + V(0, -.034, .095), (.011, .016, .02)).col('#241824').bone('head').cut().blend(.002), box(H + V(0, -.066, .09), (.036, .003, .02), .002).col('#241824').bone('head').cut().blend(.002), k=.02, h=.009, tris=900))
    P += [oeil(H + V(.037 * g, .002, .075), (.013, .013, .011), '#7affc0', 'head') for g in (1, -1)]
    P.append(Part(ell(H + V(0, .05, -.015), (.106, .094, .115)).col('#6a7078').bone('head'), box(H + V(0, -.05, 0), (.2, .08, .2), .01).col('#333').bone('head').cut(), tor(H + V(0, .034, -.015), .106, .013).col('#8a6a4a').bone('head').blend(.003), k=.006, h=.011, tris=500))
    P.append(Part(cyl((0, .84, 0), .15, .12, .01, r2=.12).col('#5a4a5a').bone(lambda p: {'hips': .5 + 0 * p[:, 0], 'thighL': .5 * (p[:, 0] > 0), 'thighR': .5 * (p[:, 0] <= 0)}), cyl((0, .82, 0), .135, .14, .01, r2=.1).col('#222').bone('hips').cut(), k=0, h=.0125, tris=420, disp=lambda p: .012 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 11) + .025 * np.clip(.78 - p[:, 1], 0, 1) * 10 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 7)))
    w = c['armeR']; u = V(0, 0, 1); P += [Part(blade(w + u * .08, w + u * .78, .034, .012, .15, (1, 0, 0), .05).col(strie('#8a9088', 40, .3, 0)).bone('armeR'), k=0, h=.0095, tris=220), Part(cap(w - u * .08, w + u * .08, .016).col('#4a3428').bone('armeR'), cap(w + u * .08 + V(0, -.07, 0), w + u * .08 + V(0, .07, 0), .013).col('#7a6a4a').bone('armeR'), k=.004, h=.01, tris=160)]
    return build('squelette', B, P)

def golem(nom='golem', pierre='#a9c6e6', sombre='#6a86b8', coeur='#8ff0ff', s=1.0, larg=1.75, glace=True):
    B = squelette(s, larg); c = Corps(B); P = []; dp = lambda p: .028 * np.round(noise(p * 7) * 2.5) / 2.5 + .012 * noise(p * 22); cp = strie(pierre, 11, .16, 0, 5); cs = strie(sombre, 11, .16, 0, 5)
    P.append(Part(box((0, 1.36 * s, -.02), (.36, .24, .24), .1).col(cp).bone('chest'), box((0, 1.52 * s, -.06), (.3, .12, .2), .08).col(cp).bone('chest'), k=.05, h=.024, tris=1100, disp=dp)); P.append(Part(box((0, 1.06 * s, 0), (.2, .13, .16), .06).col(cs).bone('spine'), box((0, .93 * s, 0), (.25, .11, .19), .06).col(cp).bone('hips'), k=.04, h=.024, tris=500, disp=dp))
    for S, g in (('L', 1), ('R', -1)):
        a, f, h, t, k, q = [c[x + S] for x in ('arm', 'fore', 'hand', 'thigh', 'shin', 'foot')]
        P += [Part(box(a + V(.03 * g, .05, 0), (.17, .15, .17), .07, (0, 0, -18 * g)).col(cp).bone('arm' + S), cap(a, f, .1).col(cs).bone('arm' + S), k=.03, h=.024, tris=520, disp=dp), Part(cap(f, h, .11, .15).col(cp).bone('fore' + S), box(h + V(.0, -.07, .02), (.15, .14, .16), .06).col(cp).bone('hand' + S), k=.05, h=.024, tris=620, disp=dp),
              Part(cap(t, k, .13, .11).col(cs).bone('thigh' + S), k=0, h=.024, tris=260, disp=dp), Part(cap(k, q, .12, .14).col(cp).bone('shin' + S), box(q + V(0, -.04, .04), (.15, .065, .19), .04).col(cp).bone('foot' + S), k=.05, h=.024, tris=460, disp=dp)]
    H = c['head'] + V(0, .06, .06); P.append(Part(box(H, (.13, .12, .13), .05).col(cp).bone('head'), box(H + V(0, .055, .1), (.12, .03, .05), .02).col(cp).bone('head'), box(H + V(0, .0, .14), (.09, .025, .04), .01).col('#141a2a').bone('head').cut().blend(.006), k=.02, h=.017, tris=520, disp=lambda p: .5 * dp(p)))
    P += [oeil(H + V(.045 * g, .0, .108), (.024, .015, .014), coeur, 'head') for g in (1, -1)]
    P.append(Part(ell((0, 1.36 * s, .235), (.085, .1, .05)).col(coeur, 1).bone('chest'), k=0, h=.02, tris=160))
    if glace: P += [Part(*[path([V(.2 * np.sin(i * 2.4), 1.55 * s, -.12 - .02 * i), V(.42 * np.sin(i * 2.4), 1.92 * s - .08 * (i % 3), -.3)], [.075, .004]).col('#d8f6ff', .35).bone('chest') for i in range(8)], k=0, h=.02, tris=480), Part(*[path([c['arm' + S] + V(.1 * g, .14, .05 * j), c['arm' + S] + V(.24 * g, .36, .1 * j)], [.055, .004]).col('#d8f6ff', .35).bone('arm' + S) for S, g in (('L', 1), ('R', -1)) for j in (-1, 1)], k=0, h=.02, tris=260)]
    else:
        r = []
        for S, g in (('L', 1), ('R', -1)):
            a, f, h = c['arm' + S], c['fore' + S], c['hand' + S]; m = (f + h) / 2; r += [path([m + V(.06 * g, .1, .12), m + V(.0, .0, .155), m + V(.06 * g, -.08, .15)], .014).col(coeur, 1).bone('fore' + S), path([a + V(-.03 * g, .12, .16), a + V(.05 * g, .05, .18), a + V(-.03 * g, -.03, .16)], .014).col(coeur, 1).bone('arm' + S)]
        P.append(Part(*r, k=0, h=.0125, tris=600)); P.append(Part(*[box(V(.26 * g, 1.7 * s, -.12), (.05, .16, .05), .015, (12, 0, -14 * g)).col(cp).bone('chest') for g in (1, -1)], box(H + V(0, .16, -.02), (.05, .1, .05), .012).col('#e0b050').bone('head'), k=0, h=.02, tris=300, disp=lambda p: .4 * dp(p)))
    return build(nom, B, P)

def sylvarche():
    B = squelette(1.0, 1.35); c = Corps(B); ec = strie('#5c4433', 34, .3); cl = strie('#7a5b42', 34, .3); P = []; dp = lambda p: .018 * noise(p * V(30, 7, 30)) + .012 * np.sin(p[:, 0] * 60 + p[:, 2] * 60 + 6 * noise(p * 5))
    P.append(Part(ell((0, 1.34, 0), (.2, .22, .15)).col(cl).bone('chest'), ell((0, 1.08, 0), (.13, .2, .11)).col(ec).bone('spine'), ell((0, .9, 0), (.2, .16, .17)).col(ec).bone('hips'), k=.09, h=.0175, tris=1600, disp=dp))
    R = []
    for i in range(12): a = i * np.pi / 6; r = .28 + .13 * ((i * .618) % 1); R.append(path([V(np.sin(a) * .1, .85, np.cos(a) * .09), V(np.sin(a) * .17, .5, np.cos(a) * .16), V(np.sin(a) * .2, .2, np.cos(a) * .19), V(np.sin(a) * r, .02, np.cos(a) * r), V(np.sin(a + .3) * r * 1.6, -.02, np.cos(a + .3) * r * 1.6)], [.075, .07, .062, .045, .008]).col(ec).bone(lambda p: {'hips': np.clip(p[:, 1] / .5, 0, 1), 'thighL': (1 - np.clip(p[:, 1] / .5, 0, 1)) * (p[:, 0] > 0), 'thighR': (1 - np.clip(p[:, 1] / .5, 0, 1)) * (p[:, 0] <= 0)}))
    P.append(Part(*R, k=.05, h=.02, tris=2200, disp=dp))
    for S, g in (('L', 1), ('R', -1)):
        a, f, h = c['arm' + S], c['fore' + S], c['hand' + S]; h2 = h + (h - f) * .35; F_ = [cap(a, f, .075, .055).col(ec).bone('arm' + S), cap(f, h2, .055, .06).col(cl).bone('fore' + S)]
        for i in range(4): q = -.6 + i * .4; F_.append(path([h2, h2 + V(.05 * g + .02, -.12, .1 * q + .03), h2 + V(-.01 * g, -.27, .17 * q + .1)], [.032, .024, .004]).col(ec).bone('hand' + S))
        for i in range(4): m = a + (f - a) * (.2 + .22 * i); F_.append(path([m, m + V(.12 * g, .12 + .04 * i, -.06 * (i % 2)), m + V(.17 * g, .26 + .03 * i, -.1)], [.03, .018, .003]).col(ec).bone('arm' + S))
        P.append(Part(*F_, k=.035, h=.0155, tris=1300, disp=dp))
    H = c['head'] + V(0, .06, .03); P.append(Part(ell(H, (.095, .14, .1)).col(cl).bone('head'), cap(H - V(0, .05, .03), (0, 1.42, -.02), .06, .09).col(ec).bone('neck'), *[ell(H + V(.038 * g, .015, .092), (.024, .034, .025)).col('#1a0c18').bone('head').cut().blend(.006) for g in (1, -1)], ell(H + V(0, -.07, .09), (.028, .036, .025)).col('#1a0c18').bone('head').cut().blend(.006), k=.03, h=.0125, tris=1000, disp=lambda p: .6 * dp(p)))
    P += [oeil(H + V(.038 * g, .012, .075), (.016, .02, .014), '#ff4ad0', 'head') for g in (1, -1)]; P.append(oeil((0, 1.3, .135), (.055, .075, .04), '#ff4ad0', 'chest'))
    BR = []
    for i in range(9): a = -1.35 + i * .34; L = .42 + .12 * np.cos(i * 1.7); BR.append(path([H + V(np.sin(a) * .06, .08, -.03), H + V(np.sin(a) * .2, .1 + .16 * np.cos(a), -.06), H + V(np.sin(a * 1.1) * L, .12 + L * np.cos(a * .9), -.1 + .06 * np.sin(i * 2))], [.036, .026, .004]).col(ec).bone('head'))
    P.append(Part(*BR, k=.02, h=.0155, tris=1100, disp=lambda p: .5 * dp(p)))
    fe = lambda i: ('#c44a9a', '#8a3fb0', '#e874b0', '#5f8a3e')[i % 4]
    P.append(Part(*[ell(H + V(np.sin(-1.4 + i * .2) * (.34 + .1 * np.sin(i * 2.3)), .17 + np.cos(-1.4 + i * .2) * (.36 + .1 * np.cos(i * 1.9)), -.12 + .1 * np.sin(i * 2.4)), (.115, .085, .115)).col(strie(fe(i), 16, .25, 0, i)).bone('head') for i in range(15)], *[ell(c['arm' + S] + V(.17 * g, .26, -.04), (.13, .09, .12)).col(strie(fe(j), 16, .25, 0, j)).bone('arm' + S) for j, (S, g) in enumerate((('L', 1), ('R', -1)))], k=.02, h=.021, tris=2200, disp=lambda p: .03 * noise(p * 20)))
    return build('sylvarche', B, P)

def hydre():
    B = [('corps', None, (0, .8, -.5))]; NC = [(-.62, .1), (0, .25), (.62, .1)]; Q = {}
    for j, (x, z) in enumerate(NC):
        pts = [V(x * .5, 1.05, .1 + z), V(x * .95, 1.75, .35 + z), V(x * 1.5, 2.45, .25 + z), V(x * 1.75, 3.05, .45 + z), V(x * 1.8, 3.25, .95 + z)]; Q[j] = pts
        for i in range(4): B.append((f'n{j}{i}', 'corps' if i == 0 else f'n{j}{i-1}', tuple(pts[i])))
        B.append((f'm{j}', f'n{j}3', tuple(pts[3] + V(0, -.05, .12))))
    B += [('q0', 'corps', (0, .7, -1.4)), ('q1', 'q0', (0, .5, -2.2)), ('patL', 'corps', (.75, .7, .1)), ('patR', 'corps', (-.75, .7, .1))]
    vb = lambda p: hexc('#4f7f6a') * (1 + .22 * (np.sin(p[:, 0] * 22) * np.sin(p[:, 1] * 22 + p[:, 2] * 18) > .2)[:, None]); ve = '#c8c48a'; dp = lambda p: .02 * noise(p * 9) + .012 * noise(p * 24)
    P = [Part(ell((0, .85, -.5), (.95, .7, 1.15)).col(vb).bone('corps'), ell((0, .62, -.3), (.82, .55, 1.0)).col(ve).bone('corps'), ell((0, 1.05, .1), (.75, .45, .5)).col(vb).bone('corps'), path([(0, .75, -1.3), (0, .5, -2.1), (.25, .25, -2.9), (.7, .15, -3.5)], [.55, .36, .2, .02]).col(vb).bone(lambda p: {'corps': np.clip(1 + (p[:, 2] + 1.4) * 2, 0, 1), 'q0': np.clip(1 - np.abs(p[:, 2] + 1.8) / .5, 0, 1), 'q1': np.clip((-p[:, 2] - 1.8) / .5, 0, 1)}), k=.25, h=.055, tris=2200, disp=dp)]
    for j in range(3):
        pt = Q[j]; r = [.34, .25, .21, .2]
        def nb(p, j=j, pt=pt):
            d = np.stack([np.linalg.norm(p - (pt[i] + pt[i + 1]) / 2, axis=1) for i in range(4)], 1); w = np.exp(-(d - d.min(1, keepdims=True)) / .12); w /= w.sum(1, keepdims=True); return {f'n{j}{i}': w[:, i] for i in range(4)}
        P.append(Part(path([pt[0], pt[0] * .5 + pt[1] * .5 + V(0, 0, .06), pt[1], pt[1] * .5 + pt[2] * .5 + V(0, 0, .03), pt[2], pt[2] * .5 + pt[3] * .5 - V(0, 0, .03), pt[3]], [.34, .3, .26, .23, .21, .2, .2]).col(lambda p: np.where((np.sin(p[:, 1] * 30) > .92)[:, None], hexc('#2f5548'), vb(p))).bone(nb), k=.05, h=.038, tris=1200, disp=dp))
        a, b = pt[3], pt[4]; u = (b - a); hb = f'n{j}3'; P.append(Part(ell(a + V(0, .05, .08), (.25, .2, .28)).col(vb).bone(hb), ell(a + u * .8 + V(0, .0, 0), (.17, .12, .33)).col(vb).bone(hb), *[path([a + V(.12 * g, .2, .05), a + V(.22 * g, .42, -.18), a + V(.2 * g, .5, -.45)], [.07, .045, .004]).col('#e6dcb4').bone(hb).blend(.02) for g in (1, -1)], *[path([a + V(0, .22, -.05 - .13 * i), a + V(0, .42 - .03 * i, -.18 - .15 * i)], [.06, .004]).col('#8a4ad0', .5).bone(hb).blend(.01) for i in range(3)], k=.08, h=.027, tris=1300, disp=lambda p: .5 * dp(p)))
        P.append(Part(ell(a + u * .72 + V(0, -.19, 0), (.15, .06, .33)).col(ve).bone(f'm{j}'), ell(a + u * .75 + V(0, -.15, .02), (.1, .035, .26)).col('#a03a5a').bone(f'm{j}').blend(0), *[cap(a + u * (.75 + .16 * i) + V(.11 * g, -.15, 0), a + u * (.75 + .16 * i) + V(.115 * g, -.05, 0), .022, .003).col('#fff6e0').bone(f'm{j}').blend(0) for g in (1, -1) for i in range(3)], k=.03, h=.022, tris=520))
        P += [oeil(a + V(.19 * g, .1, .22), (.055, .05, .06), '#ffd23a' if j != 1 else '#ff5ad0', hb) for g in (1, -1)]; P.append(Part(*[cap(a + u * (.85 + .17 * i) + V(.12 * g, -.06, 0), a + u * (.85 + .17 * i) + V(.125 * g, -.19, .01), .026, .003).col('#fff6e0').bone(hb) for g in (1, -1) for i in range(3)], k=0, h=.016, tris=260))
    for S, g in (('L', 1), ('R', -1)): P.append(Part(cap((.7 * g, .75, .0), (.95 * g, .4, .35), .34, .2).col(vb).bone('pat' + S), cap((.95 * g, .4, .35), (.95 * g, .08, .45), .2, .17).col(vb).bone('pat' + S), ell((.97 * g, .07, .62), (.24, .09, .3)).col('#3f6a58').bone('pat' + S), *[cap((.97 * g + .13 * i, .07, .85), (.97 * g + .15 * i, .03, 1.02), .05, .006).col('#e6dcb4').bone('pat' + S).blend(.01) for i in (-1, 0, 1)], k=.1, h=.042, tris=700, disp=dp))
    P.append(Part(*[path([(0, 1.45 - .1 * i * .6, -.35 - .27 * i), (0, 1.75 - .12 * i, -.55 - .3 * i)], [.14 - .015 * i, .006]).col('#8a4ad0', .45).bone('corps' if i < 4 else 'q0') for i in range(6)], k=0, h=.035, tris=400)); return build('hydre', B, P, aoR=(.04, .1, .22, .4))

def morvaen():
    B = squelette(1.06, .98); c = Corps(B); N, Vi, A, Bl = '#1f1a38', '#6a3fd8', '#cfd6ee', '#7fd0ff'; y = 1.06; H = c['head'] + V(0, .105, .012)
    P = jambes(c, '#1a1630', '#3a3450', revers=A, tris=900) + bras(c, N, '#3a3458', '#2a2440', tris=1000) + torse(c, N, y=y, jupe=(.86, .2, lambda p: np.where((np.abs(np.sin(np.arctan2(p[:, 0], p[:, 2]) * 4)) > .93)[:, None] | (p[:, 1] < .24 + .05 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 9))[:, None], hexc(Vi), hexc(N))), tris=1800) + ceinture(c, '#4a3f70', boucle=A, y=y, sac=False)
    P += tete(c, '#c9c4dc', yeux=Bl, lum=1, cheveux='#e9ecfb', coupe='long', sourcil='#b8bcd8', oreille='non', humeur=1.6, bouche='#5a4a70') + cape(c, N, Vi, '#4a2aa8', y=y, larg=1.15, long=1.22, ev=.46, dents=.14, z0=.03)
    # couronne en croissant et couronne de pointes
    K = [path([H + V(np.cos(a) * .3, .27 + np.sin(a) * .3, -.13) for a in np.linspace(-.85, np.pi + .85, 17)], [.004 + .042 * np.sin(np.pi * i / 16) for i in range(17)]).col(A, .35).bone('head')]; P.append(Part(*K, k=0, h=.012, tris=700)); P.append(Part(tor(H + V(0, .07, -.01), .108, .013, (6, 0, 0)).col(A).bone('head'), *[path([H + V(np.sin(a) * .108, .075, np.cos(a) * .108 - .01), H + V(np.sin(a) * .13, .16 + .05 * np.cos(a), np.cos(a) * .13 - .01)], [.017, .002]).col(A).bone('head') for a in np.linspace(-1.9, 1.9, 9)], k=.004, h=.0085, tris=700))
    for S, g in (('L', 1), ('R', -1)): a = c['arm' + S]; P.append(Part(ell(a + V(.02 * g, .035, 0), (.11, .075, .115)).col('#4a4470').bone({'arm' + S: .55, 'chest': .45}), *[path([a + V((.02 + .05 * i) * g, .08, -.02), a + V((.1 + .09 * i) * g, .26 - .05 * i, -.06)], [.035, .003]).col(A).bone('arm' + S).blend(.004) for i in range(3)], k=.008, h=.0115, tris=560))
    P.append(Part(ell((0, 1.38 * y, .115), (.05, .07, .025)).col(Bl, 1).bone('chest'), k=0, h=.011, tris=140)); w = c['armeR']; u = V(0, 0, 1); a = w + u * .12
    P += [Part(blade(a, a + u * 1.25, .06, .02, .3, (1, 0, 0), .16).col('#2a2450').bone('armeR'), k=0, h=.0115, tris=420), Part(blade(a + u * .05, a + u * 1.1, .02, .026, .2, (1, 0, 0), .13).col(Bl, 1).bone('armeR'), k=0, h=.009, tris=300), Part(cap(w - u * .12, a, .016).col('#4a3f70').bone('armeR'), path([a + V(0, -.17, .1), a + V(0, -.08, 0), a + V(0, .08, 0), a + V(0, .17, .1)], [.004, .022, .022, .004]).col(A).bone('armeR'), k=.004, h=.0095, tris=360)]
    return build('morvaen', B, P)

def tous(): return [champignon(), lapin(), follet(), ours(), cerf(), loup(), crapaud(), orc(), chaman(), ogre(), squelettem(), golem(), sylvarche(), orc('gharok', '#8a5a4a', '#4a2a30', '#5a3a34', larg=1.35, s=1.0, arme='masse', gros=1.35, chef=True), hydre(), golem('colosse', '#8a93a8', '#5a6278', '#58c8ff', larg=1.9, glace=False), morvaen()]
if __name__ == '__main__':
    import sys
    M = tous(); 
    for i in range(0, len(M), 5): preview(M[i:i + 5], sys.argv[1] + f'_{i//5}.png', W=300, H=300, views=(25, 90, 200))
