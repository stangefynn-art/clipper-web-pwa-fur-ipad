"""Wählt je Zeile den besten Versuch (verständlich, lebendig, passend lang) und baut erzaehler.wav und zeiten.json.
Aufruf: python auswahl_erzaehler.py <Text> <Ordner mit eXX_N.wav> <Ausgabeordner>"""
import sys, json, re, difflib, subprocess, wave, numpy as np, pyworld as pw
from pathlib import Path
from faster_whisper import WhisperModel
ZAHL = {'zweihundert':'200','neunhundert':'900','zweitausendneun':'2009','dreißigerzone':'30erzone','drei':'3','zwei':'2','acht':'8','neun':'9','fünf':'5','zwölf':'12'}
n_ = lambda w: (lambda x: ZAHL.get(x, x))(re.sub(r'[^a-zäöüß0-9]', '', w.lower())); norm = lambda t: ''.join(n_(w) for w in t.replace(',', ' ').split())
def lade(f, r): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ar',str(r),'-ac','1','-f','s16le','-'], capture_output=True).stdout, np.int16).astype(np.float32)/32768
m = WhisperModel('small', device='cpu', compute_type='int8'); aus = Path(sys.argv[3]); aus.mkdir(exist_ok=True); E, stueck, pos, R = {}, [], 0., 44100
for z in open(sys.argv[1]).read().splitlines():
    if not z.strip(): continue
    n, von, bis, text = z.split('|'); platz = float(bis)-float(von); K = []
    for f in sorted(Path(sys.argv[2]).glob(n+'_*.wav')):
        a = lade(f, 16000); h = np.sqrt(np.convolve(a**2, np.ones(320)/320, 'same')); l = np.flatnonzero(h > .04*np.percentile(h, 98)); v, b = l[0]/16000, l[-1]/16000
        W = [w for s in m.transcribe(a, language='de', word_timestamps=True, beam_size=5)[0] for w in s.words]; g = difflib.SequenceMatcher(None, norm(text), norm(' '.join(w.word for w in W)), autojunk=False).ratio()
        f0, t = pw.harvest(a.astype(np.float64), 16000, f0_floor=65, f0_ceil=300); q = f0[f0 > 0]; u = 12*np.log2(np.percentile(q, 90)/np.percentile(q, 10)) if len(q) > 20 else 0
        K.append((g*20+min(u, 14)*.35-max(0, (b-v)/platz-1)*14, f, v, b, W, g, u))
    _, f, v, b, W, g, u = max(K, key=lambda k: k[0]); soll = text.split(); A = ''.join(n_(w) for w in soll); B, zb = '', []
    for w in W: x = n_(w.word); B += x; zb += [w.start+(w.end-w.start)*i/max(1, len(x)) for i in range(len(x))]
    xs, ys = [0], [v]
    for i, j, k in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for q in range(k):
            if i+q > 0 and zb[j+q] > ys[-1]: xs.append(i+q); ys.append(zb[j+q])
    xs.append(len(A)); ys.append(b); s, p = [], 0
    for w in soll: s.append(float(np.interp(p, xs, ys))); p += len(n_(w))
    s.append(b); y = lade(f, R)[int(max(0, v-.03)*R):int((b+.12)*R)]; y = y*(.09/np.sqrt((y**2).mean())); d = pos-max(0, v-.03)
    E[n] = dict(von=v+d, bis=b+d, worte=[[s[i]+d, s[i+1]+d] for i in range(len(soll))], text=text, start=float(von), ende=float(bis)); stueck += [y, np.zeros(int(.2*R), np.float32)]; pos += len(y)/R+.2
    print(n, f.name, 'Treffer', round(g, 2), 'Umfang', round(u, 1), 'Laenge', round(b-v, 2), 'Platz', round(platz, 2), '!' if b-v > platz*1.12 or g < .85 else '', '|', ' '.join(w.word.strip() for w in W), flush=True)
y = np.concatenate(stueck); w = wave.open(str(aus/'erzaehler.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(y, -1, 1)*32000).astype(np.int16).tobytes()); w.close(); json.dump(E, open(aus/'zeiten.json', 'w'), ensure_ascii=False, indent=1)
