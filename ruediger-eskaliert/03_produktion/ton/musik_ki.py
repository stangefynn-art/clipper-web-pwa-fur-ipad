"""Erzeugt Musik mit ACE-Step 1.5 turbo (MIT-Lizenz) nur aus einer Textbeschreibung, ohne fremden Song als Vorlage.
Aufruf: python musik_ki.py <Modellordner> <Ausgabeordner> <Sekunden> <Stil,Stil> <Startzahl,Startzahl>"""
import sys, time, torch, soundfile as sf
from pathlib import Path
from diffusers import AceStepPipeline
STILE = dict(
 drift='aggressive drift phonk, hard distorted 808 bass, dark memphis cowbell riff, heavily saturated punchy kick, chopped pitched-down memphis rap vocal samples, lo-fi tape grit, sinister, high energy, loud, club, modern professional production',
 brasil='brazilian phonk, automotivo, montagem, brutal distorted bass, hard clipped drums, chopped shouted vocal samples, dark minimal synth stabs, relentless syncopated groove, extremely aggressive, loud, modern professional production',
 haus='phonk house, hard four on the floor distorted kick, sliding 808 bassline, dark cowbell, gritty chopped vocal hook, offbeat hi-hats, hardtekk energy, rave, menacing, loud club master, modern professional production')
modell, aus, dauer = sys.argv[1], Path(sys.argv[2]), float(sys.argv[3]); aus.mkdir(exist_ok=True); torch.set_num_threads(4); t = time.time()
p = AceStepPipeline.from_pretrained(modell, dtype=torch.bfloat16); p.vae.to(torch.float32); print('geladen', round(time.time()-t), flush=True)
def dekodiere(l, stueck=125, rand=16):   # in Stücken mit Überlappung, sonst reicht der Speicher nicht
    n = l.shape[-1]; H = None; teile = []
    for i in range(0, n, stueck):
        a, b = max(0, i-rand), min(n, i+stueck+rand)
        with torch.no_grad(): y = p.vae.decode(l[..., a:b].float()).sample[0]
        H = H or y.shape[-1]//(b-a); teile.append(y[:, (i-a)*H:(min(n, i+stueck)-a)*H])
    return torch.cat(teile, -1)
for s in sys.argv[5].split(','):
    for stil in sys.argv[4].split(','):
        z = aus/f'{stil}_{s}.wav'
        if z.exists(): continue
        t = time.time(); l = p(prompt=STILE[stil]+', starts immediately with the full drop, no intro, constant maximum energy, wall of sound', lyrics='[Instrumental]', audio_duration=dauer, num_inference_steps=8, bpm=127, keyscale='F# minor', timesignature='4', output_type='latent', generator=torch.Generator().manual_seed(int(s))).audios
        l = l if l.shape[1] == 64 else l.transpose(1, 2); print(stil, 'komponiert', tuple(l.shape), round(time.time()-t), 's', flush=True); y = dekodiere(l); y = y/y.abs().max()*.95; sf.write(z, y.numpy().T, 48000); print(z.name, round(time.time()-t), 's', flush=True)
