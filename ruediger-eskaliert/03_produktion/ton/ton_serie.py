"""Mischt den Ton einer Folge. Aufruf: python ton_serie.py <Folge> <Stimmordner oder -> <Musik.wav oder -> <aus.wav> <untertitel.json>
Stimmordner: zeiten.json wie aus schnitt_erzaehler.py (je Zeile von, bis, worte, text, datei) und satz.wav, die eine Aufnahme von "Das ham wa gleich."
Ohne Stimmordner entstehen nur Geräusche und Musik, die Untertitel laufen dann mit geschätzten Zeiten."""
import sys, json, subprocess, wave, shutil
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from klang import *
import plan
f = plan.folge(sys.argv[1]); L = f['schnitt']; ENDE = f['dauer']; N = int(ENDE*R); TAKT = .47263
try: import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError: FF = shutil.which('ffmpeg')
def lade(p, af=''): return np.frombuffer(subprocess.run([FF,'-v','error','-i',str(p),'-af',f'aresample={R}'+af,'-ac','1','-f','s16le','-'], capture_output=True, check=True).stdout, np.int16)/32768
stimme, sfx, mus = np.zeros(N), np.zeros(N), np.zeros(N)
def dazu(spur, x, t, g=1):
    i = int(t*R); x = x[max(0,-i):]; i = max(0, i); x = x[:max(0, N-i)]; spur[i:i+len(x)] += x*g
def laut(y, ziel=.13): return y*ziel/np.sqrt((y[np.abs(y) > .05*np.abs(y).max()]**2).mean())
# --- Stimme
U = plan.untertitel(f)
if sys.argv[2] != '-':
    Q = Path(sys.argv[2]); Z = json.load(open(Q/'zeiten.json', encoding='utf-8')); U = []; frei = 0; s = laut(lade(Q/'satz.wav', ',silenceremove=1:0:-45dB,areverse,silenceremove=1:0:-45dB,areverse'), .15)
    for k, a, b, t, ich in plan.zeiten(f):
        if ich:
            dazu(stimme, s, a); d = len(s)/R; q = np.cumsum([0,.18,.20,.17,.45]); U += [[round(a+d*q[i],3), round(a+d*q[i+1]+(.15 if i == 3 else 0),3), w] for i, w in enumerate(t.split())]; frei = a+d; continue
        z_ = Z[k]; d = z_['bis']-z_['von']; a = max(a, frei); tempo = min(1.15, max(1, d/max(.3, b-a))); y = lade(Q/z_.get('datei','erzaehler.wav'), f',rubberband=tempo={tempo:.3f}' if tempo > 1.01 else ''); v = max(0, z_['von']/tempo-.06); y = laut(y[int(v*R):int((z_['bis']/tempo+.10)*R)].copy()); n = int(.02*R); y[:n] *= np.linspace(0,1,n); y[-n:] *= np.linspace(1,0,n); dazu(stimme, y, a); W = [(x/tempo-v, e/tempo-v) for x, e in z_['worte']]; frei = a+W[-1][1]+.08
        if frei > b+.3: print(f'{k}: ragt {frei-b:.1f} s in die nächste Szene')
        for i, w in enumerate(z_['text'].split()): U.append([round(a+W[i][0],3), round(a+(W[i+1][0] if i+1 < len(W) and W[i+1][0]-W[i][1] < .35 else W[i][1]+.16),3), w])
# --- Geräusche, die in jeder Folge gleich sind
quelle = (Path(__file__).parent.parent/'blender'/f"folge_{f['nr']:02d}.py").read_text(encoding='utf-8'); import re
S, b = {}, 0
for n, t, bau in re.findall(r"\('(K?\d+[a-z]?)',(\d+),(\w+)", quelle.split('SCHNITTE = plan(')[1].split('\n')[0]): S[n] = (plan.T(b), plan.T(b+int(t)), bau); b += int(t)
for n, (a, e, bau) in S.items():
    if bau == 'ritual': dazu(sfx, plopp(), a+(.47 if e-a < .6 else .95)*.52, .95); dazu(sfx, wusch(.4, 500, 2600), a, .16)
    elif bau == 'zoom' or (f['nr'] == 1 and n == '03'): [dazu(sfx, x, a+t, .5) for t in (.05,.37,.75) for x in (wusch(.16, 200, 3000), hk(sweep(.25, 85, 45), .002, 10))]
    elif bau in ('auftrag', 's02'): dazu(sfx, wusch(.3), a, .5); dazu(sfx, stempel(), a+.27, .9)
    elif bau == 'schluss': dazu(sfx, wusch(.9, 200, 3000), a+.2, .3); dazu(sfx, stempel(), a+1.3, .9); [dazu(sfx, hk(rausch(.07, 150, 1500), .001, 45), t, .2) for t in np.arange(e-1.9, e, .1)]
for n, o in f['ort'].items(): dazu(sfx, stempel(), L[n][0]+.05, .3)
# --- Geräusche dieser Folge: (Einstellung, Sekunden nach Beginn, Klang, Lautstärke)
def schritte(s, takt=.115): return sum((np.pad(hk(rausch(.07, 150, 1500), .001, 45), (int(t*R), int(s*R)))[:int(s*R)] for t in np.arange(0, s-.08, takt)), np.zeros(int(s*R)))
exec((Path(__file__).parent/'geraeusche.py').read_text(encoding='utf-8'))
for n, t, x, g in EREIGNISSE.get(f['nr'], lambda d: [])(lambda n: S[n][1]-S[n][0]): dazu(sfx, x, S[n][0]+t, g)
# --- Musik: läuft ab Takt 0, wird bei Ruhe gedämpft und unter der Stimme leiser
if sys.argv[3] != '-':
    m = lade(sys.argv[3]); h = int(plan.T(65)*R); q = int(plan.T(73)*R); mus[:h] = np.resize(m, h); r = N-h; x = m[q:q+r]; mus[h:h+len(x)] = x[:r]; k = h+len(x)
    if k < N: mus[k:] = np.resize(m, N-k)
    for n in RUHE.get(f['nr'], ()):
        i, j = (int(x*R) for x in L[n]); X = np.fft.rfft(mus[i:j]); X *= 1/(1+(np.fft.rfftfreq(j-i, 1/R)/320)**4); mus[i:j] = np.fft.irfft(X, j-i)*1.1
    mus *= .062/np.sqrt((mus[int(8*R):int(14*R)]**2).mean()); h = np.sqrt(np.convolve(stimme**2, np.ones(4410)/4410, 'same')); mus *= 1-.5*np.minimum(1, h/.05); mus[-int(.25*R):] *= np.linspace(1,0,int(.25*R))
mix = np.tanh((stimme*1.75+sfx*.21+mus)*1.15)/1.05
w = wave.open(sys.argv[4], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(mix,-1,1)*32000).astype(np.int16).tobytes()); w.close(); json.dump(sorted(U), open(sys.argv[5], 'w', encoding='utf-8'), ensure_ascii=False); print(f"Folge {f['nr']}: {ENDE:.1f} s, Spitze {np.abs(mix).max():.2f}")
