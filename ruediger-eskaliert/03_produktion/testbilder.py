"""Rendert von jeder Einstellung einer Folge ein bis zwei Testbilder. Aufruf: python testbilder.py <Folge> <Ordner> [Höhe] [Teil/Teile] [Namen]"""
import sys, importlib, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent/'blender'))
f, aus = sys.argv[1], sys.argv[2]; h = sys.argv[3] if len(sys.argv) > 3 else '480'; k, n = map(int, (sys.argv[4] if len(sys.argv) > 4 else '0/1').split('/')); nur = sys.argv[5].split(',') if len(sys.argv) > 5 else None
m = importlib.import_module('folge_'+f.zfill(2)); import werkzeug as r, traceback
for i, s in enumerate(m.SCHNITTE):
    if i % n != k or nur and s[0] not in nur or s[0][0] == 'K' and not nur: continue
    L = [int((s[1]+(s[2]-s[1])*q)*24) for q in ((.35,.8) if s[2]-s[1] > 1.6 else (.6,))]; sys.argv = ['x', aus, h, '6', '1', ','.join(map(str, L))]
    try: r.haupt(m.SCHNITTE)
    except Exception: print('FEHLER', s[0], traceback.format_exc().splitlines()[-3:], flush=True)
