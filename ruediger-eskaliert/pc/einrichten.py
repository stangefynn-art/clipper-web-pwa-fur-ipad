"""Richtet das Projekt am PC ein: packt die Material-ZIPs an ihren Platz, prüft alles und rendert fünf Testbilder.
Aufruf: python pc/einrichten.py [ohne-test]   Mehrmals starten schadet nicht."""
import os, sys, shutil, subprocess, time, zipfile
from pathlib import Path
P = Path(__file__).resolve().parent.parent; PROD = P/'03_produktion'; AUS = P/'ausgabe'; AUS.mkdir(exist_ok=True); Z = []
SOLL = {'03_produktion/modelle/*.glb':3, '03_produktion/texturen/*.*':55, 'material/ton_clips/*.wav':100, 'material/erzaehler/duell_01/*.wav':20, 'material/erzaehler/duell_02/*.wav':12, 'material/musik/*':1, 'material/vorlagen/videos/*.mp4':10}
def sag(x=''): print('  '+x, flush=True); Z.append(x)
def ende(c): (AUS/'einrichtung.txt').write_text('\n'.join(Z), encoding='utf-8'); sys.exit(c)
def zips():
    h = Path.home(); orte = [P, P.parent, P.parent.parent, h/'Downloads', h/'Desktop', h/'OneDrive'/'Desktop', h/'OneDrive'/'Downloads']; d = {}
    for o in orte:
        try:
            for f in sorted(o.glob('Ruediger_Material_*.zip')): d.setdefault(f.name[:19], f)
        except OSError: pass
    return [d[k] for k in sorted(d)]
def auspacken(f):
    with zipfile.ZipFile(f) as z:
        for i in z.infolist():
            ziel = (P/i.filename).resolve()
            if i.is_dir(): continue
            if P not in ziel.parents or i.filename.split('/')[0] not in ('03_produktion','material'): sag(f'Übersprungen: {i.filename}'); continue
            if ziel.exists() and ziel.stat().st_size == i.file_size: continue
            ziel.parent.mkdir(parents=True, exist_ok=True)
            with z.open(i) as q, open(ziel, 'wb') as s: shutil.copyfileobj(q, s)
def fehlt(): return [f'{m} ({len(list(P.glob(m)))} statt mindestens {n})' for m, n in SOLL.items() if len(list(P.glob(m))) < n]
sag('RÜDIGER GEGEN SULTAN: EINRICHTUNG'); sag()
for f in (zips() if fehlt() else []):
    sag(f'Packe aus: {f.name}')
    try: auspacken(f)
    except zipfile.BadZipFile: sag(f'FEHLER: {f.name} ist beschädigt. Bitte noch einmal herunterladen.'); ende(1)
if fehlt():
    sag('Es fehlt noch Material:'); [sag('  '+x) for x in fehlt()]; sag('Bitte die fünf Dateien Ruediger_Material_1 bis _5 in den Ordner Downloads legen und neu starten.'); ende(1)
sag('Material: vollständig')
if not shutil.which('ffmpeg'):   # die Skripte rufen "ffmpeg" auf
    import imageio_ffmpeg; b = P/'.pc'/'bin'; b.mkdir(parents=True, exist_ok=True); e = b/('ffmpeg.exe' if os.name == 'nt' else 'ffmpeg')
    if not e.exists(): shutil.copy2(imageio_ffmpeg.get_ffmpeg_exe(), e)
    sag(f'ffmpeg: {e}')
else: sag('ffmpeg: schon auf dem Rechner')
if 'ohne-test' in sys.argv: sag('Test übersprungen.'); ende(0)
T = AUS/'test_duell_01'; shutil.rmtree(T, ignore_errors=True); H = os.environ.get('RUEDI_HOEHE','1920'); W = os.environ.get('RUEDI_SAMPLES','48')
BILDER = os.environ.get('RUEDI_BILDER','120,800,1260,1800,1900'); sag(f'Testbilder aus der alten Fassung von Duell 1, Höhe {H}, läuft ...')
t0 = time.time(); zeiten = []; log = []
p = subprocess.Popen([sys.executable, 'duell_01_film.py', str(T), H, W, '1', BILDER], cwd=PROD/'blender', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'})
for z in p.stdout:
    log.append(z)
    if 'GRAFIKKARTE' in z or 'NVIDIA-KARTE' in z: sag(z.strip())
    if z.startswith('BILD'): zeiten.append(float(z.split()[-1])); sag(f'Bild {len(zeiten)} von {len(BILDER.split(","))}: {zeiten[-1]} Sekunden')
p.wait(); (AUS/'protokoll_test.txt').write_text(''.join(log), encoding='utf-8')
if p.returncode or len(zeiten) < len(BILDER.split(',')): sag('FEHLER beim Testbild. Bitte ausgabe/protokoll_test.txt an Claude geben.'); ende(1)
q = sorted(zeiten)[len(zeiten)//2]; sag(); sag(f'Ein Bild braucht etwa {q:.0f} Sekunden, dazu kommt das Laden jeder Szene.'); sag(f'75 Sekunden Video mit 30 Bildern pro Sekunde: etwa {2250*q/3600:.1f} Stunden.'); sag(f'Testbilder: {T}'); sag('ALLES BEREIT'); ende(0)
