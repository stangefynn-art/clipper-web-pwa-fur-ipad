"""Erzeugt die Sprecherzeilen mit Chatterbox Multilingual (MIT-Lizenz).
Aufruf: python sprecher.py <Modellordner> <Zeilen.txt> <Ausgabeordner> <Vorlagenordner> <Versuche> [Teil/Teile]
Zeilenformat: Name|Text|Vorlage.wav|Ausdruck|Tempo-Treue"""
import sys, torch, soundfile as sf
from pathlib import Path
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
modell, zeilen, aus, vor, n = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), int(sys.argv[5]); k, m = map(int, (sys.argv[6] if len(sys.argv) > 6 else '0/1').split('/')); torch.set_num_threads(max(1, 4//m)); aus.mkdir(exist_ok=True)
tts = ChatterboxMultilingualTTS.from_local(modell, 'cpu'); alt = None; L = [z.split('|') for z in zeilen.read_text().splitlines() if z.strip()]
for i, (name, text, vorlage, ausdruck, cfg) in enumerate(L):
    if i % m != k: continue
    if vorlage != alt: tts.prepare_conditionals(str(vor/vorlage), exaggeration=float(ausdruck)); alt = vorlage
    for v in range(n):
        p = aus/f'{name}_{v}.wav'
        if p.exists(): continue
        torch.manual_seed(100+v); w = tts.generate(text, language_id='de', exaggeration=float(ausdruck), cfg_weight=float(cfg), temperature=.7); sf.write(p, w.squeeze(0).numpy(), tts.sr); print(p.name, round(w.shape[-1]/tts.sr, 2), flush=True)
