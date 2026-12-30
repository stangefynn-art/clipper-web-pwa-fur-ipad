"""Zerlegt die durchgehende Aufnahme in die Zeilen des Erzähltexts und speichert Wortzeiten.
Aufruf: python schnitt_erzaehler.py <Text> <ganz_X.wav> <zeiten.json>"""
import sys, json, re, difflib, subprocess, numpy as np
from faster_whisper import WhisperModel
ZAHL = {'zweihundert':'200','vierhundert':'400','neunhundert':'900','zweitausendneun':'2009','dreißigerzone':'30erzone','drei':'3','zwei':'2','acht':'8','sechs':'6'}
n = lambda w: (lambda x: ZAHL.get(x, x))(re.sub(r'[^a-zäöüß0-9]', '', w.lower()))
L = [z.split('|') for z in open(sys.argv[1]).read().splitlines() if z.strip()]; soll = [(i, j, w) for i, z in enumerate(L) for j, w in enumerate(z[3].split())]
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[2],'-ar','16000','-ac','1','-f','s16le','-'], capture_output=True).stdout, np.int16).astype(np.float32)/32768
W = [w for s in WhisperModel('small', device='cpu', compute_type='int8').transcribe(a, language='de', word_timestamps=True, beam_size=5)[0] for w in s.words]; print(' '.join(w.word.strip() for w in W))
A = ''.join(n(w[2]) for w in soll); B = ''.join(n(w.word) for w in W); sm = difflib.SequenceMatcher(None, A, B, autojunk=False); print('Treffer', round(sm.ratio(), 3))
zb = []   # Zeit je Zeichen der Aufnahme
for w in W: k = max(1, len(n(w.word))); zb += [w.start+(w.end-w.start)*q/k for q in range(len(n(w.word)))]
xs, ys = [], []
for i, j, k in sm.get_matching_blocks():
    for q in range(k): xs.append(i+q); ys.append(zb[j+q])
E, p = {}, 0; start = []
for i, j, w in soll: start.append(float(np.interp(p, xs, ys))); p += len(n(w))
huelle = np.sqrt(np.convolve(a**2, np.ones(320)/320, 'same')); leise = huelle < .02*np.percentile(huelle, 98)*2
def ruhe(t, davor=.55, danach=.12):   # leiseste Stelle kurz vor dem Zeilenanfang
    i, j = max(0, int((t-davor)*16000)), int((t+danach)*16000); return (i+int(np.argmin(np.convolve(huelle[i:j], np.ones(800)/800, 'same'))))/16000 if j > i+800 else t
g = [0. if i == 0 else ruhe(start[next(q for q, s in enumerate(soll) if s[0] == i)]) for i in range(len(L))]+[len(a)/16000]
for i, z in enumerate(L):
    s = a[int(g[i]*16000):int(g[i+1]*16000)]; h = huelle[int(g[i]*16000):int(g[i+1]*16000)]; l = np.flatnonzero(h > .035*np.percentile(huelle, 98)); v, b = g[i]+l[0]/16000, g[i]+l[-1]/16000; t = [max(v, start[q]) for q, x in enumerate(soll) if x[0] == i]; t[0] = v
    E[z[0]] = dict(von=v, bis=b, worte=[[t[q], t[q+1] if q+1 < len(t) else b] for q in range(len(t))], text=z[3], start=float(z[1]), ende=float(z[2])); print(z[0], round(b-v, 2), 'von', round(float(z[2])-float(z[1]), 2), '!' if b-v > float(z[2])-float(z[1]) else '')
json.dump(E, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1)
