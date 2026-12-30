# Produktion

## Folge 1

Die gedrehte Fassung ist 60 Sekunden lang und schneller als das Drehbuch (70 Sekunden). Alle Schnitte liegen auf einem Raster von 126,95 Schlägen pro Minute. Die Reihenfolge und die Gags sind unverändert.

1. `blender/folge_01.py` rendert die Bilder: `python blender/folge_01.py bilder 1920 12 1 alle`
2. `ton/ton_folge_01.py` mischt Stimmen, Geräusche und auf Wunsch Musik und schreibt die Untertitelzeiten
3. `einblendungen.py` zeichnet Stempel, Zollstock und Untertitel
4. `zusammensetzen.sh` baut daraus das fertige Video

Bereits gerenderte Bilder werden übersprungen. Nach einem Abbruch einfach denselben Befehl noch einmal starten.

## Programme

Python 3.13 mit `bpy`, `numpy`, `pillow`, `pyworld`, `setuptools<81` und `piper-tts`, dazu `ffmpeg`.

## Sprecherzeilen

Die Texte stehen in `ton/sprecher.txt` im Format `Name|Text|Stimme|Länge` und werden mit Piper erzeugt.
