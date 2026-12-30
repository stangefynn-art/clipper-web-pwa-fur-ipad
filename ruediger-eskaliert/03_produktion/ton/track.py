"""Eigener Phonk/House/Tekk-Track "Restmüll" für Rüdiger eskaliert. Alles wird hier berechnet, keine Samples, keine fremde Melodie.
Aufruf: python track.py <aus.wav>            (passend zu Folge 1, 126 Schläge)
        python track.py <aus.wav> schleife   (64 Schläge, nahtlos wiederholbar, für andere Folgen)"""
import sys, wave, numpy as np
R = 44100; S = .47263; V = .36; rng = np.random.default_rng(11); SCHLEIFE = len(sys.argv) > 2
if SCHLEIFE: V = 0
T = lambda b: V+S*b; ENDE = T(64 if SCHLEIFE else 126); N = int(round(ENDE*R)); z = lambda s: np.arange(int(s*R))/R
kick, bass, acid, hut, leise, glocke, akkord = (np.zeros((N+R*3, 2)) for _ in range(7))
def dazu(spur, x, t, g=1., pan=0.):
    i = int(round(t*R)); j = 0
    if i < 0: j = -i; i = 0
    x = x[j:]; x = x[:len(spur)-i]; spur[i:i+len(x), 0] += x*g*(1-max(0, pan)); spur[i:i+len(x), 1] += x*g*(1+min(0, pan))
def band(s, lo, hi): x = np.fft.rfft(rng.normal(size=int(s*R))); f = np.fft.rfftfreq(int(s*R), 1/R); y = np.fft.irfft(x*((f > lo) & (f < hi)), int(s*R)); return y/np.abs(y).max()
def _kick(hart):
    t = z(.40); f = 47+210*np.exp(-t*38)+900*np.exp(-t*260); x = np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*5.2); x = np.tanh(x*hart)/np.tanh(hart); x[:90] += .4*band(.01, 1500, 9000)[:90]; return x*np.minimum(1, (.40-t)/.05)
K1, K2 = _kick(3.2), _kick(6.5)
def _clap(): t = z(.22); x = band(.22, 900, 7000); e = sum(np.where(t >= d, np.exp(-(t-d)*a), 0) for d, a in ((0,140),(.011,140),(.023,24))); return x*e
CL = _clap(); HO = band(.13, 6500, 16000)*np.exp(-z(.13)*26); HC = band(.05, 8000, 17000)*np.exp(-z(.05)*80)
hz = lambda n: 440*2**((n-69)/12)
def saeure(n, dauer, schnitt, reso, akzent, von=None):
    """Säge aus Obertönen, deren Lautstärke eine wandernde Resonanz formt"""
    t = z(dauer); f0 = hz(n); f = f0 if von is None else f0+(hz(von)-f0)*np.exp(-t*45); ph = 2*np.pi*np.cumsum(np.broadcast_to(f, t.shape))/R; fc = schnitt*(1+(2.4+2*akzent)*np.exp(-t*(16-5*akzent))); y = np.zeros_like(t)
    for k in range(1, min(46, int(12000/f0))): r = k*f0/fc; y += np.sin(k*ph)/k/np.sqrt((1-r*r)**2+(r/reso)**2)
    y = np.tanh(y*(.9+.5*akzent)); return y*np.minimum(1, t/.002)*np.minimum(1, (dauer-t)/.012)
# Eigenes Motiv in fis-Moll, 32 Sechzehntel: (Halbtöne über Fis, Akzent, Gleiten). None ist eine Pause
M = [(0,1,0),None,(0,0,0),(12,1,0),None,(3,0,1),(0,0,0),None,(7,1,0),(6,0,1),None,(0,0,0),(10,1,0),None,(3,0,0),(1,0,1), (0,1,0),None,(0,0,0),(15,1,0),(13,0,1),None,(0,0,0),(12,0,0),None,(8,1,0),(7,0,1),None,(3,1,0),(0,0,0),(1,0,0),(-2,1,1)]
def linie(a, b, auf, zu, reso=5, g=.30, oktave=0):
    alt = None
    for i in range(int(a*4), int(b*4)):
        s = M[i % 32]
        if s is None: alt = None; continue
        n = 42+oktave+s[0]; q = (i-a*4)/max(1, (b-a)*4); dazu(acid, saeure(n, S/4*(1.05 if s[2] else .82), auf+(zu-auf)*q, reso, s[1], alt if s[2] else None), T(i/4), g*(1+.25*s[1]), .22*np.sin(i*.7)); alt = n
def rollbass(a, b, g=.42):
    for i in range(int(a*4), int(b*4)):
        if i % 4: n = 30+(0 if (i//4) % 8 < 6 else (3 if (i//4) % 8 == 6 else -2)); t = z(S/4*.9); x = np.tanh(1.8*(np.sin(2*np.pi*hz(n)*t)+.35*np.sin(4*np.pi*hz(n)*t)))*np.minimum(1, t/.003)*np.exp(-t*7)*np.minimum(1, (t[-1]-t)/.01+1e-3); dazu(bass, x, T(i/4), g*(1.1 if i % 4 == 2 else .85))
# Phonk: eigene Cowbell-Melodie (Schlag, Halbtöne über Fis) über 8 Schläge, zweite Hälfte steigert sich
CB1 = [(0,12),(.75,12),(1.5,15),(2.25,13),(3,12),(3.5,8),(4,10),(4.75,10),(5.5,13),(6.25,12),(7,7),(7.5,6)]
CB2 = [(0,12),(.5,19),(1,18),(1.5,15),(2.25,13),(2.75,15),(3.5,12),(4,20),(4.5,19),(5,15),(5.75,18),(6.5,13),(7,12),(7.25,13),(7.5,15),(7.75,18)]
def kuhglocke(n, dauer=.34):
    t = z(dauer); f = hz(n); q = lambda f: sum(np.sin(2*np.pi*f*k*t)/k for k in range(1, 16, 2) if f*k < 13000)
    x = (q(f)+.8*q(f*1.483))*(.75*np.exp(-t*26)+.45*np.exp(-t*7.5)); return np.tanh(x*2.2)*np.minimum(1, t/.001)*np.minimum(1, (dauer-t)/.02)
def cowbell(a, b, g=.30, wild=False):
    i = a
    while i < b:
        for s, h in (CB2 if wild and int((i-a)/8) % 2 == 0 else CB1):
            if i+s < b-.05: dazu(glocke, kuhglocke(66+h-12), T(i+s), g*(1.15 if s % 1 == 0 else .9), .25*np.sin(s*2.1))
        i += 8
def acht(a, b, g=.55):   # verzerrte 808, rutscht in den Zielton
    for i in range(int(np.ceil(a/2)*2), int(b), 2):
        for s, d, h, von in ((0,.72,0,12),(.75,.70,0,0),(1.5,.48,(0,3,-2,1)[(i//2) % 4],0)):
            if i+s < b: t = z(d*S); f = hz(30+h)*(1+(2**(von/12)-1)*np.exp(-t*30)); x = np.tanh(5*np.sin(2*np.pi*np.cumsum(f)/R)); dazu(bass, x*np.minimum(1, t/.004)*np.exp(-t*2.2)*np.minimum(1, (d*S-t)/.02), T(i+s), g)
def stoss(a, b, g=.20):   # House-Akkorde auf dem Offbeat
    for i in range(int(np.ceil(a)), int(b)):
        for s in ((.5,) if i % 4 < 3 else (.5,.75)):
            t = z(.24); w = (0,0,-4,-2)[(i//4) % 4]; x = np.zeros_like(t)
            for n in (54,57,61,64):
                for v in (-.07,.07): f = hz(n+w+v); x += sum(np.sin(2*np.pi*f*k*t+k*n)/k*np.exp(-t*(5+k*2.2)) for k in range(1, 18))
            dazu(akkord, np.tanh(x*.5)*np.minimum(1, t/.003)*np.minimum(1, (.24-t)/.03), T(i+s), g, .3*(-1)**i)
def schlag(a, b, hart=1, clap=True, hat=True, doppelt=False):
    for i in range(int(np.ceil(a)), int(np.ceil(b))):
        dazu(kick, K2 if hart else K1, T(i), .95)
        if doppelt and i % 4 == 3: dazu(kick, K2, T(i+.5), .75); dazu(kick, K2, T(i+.75), .6)
        if clap and i % 2: dazu(hut, CL, T(i), .42)
        if hat:
            dazu(hut, HO, T(i+.5), .34, .15)
            for q in (.25, .75): dazu(hut, HC, T(i+q), .16, -.25)
def wirbel(a, b, g=.34):
    t = a
    while t < b-.01: q = (t-a)/(b-a); dazu(hut, CL*np.exp(-z(.22)*18), T(t), g*(.25+.75*q)); t += .5 if q < .4 else .25 if q < .8 else .125
def steigen(a, b, g=.20): s = (b-a)*S; t = z(s); x = band(s, 500, 9000)*(t/s)**2.2+.5*np.sin(2*np.pi*np.cumsum(200*2**(3.2*t/s))/R)*(t/s)**1.6; dazu(hut, x, T(a), g)
def becken(b, g=.38): dazu(hut, band(1.8, 3500, 15000)*np.exp(-z(1.8)*2.6), T(b), g)
def marimba(n, t, g=.28): x = z(.7); f = hz(n); dazu(leise, (np.sin(2*np.pi*f*x)*np.exp(-x*7)+.35*np.sin(2*np.pi*3.93*f*x)*np.exp(-x*22))*np.minimum(1, x/.002), t, g, .2*np.sin(n))
def drop(a, b, auf, zu, wild=False, **k): becken(a); schlag(a, b, 1, **k); acht(a, b); rollbass(a, b, .20); linie(a, b, auf, zu, g=.17); cowbell(a, b, wild=wild); stoss(a, b)
if SCHLEIFE:
    drop(0, 32, 380, 1100); drop(32, 60, 1100, 500, wild=True, doppelt=True); cowbell(60, 64); wirbel(60, 64); steigen(60, 64)
else:
    linie(0, 14, 170, 900, g=.20); cowbell(4, 14, .12); schlag(4, 12, 0, clap=False); wirbel(10, 14); steigen(6, 14)         # Auftrag, Rad klemmt
    drop(15, 21, 420, 900); drop(23, 30, 700, 1300, wild=True, doppelt=True)                                        # Zäune, Stadt
    schlag(30, 39, 0, clap=False, hat=False); linie(30, 39, 150, 150, g=.12)                             # Müllwerker, dumpf
    steigen(39, 41, .14); drop(41, 52, 600, 1500); drop(54, 65, 800, 1700, wild=True, doppelt=True)                 # Wolken, Leiter, Mond
    for i, n in enumerate((54,57,61,57,54,52,54,49)): marimba(n, T(65+i), .20)                           # Angler
    linie(75, 85, 200, 1500, g=.20); cowbell(75, 85, .16); stoss(77, 85, .14); schlag(75, 83, 0, clap=False); wirbel(79, 85); steigen(77, 85)      # Planeten
    drop(87, 98, 900, 2400, wild=True, doppelt=True); steigen(93, 98, .26)                                          # Schwarzes Loch, dann Stille
    for i in range(14):                                                                                  # Versicherung: das Motiv als Warteschleife
        s = M[(i*2) % 32]
        if s: marimba(66+s[0], T(111+i/2), .26)
    drop(118, 126, 900, 2000, wild=True, doppelt=True)
# Ritual-Pausen bleiben leer, damit das PLOPP allein steht
def pumpe():
    g = np.ones(len(kick)); e = np.abs(kick).max(1); i = np.flatnonzero((e > .3) & (np.concatenate([[0], e[:-1]]) <= .3)); letzte = -R; t = z(.20); k = 1-.72*np.exp(-(t/.085)**2)
    for q in i:
        if q-letzte > .09*R: m = min(len(k), len(g)-q); g[q:q+m] = np.minimum(g[q:q+m], k[:m]); letzte = q
    return g[:, None]
def echo(x, d, g):
    y = x.copy(); n = int(d*R)
    for k in range(1, 4): y[n*k:, k % 2] += x[:-n*k].mean(1)*g**k
    return y
p = pumpe(); mix = kick*.62+bass*p*.42+echo(acid, S*.75, .30)*p*.95+echo(glocke, S*.75, .22)*(.35+.65*p)*1.0+akkord*p*1.25+hut*(.5+.5*p)*1.7+echo(leise, S*.75, .35)
if SCHLEIFE: mix[:len(mix)-N] += mix[N:]
mix = np.tanh(mix[:N]*1.45); mix *= .89/np.abs(mix).max()
if not SCHLEIFE: mix[-int(.05*R):] *= np.linspace(1, 0, int(.05*R))[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
