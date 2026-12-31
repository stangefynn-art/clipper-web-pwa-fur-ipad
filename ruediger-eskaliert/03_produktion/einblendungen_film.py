"""Ort, Uhr, Abstand zur Straße, Blitzerfoto und Untertitel für Folge 1 (neuer Look).
Aufruf: python einblendungen_film.py <plan.json> <Ausgabe> [Teil/Teile] [Bildliste]"""
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from einblendungen import *
P = json.load(open(sys.argv[1])); L = {n:(a,b) for n,a,b in P['schnitt']}; H = Path(__file__).parent; FO = Image.open(H/'blitzfoto_247.png').convert('RGBA')
ORT = [('start','rad','VORGARTEN','07:58'),('gaerten','gaerten','NACHBARSCHAFT','07:58'),('blitz','blitz','INNENSTADT','07:58'),('pause','pause','MÜLLABFUHR','07:58'),('schanze','schanze','SKISCHANZE','07:59'),('wolke','wolke','ÜBER BREMEN','07:59'),('leiter','leiter','BREMEN','07:59'),('flug','flug','REIHE ZWÖLF','07:59'),('tritt','tritt','WOLKE','07:59'),('nordsee','nordsee','NORDSEE','07:59'),('russland','russland','SIBIRIEN','07:59'),('welle','welle','INNENSTADT','07:59'),('wal','ende','VORGARTEN','08:00')]
WEG_ = {'start':(3,3),'gaerten':(3,420),'blitz':(420,9500),'schanze':(9500,13500),'wolke':(13500,120000),'nordsee':(120000,6200000),'welle':(6200000,40),'wal':(0,0)}
def meter(t):
    for n,(v0,v1) in WEG_.items():
        a, b = L[n]; a += 2.2 if n == 'start' else 0
        if a <= t < b:
            u = min(1, max(0, (t-a-.1)/(1.3 if v1 > v0 else b-a-.4))); v = v1 if u >= 1 or v0 == v1 else math.exp(math.log(v0)+(math.log(v1)-math.log(v0))*(1-(1-u)**2)); return 'BIS ZUR STRASSE: '+(f'{v/1e3:,.0f} km'.replace(',','.') if v >= 1000 else f'{v:.0f} m'), v0 == 0
ENDE = {s.split()[-1] for *_,s in P['saetze']}; HAM = [(a,b+.25) for *_,a,b,s in P['saetze'] if s == 'R']; tf = [q[1] for q in P['saetze'] if q[0] == 'blitz'][0]+.62
def bild(t):
    im = Image.new('RGBA', (W,H_))
    for v,n,ort,uhr in ORT:
        a, b = L[v][0], L[n][1]
        if a <= t < b: q = t-a; s = stempel(ort,uhr,0); br = min(1,960/s.width); k = 1+.9*max(0,1-q/.13); lege(im, s, 40+s.width*br/2+4*math.sin(q*60)*math.exp(-q*14), 250, k*br, 2.5, min(1,q/.05+.2)); break
    q = meter(t)
    if q: f = F(46); w = int(f.getlength(q[0])); d = ImageDraw.Draw(im); d.rounded_rectangle((52,328,52+w+44,408), 20, fill=(20,125,95) if q[1] else OR, outline=AU, width=6); d.text((74+w/2,367), q[0], font=f, fill=CR, anchor='mm', stroke_width=3, stroke_fill=AU)
    if tf <= t < L['blitz'][1]:
        if t < tf+.22: im = Image.alpha_composite(im, Image.new('RGBA', (W,H_), (255,250,240,int(250*(1-(t-tf)/.22)))))
        if t >= tf+.16: q = min(1,(t-tf-.16)/.12); lege(im, FO, 560, 830, .7+.3*q, 7-4*q)
    for a,b,w in P['worte']:
        if a <= t < b:
            ham = any(x-.05 <= t < y for x,y in HAM); v = ham or w in ENDE; q = min(1,(t-a)/.09); s = .72+.40*q-.12*max(0,min(1,(t-a-.09)/.08)); g = 210 if ham and w == 'gleich.' else 178 if ham else 164 if v else 142; g = min(g, 142*960/max(1,F(142).getlength(w))); x = 540+(8*math.sin(t*90) if ham and w == 'gleich.' and t-a < .5 else 0); txt(ImageDraw.Draw(im), (x,1465), w, F(g*s), OR if v else CR, 17); break
    for n,st in (('nordsee',.55),):
        t0 = L[n][0]+.50
        if t0 <= t < t0+.14: im = Image.alpha_composite(im, Image.new('RGBA', (W,H_), (255,246,228,int(255*st*(1-(t-t0)/.14)))))
    return im
H_ = 1920
if __name__ == '__main__':
    aus = Path(sys.argv[2]); aus.mkdir(parents=True, exist_ok=True); k,n = map(int,(sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); B = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else [i for i in range(int(P['dauer']*FPS+1e-6)) if i%n == k]
    for i in B: bild(i/FPS).save(aus/f'{i:05d}.png', compress_level=1)
