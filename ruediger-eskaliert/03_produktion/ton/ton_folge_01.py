"""Mischt den Ton von Folge 1. Aufruf: python ton_folge_01.py <Ordner mit Sprecher-wavs> <Musik.wav oder -> <aus.wav> <untertitel.json>
Alle Geräusche werden hier erzeugt, es gibt keine fremden Samples."""
import sys, wave, json, subprocess, numpy as np
from pathlib import Path
R = 44100; T = lambda b: 0 if b == 0 else .36+.47263*b; ENDE = T(126); N = int(ENDE*R); rng = np.random.default_rng(3)
Q = Path(sys.argv[1])
def lade(p):
    w = wave.open(str(p)); a = np.frombuffer(w.readframes(-1), np.int16).reshape(-1, w.getnchannels()).mean(1)/32768; r = w.getframerate()
    return a, r
def auf(a, r): return np.interp(np.arange(int(len(a)*R/r))*r/R, np.arange(len(a)), a)
ZEITEN = json.load(open(Q/'zeiten.json'))
def zeile(name, tonhoehe=1, tempo=1):
    """Lädt die beste Aufnahme. Tonhöhe und Tempo ändert Rubber Band, ohne die Stimme zu zerhacken."""
    e = ZEITEN[name]; q = Q/e.get('datei', 'erzaehler.wav'); a = f'aresample={R}' + (f',rubberband=pitch={tonhoehe}:tempo={tempo}:formant=shifted' if (tonhoehe, tempo) != (1, 1) else '')
    y = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(q),'-af',a,'-ac','1','-f','s16le','-'], capture_output=True, check=True).stdout, np.int16)/32768
    v = max(0, e['von']/tempo-.06); y = y[int(v*R):int((e['bis']/tempo+.10)*R)].copy(); f = int(.02*R); y[:f] *= np.linspace(0,1,f); y[-3*f:] *= np.linspace(1,0,3*f)
    return y*.13/np.sqrt((y[np.abs(y) > .05*np.abs(y).max()]**2).mean()), [[x/tempo-v, z/tempo-v] for x, z in e['worte']], e['text'].split()
stimme, sfx, mus = np.zeros(N), np.zeros(N), np.zeros(N)
def dazu(spur, x, t, g=1):
    i = int(t*R)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N-i)]; spur[i:i+len(x)] += x*g
# --- Sprecher und Untertitelzeiten
c0 = 5.74; ANZEIGE = {'Zweihundert.':'200!','zweitausendneun.':'2009.','neunhundert.':'900.','Komma':'','fünf.':'9,5!','neun':''}
# Der Erzähler: jede Zeile startet an ihrer Stelle im Schnitt. Passt sie nicht, wird sie höchstens um 15 Prozent beschleunigt.
U = []; frei = 0
for n, e in ZEITEN.items():
    d = e['bis']-e['von']; t = max(e['start'], frei); tempo = min(1.15, max(1, d/(e['ende']-t))); y, W, text = zeile(n, 1, round(tempo, 3)); dazu(stimme, y, t); frei = t+W[-1][1]+.08; print(n, round(t,2), round(t+W[-1][1],2), 'Grenze', e['ende'], 'Tempo', round(tempo,2))
    for i, w in enumerate(text):
        if ANZEIGE.get(w, w) == '': continue
        U.append([round(t+W[i][0],3), round(t+(W[i+1][0] if i+1 < len(W) and W[i+1][0]-W[i][1] < .35 else W[i][1]+.16),3), ANZEIGE.get(w, w)])
# --- Geräusche
z = lambda s: np.arange(int(s*R))/R
def rausch(s, lo, hi): x = np.fft.rfft(rng.normal(size=int(s*R))); f = np.fft.rfftfreq(int(s*R), 1/R); x *= ((f > lo) & (f < hi)); y = np.fft.irfft(x, int(s*R)); return y/np.abs(y).max()
def hk(x, an=.005, ab=8): t = np.arange(len(x))/R; return x*np.minimum(1, t/an)*np.exp(-t*ab)
def sweep(s, f0, f1): t = z(s); return np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/2/s))
def wusch(s, lo=300, hi=5000): x = rausch(s, lo, hi); return x*np.sin(np.pi*np.linspace(0,1,len(x)))**2
def plus(a, b):
    n = max(len(a), len(b)); return np.pad(a, (0,n-len(a)))+np.pad(b, (0,n-len(b)))
def knall(g=1): return plus(hk(rausch(.9, 20, 900), .002, 6)*.9, hk(sweep(.7, 130, 32), .002, 5))
plopp = lambda: plus(hk(sweep(.16, 190, 900), .002, 20)*.9, hk(sweep(.30, 95, 45), .002, 11)*.8)
def holz(): return plus(hk(rausch(.25, 300, 3800), .001, 20), hk(sweep(.12, 420, 190), .001, 26))
def klack(f=1500): return plus(hk(sweep(.05, f, f*.7), .0005, 75), .6*hk(rausch(.03, 2000, 9000), .0005, 120))
def glocke(f=523, s=1.6): t = z(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*d) for k,a,d in ((1,1,2.2),(2.01,.6,3),(2.76,.45,4),(5.4,.2,7)))
def vogel(): return np.concatenate([hk(sweep(.07, a, b), .008, 14) if i%2==0 else np.zeros(int(.05*R)) for i,(a,b) in enumerate(((3200,4300),(0,0),(4200,3300),(0,0),(3300,4600)))])
def feuer(s): g = np.arange(0, s+.06, .03); x = rausch(s, 60, 1600)*(1+.5*np.interp(z(s), g, rng.random(len(g)))); return x*np.minimum(1, z(s)/.05)*np.minimum(1, (s-z(s))/.15)
stempel = lambda: hk(rausch(.12, 80, 2500), .001, 32)+hk(sweep(.12, 160, 70), .001, 24)
def quietsch(s, f=1100): t = z(s); return np.sin(2*np.pi*(f*t+40*np.sin(2*np.pi*13*t)/13))*np.sin(np.pi*t/s)
def schritte(a, b, takt, g=.16):
    for t in np.arange(a, b, takt): dazu(sfx, hk(rausch(.07, 150, 1500), .001, 45), t, g*rng.uniform(.8,1.1))
for t in (.3,.9,46.9,47.3,48.7,49.3): dazu(sfx, vogel(), t, .10)
dazu(sfx, knall(), .0, .35); schritte(.05,1.6,.145); dazu(sfx, holz(), 1.61, .5)
for i in range(4): dazu(sfx, klack(2100), 2.3+.47263*i*1.0, .25); dazu(sfx, klack(1700), 2.3+.47263*(i+.5), .18)
dazu(sfx, wusch(.3), 2.15, .5); dazu(sfx, stempel(), 2.42, .8)
for i in range(2): dazu(sfx, quietsch(.24, 1250+90*i), 4.14+.43*i, .16); dazu(sfx, hk(rausch(.2, 200, 1500), .01, 9), 4.14+.43*i, .3)
for t in (c0+.04, c0+.36, c0+.74): dazu(sfx, wusch(.16, 200, 3000), t-.05, .5); dazu(sfx, hk(sweep(.25, 85, 45), .002, 10), t, .5)
for b, d in ((14,.47),(21,.95),(39,.95),(67,.95),(85,.95)): dazu(sfx, plopp(), T(b)+d*.52, .95); dazu(sfx, wusch(d*.45, 500, 2600), T(b), .16)
dazu(sfx, wusch(.42, 200, 6000), T(15)-.36, .5); dazu(sfx, knall(), T(15), .9); dazu(sfx, feuer(T(21)-T(15)), T(15), .30)
for y in (5.5,14,23,32): t = T(15)+(y+1.2)/15; dazu(sfx, holz(), t, .8); dazu(sfx, holz(), t+.05, .45); dazu(sfx, knall(), t, .35)
schritte(T(15), T(21), .12); dazu(sfx, feuer(T(30)-T(23)), T(23), .28); schritte(T(23), T(30), .114, .22)
dazu(sfx, klack(2600), T(23)+2.38, .9); dazu(sfx, hk(rausch(.5, 1500, 9000), .002, 9), T(23)+2.4, .5); dazu(sfx, sweep(.5, 5200, 7600)*np.linspace(0,1,int(.5*R))**2, T(23)+2.75, .05)
for i in range(6): dazu(sfx, wusch(.4, 150, 2200), T(23)+.25+.5*i, .35)
for i in range(12): dazu(sfx, hk(rausch(.09, 700, 2600), .01, 28), T(30)+.12+i*.34, .07)   # Kauen
dazu(sfx, feuer(1.1)*np.sin(np.pi*np.linspace(0,1,int(1.1*R)))**2, T(30)+.95, .5); schritte(T(30)+1.65, T(30)+2.7, .12, .13)
dazu(sfx, feuer(1.9), T(41), .35); dazu(sfx, wusch(1.1, 600, 7000), T(41), .55); dazu(sfx, sweep(1.0, 160, 700)*np.linspace(.1,1,R), T(41), .12); dazu(sfx, knall(), T(41)+1.02, .7); dazu(sfx, wusch(.8, 200, 5000), T(41)+1.05, .7)
for i in range(3): dazu(sfx, holz(), T(45)+.60+.14*i+.22*(i==2), .6)
x = rausch(1.1, 300, 3200); dazu(sfx, x*(.5+.5*rng.random(len(x)))*np.sin(np.pi*np.linspace(0,1,len(x))), T(45)+.75, .22)   # Publikum
dazu(sfx, feuer(1.9), T(49), .35); dazu(sfx, sweep(.75, 180, 900)*np.linspace(.1,1,int(.75*R)), T(49)+.05, .12); dazu(sfx, knall(), T(49)+.76, .8)
for i in range(5): dazu(sfx, hk(sweep(.14, 240-20*i, 150), .003, 14), T(49)+.78+.14*i, .3/(1+i*.4))   # gefedertes Wackeln
t = T(53)+.02; d = .12
while t < T(59)-.1: dazu(sfx, klack(1100+500*(t-T(53))), t, .38); t += d; d = max(.028, d*.955)
dazu(sfx, wusch(1.5, 150, 3500), T(53)+1.3, .4)
x = rausch(T(67)-T(59), 40, 380); dazu(sfx, x*np.minimum(1, z(len(x)/R)/.1), T(59), .22); dazu(sfx, glocke(880, .9), T(59)+.12, .10); dazu(sfx, glocke(660, 1.1), T(59)+.42, .10)   # Kabine
for t in np.arange(T(59)+.45, T(59)+1.1, .12): dazu(sfx, klack(900), t, .12)
for t in np.arange(T(59)+2.15, T(59)+2.7, .09): dazu(sfx, klack(1100), t, .12)
dazu(sfx, hk(rausch(.45, 300, 1800), .1, 4)*np.sign(np.sin(2*np.pi*27*z(.45))), T(59)+3.1, .16)   # Schlürfen
dazu(sfx, knall(), T(69)+.45, .75); dazu(sfx, sweep(1.35, 1500, 260)*np.linspace(1,.3,int(1.35*R)), T(69)+.55, .14); dazu(sfx, feuer(1.3), T(69)+.55, .28)
dazu(sfx, sweep(.46, 1500, 300), T(73), .16); dazu(sfx, knall(), T(73)+.46, 1.0); dazu(sfx, hk(rausch(1.5, 150, 6000), .01, 2.4), T(73)+.47, .75)
x = rausch(3.2, 250, 2600); dazu(sfx, x*(.45+.55*np.sin(np.linspace(0,9,len(x)))**2)*np.minimum(1,(3.2-z(3.2))/1.9), T(77), .15); dazu(sfx, wusch(.9, 300, 3800), T(77)+.5, .35); dazu(sfx, holz(), T(77)+1.32, .35)
for i in range(6): dazu(sfx, hk(rausch(.05, 400, 2500), .001, 50), T(77)+1.05+i*.35, .10)
for i in range(9): dazu(sfx, hk(rausch(.055, 2600, 8000), .01, 25), T(77)+2.26+i*.10, .12)
x = rausch(T(98)-T(87)+.3, 40, 900); dazu(sfx, x*np.linspace(.25,1,len(x))**1.2*(1+.25*np.sin(np.linspace(0,26,len(x)))), T(87), .75); x = rausch(T(98)-T(87)+.3, 1500, 8000); dazu(sfx, x*np.linspace(.1,1,len(x))**1.8, T(87), .24)
dazu(sfx, knall(), T(98)-.05, .9); dazu(sfx, hk(rausch(1.2, 300, 7000), .005, 3.2), T(98)-.05, .5)
for i in range(7): dazu(sfx, hk(sweep(.06, 500+rng.integers(0,500), 1300), .003, 40), T(98)+.7+i*.21, .07)   # Tropfen
for i in range(5): dazu(sfx, hk(rausch(.05, 300, 1800), .001, 50), T(98)+.35+i*.15, .12)   # Fisch zappelt
dazu(sfx, stempel(), T(98)+.13, 1.0)
for i in range(4): dazu(sfx, glocke(392, 1.8), T(98)+.2+i*.42, .13)
for i in range(3): dazu(sfx, hk(rausch(.08, 900, 5000), .002, 30), T(98)+1.06+.14*i, .28)
x = rausch(1.0, 40, 320); dazu(sfx, x*np.sin(np.pi*np.linspace(0,1,len(x))), T(102), .6); dazu(sfx, quietsch(.4, 1500), T(102)+.42, .07); dazu(sfx, hk(rausch(.8, 1800, 9000), .02, 5), T(102)+.84, .32)
x = rausch(1.5, 40, 420); dazu(sfx, x*np.sin(np.pi*np.linspace(0,1,len(x))), T(102)+2.85, .8); dazu(sfx, hk(sweep(.5, 520, 130), .02, 4), T(102)+2.5, .10)
for t in np.arange(T(111)+.02, T(118)-.1, .074): dazu(sfx, klack(rng.integers(1700,2600)), t, .10*rng.uniform(.5,1))
dazu(sfx, hk(rausch(.12, 500, 3000), .004, 28), T(111)+3.0, .16)
dazu(sfx, wusch(.5, 200, 5000), T(118)-.4, .45); dazu(sfx, knall(), T(118), .5); dazu(sfx, feuer(1.6), T(118), .16); dazu(sfx, stempel(), T(118)+1.36, .9); schritte(T(118)+2.75, ENDE, .1, .2)
for b in (41,59,77,87,102,111): dazu(sfx, stempel(), T(b)+.05, .35)
# --- Musik: auf Takt geschnitten, zweiter Drop auf den Cliffhanger
if sys.argv[2] != '-':
    m, r = lade(sys.argv[2]); m = auf(m, r) if r != R else m
    def teil(a, b, q):
        i, j = int(a*R), min(N, int(b*R)); k = int(q*R); s = m[k:k+j-i].copy(); f = int(.006*R); s[:f] *= np.linspace(0,1,f); s[-f:] *= np.linspace(1,0,f); mus[i:i+len(s)] += s
    teil(0, T(65), 0); teil(T(65), T(98), T(73)); teil(T(118)-T(15)+.0, ENDE, 0)
    def dumpf(a, b, fg):
        i, j = int(a*R), int(b*R); X = np.fft.rfft(mus[i:j]); f = np.fft.rfftfreq(j-i, 1/R); X *= 1/(1+(f/fg)**4); mus[i:j] = np.fft.irfft(X, j-i)*1.15
    dumpf(T(30), T(39), 260); dumpf(T(59), T(67), 420); dumpf(T(77), T(85), 420); dumpf(T(111), T(118), 320); mus[int(T(111)*R):int(T(118)*R)] *= .6; dumpf(T(98), T(111), 900)
    mus *= .062/np.sqrt((mus[int(8*R):int(14*R)]**2).mean())
    h = np.sqrt(np.convolve(stimme**2, np.ones(4410)/4410, 'same')); mus *= 1-.50*np.minimum(1, h/.05); mus[-int(.25*R):] *= np.linspace(1,0,int(.25*R))
mix = stimme*1.75+sfx*.21+mus; mix = np.tanh(mix*1.15)/1.05
w = wave.open(sys.argv[3], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(mix,-1,1)*32000).astype(np.int16).tobytes()); w.close()
json.dump(sorted(U), open(sys.argv[4], 'w'), ensure_ascii=False)
