"""Aufruf: python standbilder.py <Motiv: ganz|gesicht|knopf> <Ausgabe.png> [Höhe] [Samples]"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bausteine import *
motiv, aus = sys.argv[1:3]; h = int(sys.argv[3]) if len(sys.argv) > 3 else 1920; n = int(sys.argv[4]) if len(sys.argv) > 4 else 48
neu(); vorgarten(); licht_tag()
if motiv == 'ganz':
    ruediger(1, .15, arm_r=((.40,0,1.24),(.62,-.02,1.08),(.80,-.02,1.10))); tonne((1.22,.05,.04)); taube((1.12,.02,1.255), -.5)
    kamera((.05,-5.6,1.15), (.42,0,1.30), 37, 2.0, (0,-.4,1.8))
elif motiv == 'gesicht':
    ruediger(3, .55, brauen=.12, blick=(0,-.1))
    kamera((-.35,-2.55,1.72), (.02,0,1.80), 44, 1.6, (-.1,-.45,1.9))
else:
    ruediger(4, .7, arm_r=((.40,0,1.24),(.58,-.34,.98),(.31,-.60,1.05)))
    kamera((-.22,-1.75,1.12), (.02,-.4,1.02), 50, 1.4, (0,-.45,.96))
rendern(str(pathlib.Path(aus).resolve()), h, n)
