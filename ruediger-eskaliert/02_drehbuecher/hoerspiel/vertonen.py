"""Liest die Hörspielfassung vor (nur zum Probehören). Aufruf: python vertonen.py <Stimmenordner> <Zielordner> <Teil/Teile>"""
import re, sys, pathlib, wave, numpy as np
from piper import PiperVoice, SynthesisConfig
D = pathlib.Path(__file__).parent; ST, Z = map(pathlib.Path, sys.argv[1:3]); k, n = map(int, sys.argv[3].split('/')); SR = 22050
def um(a, sr): return np.interp(np.arange(0, len(a), sr/SR), np.arange(len(a)), a)
def pegel(a): return a*(.11/max(1e-6, np.sqrt((a[abs(a) > .02]**2).mean())))
T_ = PiperVoice.load(str(ST/'de_DE-thorsten-medium.onnx')); V = {'S': (T_, .98, .85, 1.0), 'E': (T_, .98, 1.15, .84)}   # Tempo, Lautstärke, Tonlage: der Erzähler klingt tiefer und ruhiger
def sprich(w, t):
    v, l, g, h = V[w]; T = []
    for s in re.split(r'(?<=[.?!]) ', t):
        c = list(v.synthesize(s, SynthesisConfig(length_scale=l))); a = np.concatenate([x.audio_float_array for x in c]); T += [um(a, c[0].sample_rate*h), np.zeros(int(SR*(.45 if w == 'E' else .22)))]
    return pegel(np.concatenate(T))*g
w = wave.open(str(D/'../../03_produktion/ton/aufnahmen/das_ham_wa_gleich.wav')); r = np.frombuffer(w.readframes(-1), np.int16).reshape(-1, w.getnchannels()).mean(1)/32768; R = pegel(um(r, w.getframerate()))*1.1
B = re.split(r'^# ', '\n'.join((D/f).read_text() for f in ('01-05.txt','06-10.txt')), flags=re.M)[1:]
for i, b in enumerate(B):
    if i % n != k: continue
    L = b.strip().split('\n'); nr, ti = L[0].split('|'); A = [sprich('S', f'Folge {nr}. {ti}.'), np.zeros(int(.6*SR))]
    for z in L[1:]: A += [R if z == 'R' else sprich(z[0], z[2:]), np.zeros(int(SR*(.55 if z == 'R' else .30)))]
    a = np.clip(np.concatenate(A), -.98, .98); o = wave.open(str(Z/f'Folge_{int(nr):02d}.wav'), 'w'); o.setparams((1, 2, SR, 0, 'NONE', '')); o.writeframes((a*32767).astype('<i2').tobytes()); print(nr, round(len(a)/SR), 's', flush=True)
