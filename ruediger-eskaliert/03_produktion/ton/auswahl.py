"""Wählt je Sprecherzeile den verständlichsten Versuch und speichert die Wortzeiten.
Aufruf: python auswahl.py <Zeilen.txt> <Versuchsordner> <zeiten.json>"""
import sys, json, re, difflib, wave, subprocess, numpy as np
from pathlib import Path
from faster_whisper import WhisperModel
M = WhisperModel('small', device='cpu', compute_type='int8'); V = Path(sys.argv[2]); E = {}
rein = lambda s: re.sub(r'[^a-zäöüß0-9 ]', '', s.lower()).replace('ham ', 'haben ').replace(' 8 ', ' acht ').replace(' 3 ', ' drei ').split()
for z in Path(sys.argv[1]).read_text().splitlines():
    if not z.strip(): continue
    name, text = z.split('|')[:2]; soll = text.split(); beste = None
    for p in sorted(V.glob(name+'_*.wav')):
        a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(p),'-ar','16000','-ac','1','-f','s16le','-'], capture_output=True).stdout, np.int16).astype(np.float32)/32768
        W = [w for s in M.transcribe(a, language='de', beam_size=5, word_timestamps=True)[0] for w in s.words]
        ist = [x for w in W for x in rein(w.word)]; g = difflib.SequenceMatcher(None, ' '.join(rein(text)), ' '.join(ist)).ratio()
        if not W: continue
        sicher = float(np.mean([w.probability for w in W])); b, e = W[0].start, W[-1].end; tempo = (e-b)/len(text); punkt = 8*g+.6*sicher-6*max(0, tempo-.075)
        if len(W) == len(soll): zeiten = [[float(w.start), float(w.end)] for w in W]
        else:
            n = np.cumsum([0]+[len(w)+1.6 for w in soll]); zeiten = [[b+(e-b)*n[i]/n[-1], b+(e-b)*n[i+1]/n[-1]] for i in range(len(soll))]
        print(p.name, round(g,2), round(sicher,2), round(e-b,2), ' '.join(w.word.strip() for w in W), flush=True)
        if beste is None or punkt > beste[0]: beste = (punkt, p.name, float(b), float(e), zeiten)
    print('  ->', beste[1]); E[name] = dict(datei=beste[1], von=beste[2], bis=beste[3], worte=beste[4], text=text)
json.dump(E, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1)
