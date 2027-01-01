# Rüdiger eskaliert

**Aktueller Stand:** Der Kanal besteht aus Duellen zwischen Rüdiger und Sultan. Zuerst lesen: `01_serienbibel/duell_regeln.md`, `01_serienbibel/sultan.md`, `02_drehbuecher/duell_01_null_auf_hundert.md`, `02_drehbuecher/duell_02_mallorca.md`.

Deutschsprachiger 3D-Kurzvideo-Kanal (9:16, 60-75 Sekunden). Dieser Ordner ist unabhängig von der Clipper-App im selben Repository.

## Stand

| Was | Wo | Status |
|---|---|---|
| Referenzanalyse | `00_analyse/` | freigegeben |
| Serienbibel, Staffelplan, Erzählstil | `01_serienbibel/` | Staffelplan zur Durchsicht |
| Erzähltexte und Szenenpläne, Folgen 1 bis 30 | `02_drehbuecher/texte/alle_folgen.md` | zur Durchsicht |
| Szenen, Folgen 1 bis 5 | `03_produktion/blender/folge_01.py` bis `folge_05.py` | gebaut, zur Durchsicht |
| Rendern am PC | `START_HIER.bat`, `pc/ANLEITUNG.md` | auf Windows noch nicht getestet |
| Kanaltexte und Bilder | `04_kanal/` | zur Durchsicht |
| Offen | Erzählerstimme und Rüdigers Satz | Aufnahme fehlt |

## Regeln

- Figuren, Design, Fahrzeuge, Gags, Texte und Sounds sind eigenständig. Keine echten Marken, Logos oder Personen.
- Aus dem Referenzvideo liegt hier nichts: keine Bilder, kein Ton, kein Transkript.
- Sounds und Musik nur mit freier Lizenz, jede Quelle wird notiert.
- Nach jeder Phase folgt eine Freigabe.

## Texte ändern

Text in `02_drehbuecher/texte/*.txt` bearbeiten (Zeile: `Text|Bild`, `R` steht für "Das ham wa gleich."), dann `python 02_drehbuecher/texte/bauen.py`. Das prüft die Stilregeln und schreibt `alle_folgen.md` neu.

Die älteren Tabellen `02_drehbuecher/folge_01.md` bis `folge_03.md` zeigen die erste Fassung mit Weltall und gelten nicht mehr.
