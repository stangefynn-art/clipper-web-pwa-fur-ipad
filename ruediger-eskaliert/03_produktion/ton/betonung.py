"""Betont einzelne Wörter einer Erzähleraufnahme: höher, länger, lauter. Satzmelodie insgesamt weiter.
Aufruf: python betonung.py <ein.wav> <aus.wav> <Stärke, 1 = deutlich> 'Wort:Lage:Halbtöne ...'
Lage = Stelle der betonten Silbe im Wort (0 bis 1) oder @Sekunde. Tonhöhe und Dauer ändert Praat (PSOLA), die Klangfarbe bleibt."""
import sys, numpy as np, soundfile as sf, parselmouth as pm
from parselmouth.praat import call
from faster_whisper import WhisperModel
ein, aus, k, ziel = sys.argv[1], sys.argv[2], float(sys.argv[3]), [z.split(':') for z in sys.argv[4].split()]
a, sr = sf.read(ein); a16 = pm.Sound(a, sr).resample(16000).values[0].astype('float32')
W = [w for s in WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=1).transcribe(a16, language='de', word_timestamps=True)[0] for w in s.words]
A = []; i = 0
for wort, lage, st in ziel:
    if lage[0] == '@': m = float(lage[1:]); A.append((m-.2, m+.2, m, float(st)*k)); continue
    j = next((n for n in range(i, len(W)) if wort.lower() in W[n].word.lower()), None)
    if j is None: print('FEHLT', wort, [w.word for w in W]); continue
    w = W[j]; A.append((w.start, w.end, w.start+(w.end-w.start)*float(lage), float(st)*k)); i = j+1
S = pm.Sound(a, sr); M = call(S, 'To Manipulation', .01, 65, 320); P = call(M, 'Extract pitch tier'); n = call(P, 'Get number of points'); T = [(call(P, 'Get time from index', q), call(P, 'Get value at index', q)) for q in range(1, n+1)]
med = np.median([f for _, f in T]); call(P, 'Remove points between', 0, S.duration)
for t, f in T:
    h = 12*np.log2(f/med)*(1+.30*k)
    for b, e, m, st in A: s = .11 if t < m else .16; h += st*np.exp(-((t-m)/s)**2)
    call(P, 'Add point', t, float(np.clip(med*2**(np.clip(h,-9,13)/12), 66, 300)))
D = call('Create DurationTier', 'd', 0, S.duration); call(D, 'Add point', 0, 1)
for b, e, m, st in A:
    l = 1+.075*st; [call(D, 'Add point', x, y) for x, y in ((m-.10, 1), (m-.04, l), (m+.09, l), (m+.16, 1))]
call([P, M], 'Replace pitch tier'); call([D, M], 'Replace duration tier'); t = np.arange(len(a))/sr; g = np.zeros(len(a))
for b, e, m, st in A: g = np.maximum(g, .75*st*np.exp(-((t-m)/.16)**2))
Y = call(M, 'Get resynthesis (overlap-add)').values[0]; f = np.array([0]+[x for x in np.linspace(.02, S.duration, 200)]); z = np.array([call(D, 'Get target duration', 0, float(x)) if x else 0 for x in f])
G = np.interp(np.interp(np.arange(len(Y))/sr, z, f), t, g); Y = Y*10**(G/20); sf.write(aus, Y/max(1, abs(Y).max()/.97), sr); print(aus, round(len(Y)/sr, 2), 's', [(w.word, round(w.start, 2)) for w in W])
