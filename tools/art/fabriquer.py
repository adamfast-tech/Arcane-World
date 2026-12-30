"""Refait tous les modèles, en parallèle : python3 tools/art/fabriquer.py [heros|creatures|decors|objets …]"""
import os, sys, runpy
from concurrent.futures import ProcessPoolExecutor
ici = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ici); A = os.path.join(ici, '..', '..', 'assets')
HEROS = ['epeiste', 'necromancien', 'clerc', 'berserker', 'archer', 'chevalier', 'mage']
def un(n): import humains; return humains.TOUS[n]()
def lot(n):
    from sdf import pack
    if n == 'creatures': import creatures as m
    elif n == 'decors': import decors as m
    else: import objets as m
    pack(m.tous(), f'{A}/{n}.awm')
if __name__ == '__main__':
    q = sys.argv[1:] or ['heros', 'creatures', 'decors', 'objets']
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        h = [ex.submit(un, n) for n in HEROS] if 'heros' in q else []; r = [ex.submit(lot, n) for n in q if n != 'heros']
        if h:
            from sdf import pack
            import humains; pack([f.result() for f in h] + humains.habitants(), A + '/heros.awm')
        for f in r: f.result()
