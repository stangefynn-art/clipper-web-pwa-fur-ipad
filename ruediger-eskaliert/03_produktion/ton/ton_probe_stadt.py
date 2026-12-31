"""Ton der Probeszene Innenstadt, nur echte Aufnahmen (FSD50K, CC0). Aufruf: python ton_probe_stadt.py <Clip-Ordner> <Erzähler.wav> <Musik.wav oder -> <aus.wav>"""
import sys, subprocess, numpy as np, soundfile as sf
from pathlib import Path
R = 44100; N = int(8.25*R); C = Path(sys.argv[1]); rng = np.random.default_rng(3)
def lade(p, b=0, d=None, af=''): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(b),*(['-t',str(d)] if d else []),'-i',str(p),'-af',f'aresample={R}'+af,'-ac','1','-f','s16le','-'], capture_output=True, check=True).stdout, np.int16)/32768
def pegel(x, db): return x*10**(db/20)/np.sqrt((x**2).mean()+1e-9)
def rand(x, a=.02, b=.05): x = x.copy(); i, j = int(a*R), int(b*R); x[:i] *= np.linspace(0,1,i); x[-j:] *= np.linspace(1,0,j); return x
S = np.zeros((N,2)); V = np.zeros(N)
def dazu(x, t, pan=0):
    i = int(t*R); x = x[:N-i]; w = (pan+1)*np.pi/4; S[i:i+len(x),0] += x*np.cos(w)*1.414; S[i:i+len(x),1] += x*np.sin(w)*1.414
def schleife(name, dauer, af='', k=.12):
    x = lade(C/f'{name}.wav', af=af); q = int(k*R); o = x.copy()
    while len(o) < dauer*R: o = np.concatenate([o[:-q], o[-q:]*np.linspace(1,0,q)+x[:q]*np.linspace(0,1,q), x[q:]])
    return o[:int(dauer*R)]
dazu(rand(pegel(lade(C/'319184.wav', 2, 8.25), -35), .2, .3), 0)                              # Stadt
nah = lambda x, t0: x*np.interp(np.arange(len(x))/R+t0, [0,2.9,6.25,6.3,6.99,7.35,8.0], [1,1,1,.12,1.35,.35,.04])
dazu(nah(pegel(schleife('105053', 8.25, ',asetrate=44100*0.85,aresample=44100,highpass=f=90'), -25), 0), 0)   # Rollen
dazu(nah(pegel(lade(C/'389658.wav', 2.2, 8.25*1.1, ',atempo=1.1'), -24)[:N], 0), 0)             # Schritte
for t, g in ((.02,-20),(1.18,-27),(2.92,-25),(4.35,-27),(6.93,-19)): dazu(pegel(lade(C/'427390.wav'), g), t, rng.uniform(-.3,.3))   # Klappern
dazu(rand(pegel(lade(C/'411841.wav', 3.6, 1.7), -26), .3, .4), 1.1, .7)                          # Auto
dazu(rand(pegel(lade(C/'406164.wav', .2, 1.2, ',lowpass=f=3200'), -28), .02, .4), 3.9, -.5)       # Hupe
dazu(pegel(lade(C/'398412.wav'), -15), 5.80); dazu(rand(pegel(lade(C/'428904.wav', .8, .7), -24)), 5.84)   # Blitzer
w = rand(pegel(lade(C/'411841.wav', 3.9, 1.5, ',asetrate=44100*1.35,aresample=44100'), -17), .35, .5); m = len(w); dazu(w, 6.52)   # Luftzug
dazu(pegel(lade(C/'153277.wav', .0), -22), 6.72, -.3); dazu(pegel(lade(C/'414671.wav'), -27), 7.0, .4)      # Tauben
dazu(rand(pegel(lade(C/'333412.wav', .2, 1.0), -25), .02, .3), 7.12, -.2)                         # Erschrecken
E_, sr = sf.read(sys.argv[2])
for b, e, t in ((0,1.36,.35),(1.98,3.50,2.02),(4.14,5.22,5.98),(5.90,6.71,7.22)):
    x = E_[int(b*sr):int(e*sr)]; x = np.interp(np.arange(int(len(x)*R/sr))*sr/R, np.arange(len(x)), x); i = int(t*R); x = rand(x, .01, .04)[:N-i]; V[i:i+len(x)] += x
V = pegel(V, -21); h = np.convolve(np.abs(V), np.ones(int(.12*R))/int(.12*R), 'same'); duck = 1-.45*np.clip(h/h.max()*3, 0, 1); O = S*duck[:,None]+V[:,None]
if sys.argv[3] != '-': m = lade(sys.argv[3], 7.45, 8.25); m = pegel(m, -31)[:N]; O[:len(m)] += (rand(m, .01, .25)*duck[:len(m)])[:,None]
sf.write(sys.argv[4], np.tanh(O*1.1)*.9, R)
