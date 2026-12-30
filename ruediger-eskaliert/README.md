# Rüdiger eskaliert

Deutschsprachiger 3D-Kurzvideo-Kanal (9:16, 60-75 Sekunden). Dieser Ordner ist unabhängig von der Clipper-App im selben Repository.

## Stand

| Schritt | Ordner | Status |
|---|---|---|
| Referenzanalyse | `00_analyse/` | freigegeben |
| Phase 1: Serienbibel | `01_serienbibel/` | freigegeben |
| Phase 2: Drehbücher | `02_drehbuecher/` | freigegeben |
| Phase 3: Produktion | `03_produktion/` | läuft: Folge 1 wird mit klarerer Handlung und neuer Stimme überarbeitet |
| Kanal: Bilder, Texte, Anleitung | `04_kanal/` | fertig zur Durchsicht |

Ordner entstehen erst, wenn die jeweilige Phase beginnt.

## Regeln

- Figuren, Design, Fahrzeuge, Gags, Texte und Sounds sind eigenständig. Keine echten Marken, Logos oder Personen.
- Aus dem Referenzvideo liegt hier nichts: keine Bilder, kein Ton, kein Transkript.
- Sounds und Musik nur mit freier Lizenz, jede Quelle wird notiert.
- Nach jeder Phase folgt eine Freigabe.

## Drehbücher ändern

Text in `02_drehbuecher/daten/folge_XX.txt` bearbeiten, dann `python3 02_drehbuecher/bauen.py` ausführen. Das erzeugt die lesbaren Tabellen (`.md`) und die Daten für die Produktion (`.json`) neu.

## Standbilder rendern

Braucht Python 3.13 und `pip install bpy`, keine separate Blender-Installation:

    python 03_produktion/blender/standbilder.py ganz bild.png 1920 32

Motive: `ganz`, `gesicht`, `knopf`. Figuren und Kulissen stehen in `03_produktion/blender/bausteine.py`. Lizenzen stehen in `03_produktion/quellen.md`.
