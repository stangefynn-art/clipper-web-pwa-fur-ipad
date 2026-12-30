"""Zeichnet Ort, Uhrzeit und Untertitel für alle Folgen (durchsichtige Bilder, 1080x1920).
Aufruf: python einblendungen_serie.py <Folge> <untertitel.json oder -> <Ausgabeordner> [Teil/Teile] [Bildliste]"""
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from einblendungen import *
import einblendungen, plan
f = plan.folge(sys.argv[1]); U = plan.untertitel(f) if sys.argv[2] == '-' else json.load(open(sys.argv[2], encoding='utf-8')); L = f['schnitt']; ST = []
for n, (a, b) in L.items():
    if n not in f['ort']: continue
    s = (f['ort'][n], plan.uhr(f, n))
    if ST and ST[-1][2:] == s and abs(ST[-1][1]-a) < .01: ST[-1] = (ST[-1][0], b)+s
    else: ST.append((a, b)+s)
einblendungen.WEG = [(L[n][0]+(2.3 if n == '01' else 0), L[n][1], a, b) for n, (a, b) in f['weg'].items()]
ENDEN = {z.split()[-1] for z in f['zeilen']}|{'gleich.'}
def bild(t):
    im = Image.new('RGBA', (W,H))
    for a, b, ort, uhr in ST:
        if a <= t < b: q = t-a; k = 1+.9*max(0, 1-q/.13); s = stempel(ort, uhr, 0); br = min(1, 960/s.width); lege(im, s, 40+s.width*br/2+4*math.sin(q*60)*math.exp(-q*14), 250, k*br, 2.5, min(1, q/.05+.2)); break
    q = weg(t)
    if q: g = F(46); w = int(g.getlength(q[0])); d = ImageDraw.Draw(im); d.rounded_rectangle((52,328,52+w+44,408), 20, fill=(20,125,95) if q[1] else OR, outline=AU, width=6); d.text((74+w/2,367), q[0], font=g, fill=CR, anchor='mm', stroke_width=3, stroke_fill=AU)
    if f['nr'] == 1 and FOTO and 2.62 <= t-L['05'][0] < L['05'][1]-L['05'][0]: q = min(1, (t-L['05'][0]-2.62)/.12); lege(im, FOTO, 640, 720, .75+.25*q, 7-4*q)
    for i, (a, b, w) in enumerate(U):
        if a <= t < b:
            gl = w == 'gleich.'; ham = any(U[j][2] == 'gleich.' for j in range(i, min(len(U), i+4))) and w in ('Das','ham','wa','gleich.'); v = gl or ham or w in ENDEN; q = min(1, (t-a)/.09); s = .72+.40*q-.12*max(0, min(1, (t-a-.09)/.08)); g = 205 if gl else 178 if ham else 164 if v else 142; g = min(g, 142*960/max(1, F(142).getlength(w))); x = 540+(8*math.sin(t*90) if gl and t-a < .5 else 0); txt(ImageDraw.Draw(im), (x,1400), w, F(g*s), OR if v else CR, 17); break
    return im
if __name__ == '__main__':
    aus = Path(sys.argv[3]); aus.mkdir(parents=True, exist_ok=True); k, n = map(int, (sys.argv[4] if len(sys.argv) > 4 else '0/1').split('/')); B = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else range(int(f['dauer']*FPS))
    for i in B:
        if len(sys.argv) > 5 or i % n == k: bild(i/FPS).save(aus/f'{i:05d}.png', compress_level=1)
