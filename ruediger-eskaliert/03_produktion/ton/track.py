"""Eigener Hardtekk/Phonk-Track "Restmüll" für Rüdiger eskaliert. Klänge werden berechnet, die Vocals sind Rüdigers eigene Stimme.
Aufruf: python track.py <aus.wav> <gleich.wav> [schleife]
gleich.wav: Aufnahme von "Das ham wir gleich!". Ohne "schleife" passt der Track genau zu Folge 1 (126 Schläge)."""
import sys, subprocess, wave, numpy as np
R = 44100; S = .47263; V = .36; rng = np.random.default_rng(11); SCHLEIFE = 'schleife' in sys.argv
if SCHLEIFE: V = 0
T = lambda b: V+S*b; N = int(round(T(64 if SCHLEIFE else 126)*R)); z = lambda s: np.arange(int(s*R))/R
kick, dreck, stimme, hut, fx = (np.zeros((N+R*3, 2)) for _ in range(5))
def dazu(spur, x, t, g=1., pan=0.):
    i = int(round(t*R)); x = x[max(0, -i):]; i = max(0, i); x = x[:len(spur)-i]; spur[i:i+len(x), 0] += x*g*(1-max(0, pan)); spur[i:i+len(x), 1] += x*g*(1+min(0, pan))
def filt(x, lo=0, hi=2e4, steil=4):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1/R); g = 1/np.sqrt(1+(f/hi)**(2*steil)); g = g*(1/np.sqrt(1+(lo/np.maximum(f, 1e-3))**(2*steil)) if lo else 1); return np.fft.irfft(X*(g if x.ndim == 1 else g[:, None]), len(x), axis=0)
norm = lambda x: x/np.abs(x).max()
def rand(x, a=.001, e=.012): t = np.arange(len(x))/R; return x*np.minimum(1, t/a)*np.minimum(1, (len(x)/R-t)/e)
def _kick(d, tief=66, sturz=150):
    """Verzerrter Tekk-Kick: Sinus mit Tonsturz, zweimal hart übersteuert, mit rauem Mittenanteil und hartem Ende"""
    t = z(d); f = tief+sturz*np.exp(-t*34)+1500*np.exp(-t*300); x = np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*2.2); x = np.tanh(x*7+.35); ro = filt(rng.normal(size=len(t)), 300, 5200, 2)*np.exp(-t*9)
    m = filt(np.clip(x*3+ro*.9, -1, 1), 240, 4200, 2); return rand(norm(x-x.mean()+.55*norm(m)+.35*norm(ro)*np.exp(-t*20)), .0008, .018)
K = _kick(S*.56); KK = _kick(S*.24, 72, 210); KL = _kick(S*.92, 60, 130)
def _nach(d, f0=66):   # dreckiger Bass-Nachschlag zwischen den Kicks
    t = z(d); x = np.tanh(6*np.sin(2*np.pi*(f0*t+18*np.exp(-t*20)/20))); return rand(norm(x+.5*filt(np.clip(4*x+filt(rng.normal(size=len(t)), 200, 2500, 2), -1, 1), 250, 2600, 2)), .004, .02)
B1 = _nach(S*.22); B2 = _nach(S*.22, 78)
HO = filt(rng.normal(size=int(.12*R)), 5000, 11500, 3); HO = norm(HO)*np.exp(-z(.12)*22); HC = norm(HO)[:int(.045*R)]*np.exp(-z(.045)*60)
CL = filt(rng.normal(size=int(.20*R)), 700, 6000, 2); CL = norm(np.tanh(norm(CL)*3))*np.exp(-z(.20)*22)
# --- Rüdigers Stimme als Vocal: tiefer, übersteuert, zerhackt
def lade(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af','silenceremove=start_periods=1:start_threshold=-40dB','-ar',str(R),'-ac','1','-f','s16le','-'], capture_output=True, check=True).stdout, np.int16)/32768
roh = norm(lade(sys.argv[2]))
def lage(x, halb): r = 2**(halb/12); return np.interp(np.arange(0, len(x)-1, r), np.arange(len(x)), x)
def schmutz(x, d=5): return norm(filt(np.tanh(norm(x)*d), 180, 4600, 2))
laut = np.convolve(np.abs(roh), np.ones(400)/400, 'same'); ende = np.flatnonzero(laut > .04)[-1]; roh = roh[:ende]
VO = schmutz(lage(roh, -5)); VT = schmutz(lage(roh, -9), 7); g0 = int(len(VO)*.55)
def silbe(quelle, von, dauer): i = int(von*len(quelle)); return rand(quelle[i:i+int(dauer*R)].copy(), .003, .015)
# Eigenes Hackmuster über 8 Schläge: (Schlag, Stelle im Satz, Länge in Schlägen, tief)
H1 = [(.5,.00,.24,0),(1.5,.00,.24,0),(2.25,.30,.24,1),(2.75,.30,.22,1),(3.5,.60,.45,0),(4.5,.00,.24,1),(5.5,.30,.24,0),(6.25,.60,.22,0),(6.5,.60,.22,1),(6.75,.60,.22,0),(7.5,.60,.45,1)]
H2 = [(.5,.60,.22,0),(.75,.60,.22,1),(1.5,.60,.24,0),(2.5,.30,.22,0),(2.75,.30,.22,0),(3.25,.60,.20,1),(3.5,.60,.45,0),(4.5,.60,.22,1),(4.75,.60,.22,0),(5.5,.00,.24,1),(6.5,.60,.12,0),(6.625,.60,.12,0),(6.75,.60,.12,0),(6.875,.60,.12,0),(7.25,.60,.60,1)]
def vocals(a, b, g=.55, wild=False):
    i = a
    while i < b:
        for s, p, d, tief in (H2 if wild and int((i-a)//8) % 2 == 0 else H1):
            if i+s+d <= b: dazu(stimme, silbe(VT if tief else VO, p, d*S), T(i+s), g*(1.15 if tief else 1), .12*(-1)**int(s*2))
        i += 8
def knurren(a, b, g=.30):
    """Tiefer, verzerrter Ein-Ton-Lauf mit wanderndem Vokal, keine Melodie"""
    for i in range(int(np.ceil(a)*4), int(b*4)):
        if (i % 16) in (2,3,6,10,11,14,15):
            d = S/4*.92; t = z(d); f = 98*2**({6:1,14:-1,15:-1}.get(i % 16, 0)/12); x = np.tanh(3*np.sin(2*np.pi*f*t+2.6*np.sin(2*np.pi*f*.5*t))); v = 420+650*((i*5) % 7)/6; dazu(dreck, rand(norm(filt(x, v*.75, v*1.5, 2)+.35*filt(x, 1500, 2600, 2)), .003, .012), T(i/4), g)
def drop(a, b, wild=False):
    crash(a)
    for i in range(int(a), int(b)):
        m = (i-int(a)) % 8
        dazu(kick, K, T(i), 1)
        if m in (3,) : dazu(kick, KK, T(i+.75), .9)
        if m == 7 or (wild and m == 5): dazu(kick, KK, T(i+.5), .9); dazu(kick, KK, T(i+.75), .95)
        elif m != 3: dazu(dreck, B2 if m == 6 else B1, T(i+.68), .62)
        dazu(hut, HO, T(i+.5), .42, .1); dazu(hut, HC, T(i+.25), .15, -.3); dazu(hut, HC, T(i+.75), .18, .3)
        if i % 2: dazu(hut, CL, T(i), .34)
    vocals(a, b, wild=wild); knurren(a, b, .34 if wild else .24)
def dumpf(a, b, g=.5):
    for i in range(int(np.ceil(a)), int(b)): dazu(fx, filt(K, 0, 130, 2), T(i), g)
def crash(b, g=.30): x = norm(filt(rng.normal(size=int(1.6*R)), 1800, 9500, 2))*np.exp(-z(1.6)*3); dazu(hut, x, T(b), g)
def wirbel(a, b, g=.5):
    t = a
    while t < b-.01: q = (t-a)/(b-a); dazu(hut, CL*np.exp(-z(.20)*14), T(t), g*(.2+.8*q)); t += .5 if q < .4 else .25 if q < .8 else .125
def steigen(a, b, g=.30): s = (b-a)*S; t = z(s); x = np.tanh(3*filt(rng.normal(size=len(t)), 250, 3800, 2)/2)*(t/s)**2; dazu(fx, rand(norm(x*(.55+.45*np.sign(np.sin(2*np.pi*t/(S/4)))))*1., .01, .01), T(a), g)
def satz(t, g=.8): dazu(stimme, VT, t, g)
if SCHLEIFE:
    drop(0, 32); drop(32, 60, True); wirbel(60, 64); steigen(60, 64); dazu(stimme, VT, T(61), .7)
else:
    dumpf(0, 8, .55); dumpf(8, 12, .8); steigen(4, 14, .34); wirbel(10, 14, .42)      # Auftrag, Rad klemmt
    drop(15, 21); drop(23, 30, True); dumpf(30, 39, .8); steigen(39, 40.8, .3)        # Zäune, Stadt, Müllwerker, Ritual
    drop(41, 52, True); drop(54, 65, True); dumpf(65, 73, .22)                        # Wolken, Leiter, Mond, Angler
    dumpf(75, 83, .9); knurren(75, 85, .2); wirbel(79, 85, .5); steigen(77, 85, .36)  # Planeten
    drop(87, 98, True); steigen(93, 98, .32); dumpf(111, 118, .35); drop(118, 126, True)
# --- Mischung: Kick drückt alles andere weg, dann gemeinsam übersteuern
e = np.convolve(np.abs(kick).max(1), np.ones(600)/600, 'same'); p = (1-.45*np.minimum(1, e/.45))[:, None]
raum = np.zeros_like(stimme); [raum.__iadd__(np.roll(stimme, int(S*.75*k*R), 0)*.26**k) for k in (1,2)]
rausch = filt(rng.normal(size=len(kick)), 900, 9000, 2); rausch = rausch/np.abs(rausch).max()*np.minimum(1, e/.35)**2   # Rauschen hängt am Kick und reißt mit ihm ab
tief = np.tanh((kick*.95+dreck*p*.85+fx*.8)*1.9); oben = np.tanh((stimme+raum*.7)*p*1.9)*.52+hut*(.55+.45*p)*1.05+rausch[:, None]*.34
mix = tief*.80+filt(oben, 260, 13500, 2)*.62
if SCHLEIFE: mix[:len(mix)-N] += mix[N:]
mix = filt(np.tanh(mix[:N]*1.25), 28, 14500, 3); X = np.fft.rfft(mix, axis=0); f = np.fft.rfftfreq(len(mix), 1/R); X *= 10**(np.interp(np.log10(np.maximum(f, 1)), np.log10([600,1000,2500,4500,9000,15000]), [0,-3,3,7,11,11])/20)[:, None]; mix = np.tanh(np.fft.irfft(X, len(mix), axis=0)*1.1); mix *= .89/np.abs(mix).max()
if not SCHLEIFE: mix[-int(.05*R):] *= np.linspace(1, 0, int(.05*R))[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
