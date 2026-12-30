"""Refait tous les modèles : python3 tools/art/fabriquer.py"""
import os, sys
ici = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ici); A = os.path.join(ici, '..', '..', 'assets')
from sdf import pack
import humains, creatures
pack([humains.porteur(), humains.sylwen(), humains.brann(), humains.ignara()] + humains.habitants(), A + '/heros.awm')
pack(creatures.tous(), A + '/creatures.awm')
import decors
pack(decors.tous(), A + '/decors.awm')
