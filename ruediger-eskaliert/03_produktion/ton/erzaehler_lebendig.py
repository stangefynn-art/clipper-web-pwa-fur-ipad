"""Lebendiger Erzähler: Eine entworfene (oder frei lizenzierte) Stimmprobe dient als Vorlage, jede Zeile wird mehrfach damit gesprochen.
Aufruf: python erzaehler_lebendig.py <Qwen3-TTS-Base> <Text> <Vorlage.wav> <Vorlagentext> <Ausgabeordner> <Startzahlen> [Zeilen]
So bleibt die Klangfarbe in der ganzen Folge gleich, Betonung und Pausen dürfen aber schwanken. Danach auswahl_erzaehler.py."""
import sys, time, torch, soundfile as sf
from pathlib import Path
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4); m = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map='cpu', dtype=torch.float32, attn_implementation='sdpa'); aus = Path(sys.argv[5]); aus.mkdir(exist_ok=True, parents=True)
p = m.create_voice_clone_prompt(ref_audio=sys.argv[3], ref_text=sys.argv[4]); Z = [z.split('|') for z in Path(sys.argv[2]).read_text().splitlines() if z.strip()]; nur = sys.argv[7].split(',') if len(sys.argv) > 7 else None
for s in map(int, sys.argv[6].split(',')):
    for n, _, _, text in Z:
        f = aus/f'{n}_{s}.wav'
        if f.exists() or nur and n not in nur: continue
        torch.manual_seed(s*100+int(n[1:])); t = time.time(); w, sr = m.generate_voice_clone(text=text, language='German', voice_clone_prompt=p, temperature=.95, max_new_tokens=160); sf.write(f, w[0], sr); print(n, s, round(len(w[0])/sr, 1), 's in', round(time.time()-t), flush=True)
