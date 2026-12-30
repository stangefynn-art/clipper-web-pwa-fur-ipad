"""Nimmt den Erzähltext mit Qwen3-TTS VoiceDesign (Apache 2.0) in großen Abschnitten auf, damit die Stimme durchgehend gleich klingt.
Aufruf: python erzaehler.py <Modellordner> <erzaehler_folge_XX.txt> <Ausgabeordner> <Startzahl,Startzahl>"""
import sys, time, torch, soundfile as sf
from pathlib import Path
from qwen_tts import Qwen3TTSModel
STIMME = 'A middle-aged man with a deep, resonant, masculine baritone voice, around 105 Hz. Neutral matter-of-fact documentary narrator, dry deadpan humor, composed and completely unimpressed, clear articulation, native German speaker, falling pitch at the end of every sentence, brisk pace, studio quality.'
torch.set_num_threads(4); m = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map='cpu', dtype=torch.float32, attn_implementation='sdpa'); aus = Path(sys.argv[3]); aus.mkdir(exist_ok=True)
Z = [z.split('|')[3] for z in Path(sys.argv[2]).read_text().splitlines() if z.strip()]
for s in map(int, sys.argv[4].split(',')):
    torch.manual_seed(s); t = time.time(); w, sr = m.generate_voice_design(text='\n'.join(Z), language='German', instruct=STIMME); sf.write(aus/f'ganz_{s}.wav', w[0], sr); print(s, round(len(w[0])/sr, 1), 's Audio in', round(time.time()-t), flush=True)
