"""Rendert Folgen am PC. Wird von START_HIER.bat aufgerufen, geht auch direkt:
  python pc/pc.py test <Folge>            5 Testbilder in Full HD, misst die Renderzeit
  python pc/pc.py folge <Folge> [Samples] ganze Folge in Full HD, 24 Bilder pro Sekunde
  python pc/pc.py video <Folge>           nur Einblendungen und Video neu zusammensetzen
Abbrechen ist jederzeit möglich, beim nächsten Start geht es beim letzten fertigen Bild weiter."""
import os, sys, subprocess, time, json, re, shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P = Path(__file__).resolve().parent.parent; PROD = P/'03_produktion'; AUS = P/'ausgabe'; PY = sys.executable; sys.path.insert(0, str(PROD)); UMG = {**os.environ, 'PYTHONUTF8':'1', 'PYTHONDONTWRITEBYTECODE':'1'}
HOEHE = os.environ.get('RUEDI_HOEHE', '1920'); BILDER = 1437
def ffmpeg():
    try: import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError: return shutil.which('ffmpeg') or sys.exit('ffmpeg fehlt. Bitte START_HIER.bat starten.')
def verfuegbar(): return sorted(int(x.stem[6:]) for x in (PROD/'blender').glob('folge_[0-9][0-9].py'))
def rendern(n, wahl, ziel, samples, gesamt):
    """Startet Blender als eigenen Prozess und zeigt den Fortschritt."""
    ziel.mkdir(parents=True, exist_ok=True); protokoll = AUS/f'protokoll_folge_{n:02d}.txt'; t0 = time.time(); neu = 0; zeiten = []; fehler = []
    with open(protokoll, 'a', encoding='utf-8') as log:
        p = subprocess.Popen([PY, str(PROD/'blender'/f'folge_{n:02d}.py'), str(ziel), HOEHE, str(samples), '1', wahl], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', env=UMG)
        try:
            for z in p.stdout:
                log.write(z)
                if 'GRAFIKKARTE' in z or 'NVIDIA' in z: print('  '+z.strip())
                if z.startswith('BILD'):
                    neu += 1; zeiten.append(float(z.split()[-1])); log.flush(); fertig = len(list(ziel.glob('[0-9]*.png'))); s = (time.time()-t0)/neu; rest = max(0, gesamt-fertig)*s/60
                    print(f'\r  Bild {fertig} von {gesamt}, {s:.1f} s pro Bild, noch etwa {rest:.0f} Minuten   ', end='', flush=True)
                if 'Error' in z: fehler.append(z.strip())
            p.wait()
        except KeyboardInterrupt: p.terminate(); print('\n  Angehalten. Beim nächsten Start geht es hier weiter.'); sys.exit(1)
    print()
    if p.returncode or len(list(ziel.glob('[0-9]*.png'))) < gesamt:
        print('  FEHLER. Bitte diese Datei an Claude schicken:', protokoll); [print('   ', x) for x in fehler[-3:]]; sys.exit(1)
    return zeiten
def video(n):
    bilder = AUS/f'folge_{n:02d}'/'bilder'; ein = AUS/f'folge_{n:02d}'/'einblendungen'; ton = P/'ton'/f'folge_{n:02d}.wav'; ut = P/'ton'/f'folge_{n:02d}.json'; print('  Untertitel und Anzeigen zeichnen ...'); shutil.rmtree(ein, ignore_errors=True); k = max(1, min(8, (os.cpu_count() or 4)-1))
    if n == 1:
        if not ut.exists(): print('  Für Folge 1 fehlt', ut, '- das Video bekommt noch keine Untertitel.'); kopf = None
        else: kopf = [PY, str(PROD/'einblendungen.py'), str(ut), str(ein)]
    else: kopf = [PY, str(PROD/'einblendungen_serie.py'), str(n), str(ut) if ut.exists() else '-', str(ein)]
    if kopf:
        with ThreadPoolExecutor(k) as pool: r = list(pool.map(lambda i: subprocess.run(kopf+[f'{i}/{k}'], env=UMG).returncode, range(k)))
        if any(r): sys.exit('  FEHLER beim Zeichnen der Untertitel.')
    aus = AUS/f"Ruediger_Folge_{n:02d}{'' if ton.exists() else '_ohne_Ton'}.mp4"; print('  Video zusammensetzen ...')
    bv = '[0]scale=1080:1920:flags=lanczos,eq=contrast=1.10:brightness=0.035:saturation=1.34:gamma=1.10,vignette=PI/12'; e = ['-framerate','24','-i',str(bilder/'%05d.png')]; f = bv+(',format=yuv420p[v]' if not kopf else '[a];[a][1]overlay=format=auto,format=yuv420p[v]'); ziel = ['-map','[v]']
    if kopf: e += ['-framerate','24','-i',str(ein/'%05d.png')]
    if ton.exists(): e += ['-i',str(ton)]; f += f';[{2 if kopf else 1}]acompressor=threshold=0.12:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100[s]'; ziel += ['-map','[s]','-c:a','aac','-b:a','192k','-ac','2']
    r = subprocess.run([ffmpeg(),'-v','error','-y',*e,'-filter_complex',f,*ziel,'-c:v','libx264','-preset','medium','-crf','17','-movflags','+faststart',str(aus)])
    if r.returncode: sys.exit('  FEHLER beim Zusammensetzen.')
    print('\n  FERTIG:', aus)
def folge(n, samples=48):
    rendern(n, 'alle', AUS/f'folge_{n:02d}'/'bilder', samples, BILDER); video(n)
def test(n, samples=48):
    z = AUS/f'test_folge_{n:02d}'; shutil.rmtree(z, ignore_errors=True); t = rendern(n, '40,300,620,1000,1380', z, samples, 5); s = sum(t[1:])/len(t[1:]); print(f'\n  Testbilder: {z}\n  Reine Renderzeit {s:.1f} s pro Bild. Die ganze Folge dauert damit grob {s*BILDER/60:.0f} Minuten, dazu kommt etwas Aufbauzeit.')
def menue():
    while True:
        da = verfuegbar(); print('\n  RÜDIGER ESKALIERT\n\n  Fertig gebaut sind die Folgen:', ', '.join(map(str, da)), '\n\n  1  Test: 5 Bilder rendern und Zeit messen\n  2  Ganze Folge rendern\n  3  Video neu zusammensetzen (nach neuem Ton)\n  4  Beenden\n'); w = input('  Deine Wahl: ').strip()
        if w not in ('1','2','3'): return
        n = input('  Welche Folge? ').strip()
        if not n.isdigit() or int(n) not in da: print('  Diese Folge gibt es noch nicht.'); continue
        try: {'1':test, '2':folge, '3':video}[w](int(n))
        except SystemExit as e: print(e if isinstance(e.code, str) else '')
if __name__ == '__main__':
    AUS.mkdir(exist_ok=True); a = sys.argv[1:]
    if not a: menue()
    elif a[0] == 'video': video(int(a[1]))
    else: {'test':test, 'folge':folge}[a[0]](int(a[1]), *(int(x) for x in a[2:3]))
